import { flushSync } from 'react-dom';
import { Icon } from './Icon';
import { ResearchMark } from './ResearchMark';
import { Status } from './components';
import type { AppState } from './useAppState';

type Props = Pick<
  AppState,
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

function StartActions({ navigate, resetSearchSelection, step, townIds }: Props) {
  const draft = step > 0 || townIds.length > 0;
  return (
    <div className="start-actions">
      {draft && (
        <button className="link" onClick={() => {
          resetSearchSelection();
          navigate('Neue Recherche');
        }}>
          Auswahl zurücksetzen
        </button>
      )}
      <button className="primary" onClick={() => navigate('Neue Recherche')}>
        <Icon name={draft ? 'arrow' : 'plus'} />
        {draft ? 'Entwurf fortsetzen' : 'Neue Recherche'}
      </button>
    </div>
  );
}

function CollectionToolbar({
  jobs, researchQuery, setResearchQuery, statusFilter, setStatusFilter, researchView, setResearchView,
}: Props) {
  function changeView(next: AppState['researchView']) {
    if (researchView === next) return;
    if (!document.startViewTransition || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setResearchView(next);
      return;
    }
    document.startViewTransition(() => flushSync(() => setResearchView(next)));
  }

  const statuses = ['Alle Status', ...Array.from(new Set(jobs.map((j) => j.status))).sort()];
  return (
    <div className="collection-toolbar">
      <div className="control search">
        <Icon name="research" size={19} />
        <input
          type="search"
          aria-label="Recherchen suchen"
          placeholder="Gemeinde oder Datum suchen"
          value={researchQuery}
          onChange={(e) => setResearchQuery(e.target.value)}
        />
      </div>
      <div className="control filter">
        <Icon name="filter" size={17} />
        <select
          aria-label="Status"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          {statuses.map((s) => <option key={s}>{s}</option>)}
        </select>
        <Icon name="down" size={15} />
      </div>
      <div className="switch" role="group" aria-label="Ansicht">
        <button
          aria-pressed={researchView === 'gallery'}
          aria-label="Galerie"
          title="Galerie"
          onClick={() => changeView('gallery')}
        >
          <Icon name="gallery" size={18} />
        </button>
        <button
          aria-pressed={researchView === 'list'}
          aria-label="Liste"
          title="Liste"
          onClick={() => changeView('list')}
        >
          <Icon name="rows" size={19} />
        </button>
      </div>
    </div>
  );
}

export function renderResearchOverview(state: Props) {
  const {
    jobs, openResearch, researchQuery, setResearchQuery, setStatusFilter, statusFilter,
    researchView, researchesLoaded,
  } = state;
  const terms = researchQuery.trim().toLocaleLowerCase().split(/\s+/);
  const visible = jobs.filter(
    (j) =>
      (statusFilter === 'Alle Status' || j.status === statusFilter) &&
      terms.every((term) => `${j.title} ${j.date}`.toLocaleLowerCase().includes(term)),
  );

  return (
    <>
      <div className="library-title">
        <h1>
          Meine Recherchen
          {jobs.length > 0 && <sup>{visible.length}</sup>}
        </h1>
        {(!researchesLoaded || jobs.length > 0) && <StartActions {...state} />}
      </div>
      {researchesLoaded && jobs.length === 0 && (
        <section className="empty introduction">
          <div className="specimens" aria-hidden="true">
            <span className="print motif-3 palette-1" />
            <span className="print motif-1 palette-2" />
            <span className="print motif-0 palette-0" />
          </div>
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
              <button className="link" onClick={() => {
                setResearchQuery('');
                setStatusFilter('Alle Status');
              }}>Filter zurücksetzen</button>
            </div>
          ) : (
            <ul className={researchView}>
              {visible.map((job) => (
                <li key={job.id} className="entry">
                  <ResearchMark id={job.id} />
                  <div className="identity">
                    <h2 className="place">{job.title}</h2>
                    <span className="date">{job.date}</span>
                  </div>
                  <div className="entry-meta">
                    <span className="saved">
                      <Icon name="building" size={16} />
                      {job.saved.toLocaleString('de-CH')} {job.saved === 1 ? 'Organisation' : 'Organisationen'}
                    </span>
                    <Status value={job.status} />
                  </div>
                  <button
                    className="open"
                    aria-label="Öffnen"
                    title={`${job.title} öffnen`}
                    onClick={() => openResearch(job.id)}
                  >
                    <Icon name="open" size={20} />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}
    </>
  );
}
