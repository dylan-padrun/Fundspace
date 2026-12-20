import { lazy, Suspense } from 'react';
import { flushSync } from 'react-dom';
import { Icon } from './Icon';
import { areaLabel, formLabels, formSummary, townLabel } from './researchLabels';
import { Status, researchStatusLabel } from './components';
import type { AppState } from './useAppState';

const ResearchMap = lazy(() => import('./ResearchMap').catch(() => ({
  default: () => (
    <p role="alert">Die lokale Karte konnte nicht geladen werden. Öffne die Liste oder lade die Seite neu.</p>
  ),
})));

type Props = Pick<
  AppState,
  | 'busy'
  | 'archiveOpen'
  | 'switchArchive'
  | 'listPage'
  | 'setListPage'
  | 'listSort'
  | 'setListSort'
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
          Neu beginnen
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
  listSort, setListSort, archiveOpen, switchArchive,
}: Props) {
  function changeView(next: AppState['researchView']) {
    if (researchView === next) return;
    if (!document.startViewTransition || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setResearchView(next);
      return;
    }
    document.startViewTransition(() => flushSync(() => setResearchView(next)));
  }

  const statuses = new Set(jobs.map((job) => researchStatusLabel(job.status)));
  if (statusFilter !== 'Alle Status') statuses.add(statusFilter);
  return (
    <div className="collection-toolbar">
      <div className="filters">
        <label className="search">
          <Icon name="research" />
          <input type="search" aria-label="Recherchen suchen" placeholder="Gemeinde, Rechtsform oder Datum"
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
        {researchView === 'list' && (
          <select className="list-sort" aria-label="Sortierung" value={listSort}
            onChange={(event) => setListSort(event.target.value)}>
            <option value="newest">Neueste zuerst</option>
            <option value="oldest">Älteste zuerst</option>
            <option value="name">Nach Recherchetitel</option>
          </select>
        )}
        {(researchQuery || statusFilter !== 'Alle Status') && (
          <button className="link" onClick={() => {
            setResearchQuery('');
            setStatusFilter('Alle Status');
          }}>Filter zurücksetzen</button>
        )}
      </div>
      <div className="switch" role="group" aria-label="Ansicht">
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
      <button className="archive-switch" aria-pressed={archiveOpen} onClick={switchArchive}>
        {archiveOpen ? 'Archiv verlassen' : 'Archiv'}
      </button>
    </div>
  );
}

const pageSize = 25;
const priority = (status: string) => {
  if (status === 'Läuft' || status === 'Pause angefordert') return 0;
  if (status === 'Pausiert' || status === 'Unterbrochen') return 1;
  return 2;
};
const time = (date?: string) => Date.parse(date ?? '') || 0;

export function ResearchOverview(state: Props) {
  const {
    jobs, openResearch, researchQuery, statusFilter, researchView, researchesLoaded,
    listSort, listPage, setListPage, archiveOpen,
  } = state;
  const collection = jobs.filter((job) => Boolean(job.archived) === archiveOpen);
  const terms = researchQuery.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const visible = collection.filter((job) => {
    if (statusFilter !== 'Alle Status' && researchStatusLabel(job.status) !== statusFilter) return false;
    if (!terms.length) return true;
    const text = [job.title, job.date, ...(job.towns ?? []).map(townLabel), ...formLabels(job),
      job.all_forms ? 'Alle Rechtsformen' : ''].join(' ').toLocaleLowerCase();
    return terms.every((term) => text.includes(term));
  });
  visible.sort((a, b) => priority(a.status) - priority(b.status) ||
    (listSort === 'name' ? a.title.localeCompare(b.title, 'de-CH') : 0) ||
    (listSort === 'oldest' ? time(a.created_at) - time(b.created_at) : time(b.created_at) - time(a.created_at)) ||
    a.id.localeCompare(b.id));

  const pages = Math.ceil(visible.length / pageSize);
  const page = Math.max(0, Math.min(listPage, pages - 1));
  const start = page * pageSize;
  function changePage(next: number) {
    setListPage(next);
    requestAnimationFrame(() => document.querySelector<HTMLButtonElement>('.research-list tbody button')?.focus());
  }
  return (
    <>
      <div className="library-title">
        <h1>{archiveOpen ? 'Archiv' : 'Meine Recherchen'}</h1>
        {jobs.length > 0 && <StartActions {...state} />}
      </div>
      {!researchesLoaded && !state.notice && <p>Recherchen werden geladen …</p>}
      {researchesLoaded && !jobs.length && (
        <section className="empty">
          <Icon name="collection" size={48} />
          <h2>Noch keine Recherchen</h2>
          <p>Wähle Gemeinden und Rechtsformen, um potenzielle Geldgeber im Handelsregister zu finden.</p>
          <StartActions {...state} />
        </section>
      )}
      {jobs.length > 0 && (
        <section className="library" aria-label="Gespeicherte Recherchen">
          <CollectionToolbar {...state} jobs={collection} />
          {!visible.length ? (
            <div className="empty">
              <h2>{!collection.length ? (archiveOpen ? 'Das Archiv ist leer' : 'Alle Recherchen sind im Archiv') : 'Keine Recherche entspricht deiner Suche oder dem gewählten Status'}</h2>
            </div>
          ) : researchView === 'map' ? (
            <Suspense fallback={<p>Karte wird geladen …</p>}>
              <ResearchMap
                key={JSON.stringify([archiveOpen, researchQuery, statusFilter, state.mapPlace])}
                jobs={visible} openResearch={openResearch}
                selected={state.mapPlace} setSelected={state.selectMapPlace}
                coverage={state.coverage} setCoverage={state.setCoverage}
              />
            </Suspense>
          ) : (
            <>
              <table className="research-list" aria-label={archiveOpen ? 'Archivierte Recherchen' : 'Meine Recherchen'}>
                <thead>
                  <tr>
                    <th scope="col">Gebiet und Rechtsformen</th>
                    <th scope="col">Erstellt</th>
                    <th scope="col">Abruf</th>
                    <th scope="col">Organisationen</th>
                  </tr>
                </thead>
                <tbody>
                  {visible.slice(start, start + pageSize).map((job) => (
                    <tr key={job.id}>
                      <td>
                        <button onClick={() => openResearch(job.id)} aria-describedby={'info-' + job.id}>
                          {areaLabel(job, researchQuery)}
                          <small>{formSummary(job)}</small>
                        </button>
                      </td>
                      <td id={'info-' + job.id}>{job.date}</td>
                      <td><Status value={job.status} />{job.partial && job.status === 'Downloadlimit erreicht' && <small>Die gewählte Anzahl wurde verarbeitet.</small>}</td>
                      <td>
                        <span>{job.saved.toLocaleString('de-CH')}<span className="saved-label"> gespeichert</span></span>
                        <Icon name="arrow" size={18} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <nav className="research-pagination" aria-label="Seiten der Rechercheliste">
                {pages > 1 && <button disabled={!page} onClick={() => changePage(page - 1)}>Vorherige Seite</button>}
                <span role="status">{start + 1}–{Math.min(start + pageSize, visible.length)} von {visible.length} {visible.length === 1 ? 'Recherche' : 'Recherchen'}</span>
                {pages > 1 && <button disabled={page + 1 >= pages} onClick={() => changePage(page + 1)}>Nächste Seite</button>}
              </nav>
            </>
          )}
        </section>
      )}
    </>
  );
}
