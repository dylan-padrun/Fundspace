import { Icon } from './Icon';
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
>;

export function renderResearchOverview(state: Props) {
  const {
    jobs, navigate, openResearch, researchQuery, resetSearchSelection, setResearchQuery, setStatusFilter,
    statusFilter, step, townIds,
  } = state;
  const draft = step > 0 || townIds.length > 0;
  const statuses = ['Alle Status', ...Array.from(new Set(jobs.map((j) => j.status))).sort()];
  const terms = researchQuery.trim().toLocaleLowerCase().split(/\s+/);
  const visible = jobs.filter(
    (j) =>
      (statusFilter === 'Alle Status' || j.status === statusFilter) &&
      terms.every((term) => `${j.title} ${j.date}`.toLocaleLowerCase().includes(term)),
  );
  return (
    <>
      <section className="panorama">
        <h1>Meine Recherchen</h1>
        <p>Finde potenzielle Geldgeber im Schweizer Handelsregister.</p>
        <div className="panorama-actions">
          <button className="primary" onClick={() => navigate('Neue Recherche')}>
            <Icon name={draft ? 'arrow' : 'plus'} />
            {draft ? 'Entwurf fortsetzen' : 'Neue Recherche'}
          </button>
          {draft && (
            <button className="link" onClick={() => {
              resetSearchSelection();
              navigate('Neue Recherche');
            }}>
              Auswahl zurücksetzen
            </button>
          )}
        </div>
      </section>
      <section className="library">
        <div className="library-head">
          <h2>Gespeicherte Recherchen <span className="count">{jobs.length}</span></h2>
          {jobs.length > 0 && (
            <div className="filters">
              <div className="control">
                <Icon name="research" size={18} />
                <input
                  type="search"
                  aria-label="Recherchen suchen"
                  placeholder="Gemeinde oder Datum"
                  value={researchQuery}
                  onChange={(e) => setResearchQuery(e.target.value)}
                />
              </div>
              <div className="control">
                <Icon name="filter" size={18} />
                <select
                  aria-label="Status"
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                >
                  {statuses.map((s) => <option key={s}>{s}</option>)}
                </select>
                <Icon name="down" size={16} />
              </div>
            </div>
          )}
        </div>
        {!jobs.length ? (
          <div className="empty">
            <div className="folder-art"><Icon name="folder" size={46} /><Icon name="research" size={29} /></div>
            <h3>Noch keine Recherchen</h3>
            <p>Sobald du eine Recherche startest, findest du hier ihren Fortschritt und die Ergebnisse.</p>
          </div>
        ) : !visible.length ? (
          <div className="empty">
            <h3>Keine passende Recherche</h3>
            <button className="link" onClick={() => {
              setResearchQuery('');
              setStatusFilter('Alle Status');
            }}>Filter zurücksetzen</button>
          </div>
        ) : (
          <table className="researches">
            <thead>
              <tr>
                <th>Recherche</th>
                <th>Erstellt am</th>
                <th>Organisationen</th>
                <th>Status</th>
                <th aria-label="Aktion" />
              </tr>
            </thead>
            <tbody>
              {visible.map((j) => (
                <tr key={j.id}>
                  <td>
                    <div className="place"><span><Icon name="pin" /></span>{j.title}</div>
                  </td>
                  <td>{j.date}</td>
                  <td>{j.saved.toLocaleString('de-CH')} <span className="mobile-label">gespeichert</span></td>
                  <td><Status value={j.status} /></td>
                  <td>
                    <button className="link" onClick={() => openResearch(j.id)}>
                      Öffnen <Icon name="arrow" size={17} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}
