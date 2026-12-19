import type { Research } from './api';

type Town = NonNullable<Research['towns']>[number];

export function townLabel(town: Town) {
  return town.canton ? `${town.name} (${town.canton})` : town.name;
}

export function formLabels(job: Research) {
  return (job.forms ?? []).map(({ name, uid }) => name?.de || name?.fr || name?.it || uid);
}

export function formSummary(job: Research) {
  if (job.all_forms) return 'Alle Rechtsformen';
  const forms = formLabels(job);
  if (forms.length === 0) return job.status === 'Manuelle Liste' ? '' : 'Rechtsformen unbekannt';
  if (forms.length <= 2 && forms.join(' und ').length <= 70) return forms.join(' und ');
  return `${forms.length} ${forms.length === 1 ? 'Rechtsform' : 'Rechtsformen'}`;
}

export function areaLabel(job: Research, search = '') {
  const towns = job.towns ?? [];
  if (!towns.length) return job.title;
  if (towns.length === 1) return townLabel(towns[0]);
  const cantons = new Set(towns.map((town) => town.canton).filter(Boolean));
  if (towns.length === 2) {
    return cantons.size === 1 && towns.every((town) => town.canton)
      ? `${towns[0].name} und ${townLabel(towns[1])}`
      : towns.map(townLabel).join(' und ');
  }
  const term = search.trim().toLocaleLowerCase();
  const words = term.split(/\s+/);
  const match = term && (towns.find((town) => town.name.toLocaleLowerCase().includes(term)) ||
    towns.find((town) => words.some((word) => town.name.toLocaleLowerCase().includes(word))));
  if (match) return `${townLabel(match)} und ${towns.length - 1} weitere`;
  if (cantons.size > 1) return `${towns.length} Gemeinden · ${cantons.size} Kantone`;
  const region = cantons.size && towns.every((town) => town.canton) ? ` · ${towns[0].canton}` : '';
  return `${towns[0].name}, ${towns[1].name} und ${towns.length - 2} weitere${region}`;
}
