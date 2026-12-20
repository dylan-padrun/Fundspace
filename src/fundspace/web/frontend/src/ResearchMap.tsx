import { areaLabel, formSummary } from './researchLabels';
import { memo, useEffect, useRef, useState } from 'react';
import './map.css';
import type { Research } from './api';
import { Status } from './components';
import { Icon } from './Icon';
import { areas, clusterPlaces, fitPlaces, height, jobColor, layers, locate, width } from './mapData';
import type { Cluster, Point } from './mapData';

const initial = { x: width / 2, y: height / 2, zoom: 1 };
const maxZoom = 128;
const labels = new Map([
  [261, 'Zürich'], [351, 'Bern'], [2701, 'Basel'], [5586, 'Lausanne'], [6621, 'Genève'],
  [1061, 'Luzern'], [3203, 'St. Gallen'], [3901, 'Chur'], [5192, 'Lugano'],
]);

function viewport(center: Point, scale: number) {
  const zoom = Math.max(1, Math.min(maxZoom, scale));
  const clamp = (v: number, size: number) => {
    const margin = size / (2 * zoom);
    return Math.max(margin, Math.min(size - margin, v));
  };
  return { x: clamp(center.x, width), y: clamp(center.y, height), zoom };
}

const BaseMap = memo(function BaseMap() {
  return (
    <g aria-hidden="true">
      <path className="cantons" d={layers.canton} fillRule="evenodd" />
      <path className="town-lines" d={layers.town} />
      <path className="rivers" d={layers.river} />
      <path className="lakes" d={layers.lake} fillRule="evenodd" />
      <path className="borders" d={layers.canton} />
    </g>
  );
});

function Marker({ group, active }: { group: Cluster; active: boolean }) {
  const many = group.members.length > 1;
  const jobs = group.members[0].jobs;
  const count = many ? group.members.length : jobs.length;
  const outline = active ? '#fff' : '#101827';
  return (
    <>
      <circle r="21" fill="transparent" />
      {many ? (
        <rect x="-16" y="-15" width="32" height="30" rx="8" fill="#e5efff" stroke={outline} strokeWidth="2" />
      ) : count === 1 ? (
        <circle r={active ? 12 : 9} fill={jobColor(jobs[0])} stroke={outline} strokeWidth="3" />
      ) : (
        <>
          <circle r="16" fill="#101827" stroke={outline} strokeWidth="2" />
          {jobs.map((job, index) => (
            <circle key={job.id} r="13" fill="none" pathLength={count} stroke={jobColor(job)}
              strokeWidth="5" strokeDasharray={`1 ${count - 1}`} strokeDashoffset={-index} />
          ))}
        </>
      )}
      {count > 1 && <text y="4" textAnchor="middle" fill={many ? '#101827' : 'white'}>{count}</text>}
    </>
  );
}

type Props = {
  jobs: Research[];
  openResearch: (id: string) => void;
  selected?: number;
  setSelected: (id?: number) => void;
  coverage: boolean;
  setCoverage: (enabled: boolean) => void;
};

export default function ResearchMap({ jobs, openResearch, selected, setSelected, coverage, setCoverage }: Props) {
  const { places, unplaced } = locate(jobs);
  const current = places.find((place) => place.id === selected);
  const [view, setView] = useState(() => {
    if (!current) return initial;
    const jobsHere = new Set(current.jobs.map((job) => job.id));
    const extent = fitPlaces(places.filter((item) => item.jobs.some((job) => jobsHere.has(job.id))));
    return viewport(extent, extent.zoom);
  });
  const [hovered, setHovered] = useState<number>();
  const [focusedJob, setFocusedJob] = useState<string>();
  const [mapWidth, setMapWidth] = useState(840);
  const svg = useRef<SVGSVGElement>(null);
  const drag = useRef<{ origin: Point; start: Point } | null>(null);
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) => setMapWidth(entry.contentRect.width));
    observer.observe(svg.current!);
    return () => observer.disconnect();
  }, []);

  const hover = places.find((place) => place.id === hovered);
  const related = hover ?? current;
  const highlighted = new Set(related?.jobs.map((job) => job.id));
  const focus = focusedJob && highlighted.has(focusedJob) ? focusedJob : undefined;
  const units = width / (Math.max(1, mapWidth) * view.zoom);
  const left = view.x - width / (2 * view.zoom);
  const top = view.y - height / (2 * view.zoom);
  const visible = (point: Point) => Math.abs(point.x - view.x) <= width / (2 * view.zoom)
    && Math.abs(point.y - view.y) <= height / (2 * view.zoom);
  const groups = clusterPlaces(places.filter(visible), units * 40);

  function activate(group: Cluster) {
    if (group.members.length === 1) setSelected(group.members[0].id);
    else {
      const extent = fitPlaces(group.members);
      setHovered(undefined);
      setView(viewport(extent, Math.max(extent.zoom, view.zoom * 2)));
    }
  }

  function reset() {
    setView(initial);
    setSelected(undefined);
    setHovered(undefined);
    setFocusedJob(undefined);
  }

  return (
    <section className="research-map" aria-label="Recherchen nach Gemeinde">
      <div className="atlas">
        <div className="map-tools">
          <button aria-pressed={coverage} onClick={() => setCoverage(!coverage)}>Recherchierte Gemeinden</button>
          <button aria-label="Verkleinern" disabled={view.zoom === 1}
            onClick={() => setView(viewport(view, view.zoom / 2))}>−</button>
          <button aria-label="Vergrössern" disabled={view.zoom === maxZoom}
            onClick={() => setView(viewport(view, view.zoom * 2))}>+</button>
          <button onClick={reset}>Ganze Schweiz</button>
        </div>
        <svg ref={svg} className="geography" tabIndex={0} role="group" onPointerLeave={() => setHovered(undefined)}
          aria-label="Schweiz. Mit Pfeiltasten verschieben, mit Plus und Minus zoomen."
          viewBox={`${left} ${top} ${width / view.zoom} ${height / view.zoom}`}
          onKeyDown={(event) => {
            const moves: Record<string, number[]> = {
              ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1],
            };
            const delta = moves[event.key];
            if (delta) {
              event.preventDefault();
              setView(viewport({ x: view.x + delta[0] * 90 * units, y: view.y + delta[1] * 90 * units }, view.zoom));
            } else if (event.key === '+' || event.key === '-') {
              setView(viewport(view, view.zoom * (event.key === '+' ? 2 : 0.5)));
            }
          }}
          onPointerDown={(event) => {
            if (event.button !== 0 || !event.isPrimary) return;
            event.currentTarget.setPointerCapture(event.pointerId);
            drag.current = { origin: view, start: { x: event.clientX, y: event.clientY } };
          }}
          onLostPointerCapture={() => { drag.current = null; }}
          onPointerMove={(event) => {
            if (!drag.current || !event.isPrimary) return;
            const { origin, start } = drag.current;
            setView(viewport({
              x: origin.x + (start.x - event.clientX) * units,
              y: origin.y + (start.y - event.clientY) * units,
            }, view.zoom));
          }}>
          <BaseMap />
          {places.map((place) => {
            const active = place.jobs.some((job) => focus ? job.id === focus : highlighted.has(job.id));
            if (!coverage && !active) return null;
            return <path key={place.id} d={place.path} fillRule="evenodd"
              fill={active ? '#81d7ff' : '#48c6a5'} opacity={active ? .76 : .52} />;
          })}
          {[...labels].map(([id, name]) => {
            const point = areas.get(id);
            if (!point || !visible(point)) return null;
            return <text key={id} className="city" transform={`translate(${point.x} ${point.y}) scale(${units})`}
              y="-21" textAnchor="middle">{name}</text>;
          })}
          {groups.map((group) => {
            const first = group.members[0];
            const many = group.members.length > 1;
            const active = group.members.some((place) => place.jobs.some((job) =>
              focus ? job.id === focus : highlighted.has(job.id)));
            const label = many ? `${group.members.length} Gemeinden vergrössern` :
              `${first.label} · ${first.jobs.length} ${first.jobs.length === 1 ? 'Recherche' : 'Recherchen'}`;
            return (
              <g key={first.id} className="marker" role="button" tabIndex={0} aria-label={label}
                transform={`translate(${group.x} ${group.y}) scale(${units})`}
                opacity={related && !active ? .5 : 1}
                onPointerDown={(event) => event.stopPropagation()}
                onPointerEnter={(event) => {
                  if (event.pointerType !== 'touch') setHovered(many ? undefined : first.id);
                }}
                onPointerLeave={() => setHovered(undefined)}
                onFocus={() => setHovered(many ? undefined : first.id)}
                onBlur={() => setHovered(undefined)}
                onClick={() => activate(group)}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' || event.key === ' ') {
                    event.preventDefault();
                    activate(group);
                  }
                }}>
                <title>{label}</title>
                <Marker group={group} active={active} />
              </g>
            );
          })}
        </svg>
        <div className="map-caption" role="status">{related?.label ?? 'Schweiz'} · {Math.round(view.zoom * 100)} %</div>
        <div className="map-key">
          <span>● Kreis · Recherchen je Gemeinde</span>
          <span>■ Gruppe · Anzahl Gemeinden</span>
        </div>
        <p>{coverage ? 'Die Markierung zeigt Gemeinden deiner Recherchen. Sie gibt keine Auskunft darüber, wie vollständig die Daten sind.' :
          'Wähle eine Gemeinde, um ihre Recherchen und die weiteren Gemeinden derselben Recherchen zu sehen.'}</p>
        <small>©swisstopo · swissBOUNDARIES3D 01/2026 · swissTLMRegio 2026 · vereinfacht</small>
      </div>
      <aside key={current?.id ?? 'all'} className="map-panel">
        {current ? (
          <>
            <button className="link" onClick={reset}><Icon name="back" /> Alle Gemeinden</button>
            <h2>{current.label}</h2>
            <p>Die Anzahl bezieht sich auf alle Gemeinden dieser Recherche.</p>
            {current.jobs.map((job) => (
              <button className="map-job" key={job.id} onClick={() => openResearch(job.id)}
                onMouseEnter={() => setFocusedJob(job.id)} onMouseLeave={() => setFocusedJob(undefined)}
                onFocus={() => setFocusedJob(job.id)} onBlur={() => setFocusedJob(undefined)}>
                <b><svg width="16" height="16" aria-hidden="true"><circle cx="7" cy="8" r="6" fill={jobColor(job)} /></svg> {areaLabel(job)}</b>
                <span>{formSummary(job)}</span>
                {job.date} · {job.saved} {job.saved === 1 ? 'Organisation' : 'Organisationen'}
                <Status value={job.status} />
                {job.partial && job.status === 'Downloadlimit erreicht' && <span>Die gewählte Anzahl wurde verarbeitet.</span>}
              </button>
            ))}
          </>
        ) : (
          <>
            <h2>Gemeinden · {places.length}</h2>
            {places.map((place) => (
              <button key={place.id} className="place-link"
                onMouseEnter={() => setHovered(place.id)} onMouseLeave={() => setHovered(undefined)}
                onFocus={() => setHovered(place.id)} onBlur={() => setHovered(undefined)}
                onClick={() => setSelected(place.id)}>
                {place.label}<span>{place.jobs.length}</span>
              </button>
            ))}
          </>
        )}
        {unplaced.length > 0 && (
          <details open={!places.length}>
            <summary>Recherchen ohne Zuordnung auf der Karte · {unplaced.length}</summary>
            {unplaced.map(({ job, names }) => (
              <button className="map-job" key={job.id} onClick={() => openResearch(job.id)}>
                {areaLabel(job)} · {job.date}
                <span>{names.join(', ') || 'Keine Gemeinde gespeichert'}</span>
              </button>
            ))}
          </details>
        )}
      </aside>
    </section>
  );
}
