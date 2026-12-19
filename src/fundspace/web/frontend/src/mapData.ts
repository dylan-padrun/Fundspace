import type { Research } from './api';
import geography from './swiss.tsv?raw';

// LV95 coordinates in 50 m units, measured east and south from the top left.
export const width = 7500;
export const height = 4900;
export type Point = { x: number; y: number };
type Area = Point & { path: string };
export const areas = new Map<number, Area>();
const layers = { canton: '', lake: '', river: '', town: '' };
for (const row of geography.trim().split('\n')) {
  const [key, value, y, path] = row.trim().split('\t');
  if (key === 'canton' || key === 'lake' || key === 'river') {
    layers[key] += value;
  } else if (path) {
    areas.set(Number(key), { x: Number(value), y: Number(y), path });
    layers.town += path;
  }
}
export { layers };

export type Place = Area & { id: number; label: string; jobs: Research[] };

export function locate(jobs: Research[]) {
  const locations = new Map<number, Place>();
  const unplaced: { job: Research; names: string[] }[] = [];
  for (const job of jobs) {
    const names: string[] = [];
    const seen = new Set<number>();
    for (const town of job.towns ?? []) {
      const label = town.canton ? `${town.name} (${town.canton})` : town.name;
      const id = /^\d{1,5}$/.test(String(town.bfsId)) ? Number(town.bfsId) : 0;
      const area = areas.get(id);
      if (!area) {
        names.push(label);
        continue;
      }
      if (seen.has(id)) continue;
      seen.add(id);
      const existing = locations.get(id);
      if (existing) existing.jobs.push(job);
      else locations.set(id, { ...area, id, label, jobs: [job] });
    }
    if (!job.towns?.length || names.length) unplaced.push({ job, names });
  }
  const places = [...locations.values()].sort((a, b) => a.label.localeCompare(b.label, 'de-CH'));
  return { places, unplaced };
}

export type Cluster = Point & { members: Place[] };

export function fitPlaces(places: Point[]) {
  const xs = places.map((point) => point.x);
  const ys = places.map((point) => point.y);
  const left = Math.min(...xs);
  const top = Math.min(...ys);
  const right = Math.max(...xs);
  const bottom = Math.max(...ys);
  return {
    x: (left + right) / 2,
    y: (top + bottom) / 2,
    zoom: Math.min(12, width * 0.72 / (right - left), height * 0.72 / (bottom - top)),
  };
}

export function clusterPlaces(places: Place[], radius: number) {
  const clusters: Cluster[] = [];
  for (const place of places) {
    const group = clusters.find(({ x, y }) =>
      (place.x - x) ** 2 + (place.y - y) ** 2 < radius ** 2,
    );
    if (group) group.members.push(place);
    else clusters.push({ x: place.x, y: place.y, members: [place] });
  }
  return clusters;
}

const palette = ['#82baff', '#ffb68e', '#82e4c6', '#c7adff', '#ff9fc9', '#ffe18f', '#72dced'];
export function jobColor(job: Research) {
  let hash = 0;
  for (const char of job.id) hash = (hash * 31 + char.charCodeAt(0)) >>> 0;
  return palette[hash % palette.length];
}
