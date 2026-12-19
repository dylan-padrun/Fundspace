import { lazy, Suspense } from 'react';
import { flushSync } from 'react-dom';
import { Icon } from './Icon';
import type { Research } from './api';
import { Status } from './components';
import type { AppState } from './useAppState';

const ResearchMap = lazy(() => import('./ResearchMap').catch(() => ({
  default: () => (
    <p role="alert">Die lokale Karte konnte nicht geladen werden. Öffne die Liste oder lade die Seite neu.</p>
  ),
})));

type Props = Pick<
  AppState,
  | 'busy'
  | 'notice'
  | 'mapPlace'
  | 'selectMapPlace'
  | 'coverage'
  | 'setCoverage'
  | 'jobs'
  | 'navigate'
  | 'openResearch'
  | 'researchQuery'
  | 'resetSearchSelection'
  | 'setResearchQuery'
  | 'setStatusFilter'
  | 'statusFilter'
  | 'step'
  | 'townIds'
  | 'researchView'
  | 'setResearchView'
  | 'researchesLoaded'
>;

function StartActions({ busy, navigate, resetSearchSelection, step, townIds }: Props) {
  const draft = step > 0 || townIds.length > 0;
  return (
    <div className="start-actions">
      {draft && (
        <button className="link" disabled={busy} onClick={() => {
          resetSearchSelection();
          navigate('Neue Recherche');
        }}>
          Auswahl zurücksetzen
        </button>
      )}
      <button className="primary" disabled={busy} onClick={() => navigate('Neue Recherche')}>
        <Icon name={draft ? 'arrow' : 'plus'} />
        {draft ? 'Entwurf fortsetzen' : 'Neue Recherche'}
      </button>
    </div>
  );
}

function CollectionToolbar({
  jobs, statusFilter, setStatusFilter, researchView, setResearchView, researchQuery, setResearchQuery,
}: Props) {
  function changeView(next: AppState['researchView']) {
    if (researchView === next) return;
    if (!document.startViewTransition || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setResearchView(next);
      return;
    }
    document.startViewTransition(() => flushSync(() => setResearchView(next)));
  }

  const statuses = new Set(jobs.map((job) => job.status));
  if (statusFilter !== 'Alle Status') statuses.add(statusFilter);
  return (
    <div className="collection-toolbar">
      <div className="switch" role="group" aria-label="Ansicht">
        <button
          aria-pressed={researchView === 'gallery'}
          aria-label="Mappen"
          title="Mappen"
          onClick={() => changeView('gallery')}
        >
          <Icon name="collection" size={18} /> Mappen
        </button>
        <button
          aria-pressed={researchView === 'list'}
          aria-label="Liste"
          title="Liste"
          onClick={() => changeView('list')}
        >
          <Icon name="rows" size={19} /> Liste
        </button>
        <button aria-pressed={researchView === 'map'} onClick={() => changeView('map')}>
          <Icon name="pin" size={19} /> Karte
        </button>
      </div>
      <div className="filters">
        <label className="search">
          <Icon name="research" />
          <input type="search" aria-label="Recherchen suchen" placeholder="Gemeinde oder Datum suchen"
            value={researchQuery} onChange={(e) => setResearchQuery(e.target.value)} />
        </label>
        <div className="filter">
          <Icon name="filter" size={17} />
          <select
            aria-label="Status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option>Alle Status</option>
            {[...statuses].sort().map((s) => <option key={s}>{s}</option>)}
          </select>
          <Icon name="down" size={15} />
        </div>
        {(researchQuery || statusFilter !== 'Alle Status') && (
          <button className="link" onClick={() => {
            setResearchQuery('');
            setStatusFilter('Alle Status');
          }}>Filter zurücksetzen</button>
        )}
      </div>
    </div>
  );
}

export function renderResearchOverview(state: Props) {
  const {
    jobs, openResearch, researchQuery, statusFilter,
    researchView, researchesLoaded,
  } = state;
  const terms = researchQuery.trim().toLocaleLowerCase().split(/\s+/);
  const visible = jobs.filter(
    (j) =>
      (statusFilter === 'Alle Status' || j.status === statusFilter) &&
      terms.every((term) => `${j.title} ${j.date}`.toLocaleLowerCase().includes(term)),
  );

  const groups = new Map<string, Research[]>();
  for (const job of visible) {
    const key = researchView === 'list' ? '' : job.status;
    const entries = groups.get(key);
    if (entries) entries.push(job);
    else groups.set(key, [job]);
  }
  function priority(status: string) {
    if (['Läuft', 'Pause angefordert'].includes(status)) return 0;
    if (['Abgeschlossen', 'Downloadlimit erreicht'].includes(status)) return 2;
    return 1;
  }
  const ordered = [...groups].sort(([a], [b]) => priority(a) - priority(b));
  return (
    <>
      <div className="library-title">
        <h1>Meine Recherchen</h1>
        {jobs.length > 0 && (
          <StartActions {...state} />
        )}
      </div>
      {!researchesLoaded && !state.notice && <p>Recherchen werden geladen …</p>}
      {researchesLoaded && jobs.length === 0 && (
        <section className="empty">
          <Icon name="collection" size={48} />
          <h2>Noch keine Recherchen</h2>
          <p>Wähle Gemeinden und Rechtsformen, um potenzielle Geldgeber im Handelsregister zu finden.</p>
          <StartActions {...state} />
        </section>
      )}
      {jobs.length > 0 && (
        <section className="library" aria-label="Gespeicherte Recherchen">
          <CollectionToolbar {...state} />
          {!visible.length ? (
            <div className="empty">
              <h2>Keine passende Recherche</h2>
            </div>
          ) : researchView === 'map' ? (
            <Suspense fallback={<p>Karte wird geladen …</p>}>
              <ResearchMap
                key={JSON.stringify([researchQuery, statusFilter, state.mapPlace])}
                jobs={visible} openResearch={openResearch}
                selected={state.mapPlace} setSelected={state.selectMapPlace}
                coverage={state.coverage} setCoverage={state.setCoverage}
              />
            </Suspense>
          ) : (
            ordered.map(([status, entries]) => (
              <section className="group" key={status}>
                {status && <h2><Status value={status} /> · {entries.length}</h2>}
                <ul className={researchView}>
                  {entries.map((job) => (
                    <li key={job.id}>
                      <button className="entry" onClick={() => openResearch(job.id)}>
                        <span className="place">{job.title}</span>
                        <span className="date">{job.date}</span>
                        {!status && <Status value={job.status} />}
                        <span>{job.saved.toLocaleString('de-CH')} {job.saved === 1 ? 'Organisation' : 'Organisationen'}</span>
                        <Icon name="arrow" />
                      </button>
                    </li>
                  ))}
                </ul>
              </section>
            ))
          )}
        </section>
      )}
    </>
  );
}
