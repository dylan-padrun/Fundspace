import { Card } from './components';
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
>;

export function renderResearchOverview(state: Props) {
  const {
    jobs,
    navigate,
    openResearch,
    researchQuery,
    resetSearchSelection,
    setResearchQuery,
    setStatusFilter,
    statusFilter,
  } = state;
  const statuses = ['Alle Status', ...Array.from(new Set(jobs.map((j) => j.status))).sort()];
  const visible = jobs.filter(
    (j) =>
      (statusFilter === 'Alle Status' || j.status === statusFilter) &&
      researchQuery
        .trim()
        .toLocaleLowerCase()
        .split(/\s+/)
        .every((term) => `${j.title} ${j.date}`.toLocaleLowerCase().includes(term)),
  );
  return (
    <>
      <div className="actions">
        <button
          className="primary"
          onClick={() => {
            resetSearchSelection();
            navigate('Neue Recherche');
          }}
        >
          Neue Recherche
        </button>
      </div>
      {!jobs.length ? (
        <Card title="Noch keine Recherchen">
          <p>Erstelle eine Recherche, um eine Registerliste aufzubauen.</p>
        </Card>
      ) : (
        <Card title="Gespeicherte Recherchen">
          <div className="toolbar">
            <input
              aria-label="Recherchen suchen"
              placeholder="Gemeinde oder Datum"
              value={researchQuery}
              onChange={(e) => setResearchQuery(e.target.value)}
            />
            <label>
              Status
              <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
                {statuses.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
          </div>
          {!visible.length ? (
            <p>Keine passende Recherche. Ändere Suchbegriff oder Statusfilter.</p>
          ) : (
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    <th>Recherche</th>
                    <th>Datum</th>
                    <th>Gespeichert</th>
                    <th>Status</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {visible.map((j) => (
                    <tr key={j.id}>
                      <td>{j.title}</td>
                      <td>{j.date}</td>
                      <td>{j.saved}</td>
                      <td>{j.status}</td>
                      <td>
                        <button
                          onClick={() => {
                            openResearch(j.id);
                          }}
                        >
                          Öffnen
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      )}
    </>
  );
}
