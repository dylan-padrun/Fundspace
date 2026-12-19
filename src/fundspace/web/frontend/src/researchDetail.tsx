import { Icon } from './Icon';
import { request } from './api';
import { Card, Field, Grid, PageControls, Status } from './components';
import type { AppState } from './useAppState';

type Props = Pick<
  AppState,
  | 'busy'
  | 'chosenJob'
  | 'jobId'
  | 'manual'
  | 'navigate'
  | 'perform'
  | 'profileId'
  | 'profiles'
  | 'query'
  | 'refresh'
  | 'resultMeta'
  | 'resultPage'
  | 'rows'
  | 'setManual'
  | 'setProfileId'
  | 'setQuery'
  | 'setResultPage'
>;

export function renderResearchDetail(state: Props) {
  const {
    busy,
    chosenJob,
    jobId,
    manual,
    navigate,
    perform,
    profileId,
    profiles,
    query,
    refresh,
    resultMeta,
    resultPage,
    rows,
    setManual,
    setProfileId,
    setQuery,
    setResultPage,
  } = state;
  if (!chosenJob)
    return (
      <Card title="Recherche wählen">
        <button onClick={() => navigate('Meine Recherchen')}>Zur Übersicht</button>
      </Card>
    );
  const waiting =
    chosenJob.request_state?.phase === 'waiting' || chosenJob.request_state?.phase === 'backoff';
  const seconds =
    waiting && chosenJob.request_state
      ? Math.max(0, Math.ceil(chosenJob.request_state.until - Date.now() / 1000))
      : 0;
  return (
    <>
      <Card title="Recherchefortschritt" icon="pin">
        <div className="progress-heading">
          <Status value={chosenJob.status} />
          {chosenJob.limit != null && <span>{chosenJob.processed} von {chosenJob.limit} Einträgen</span>}
        </div>
        {chosenJob.limit != null && (
          <progress max={chosenJob.limit} value={Math.min(chosenJob.processed, chosenJob.limit)}
            aria-label="Verarbeitete Registereinträge" />
        )}
        <div className="summary-grid progress-summary">
          <div><strong>{chosenJob.estimated_total ?? '–'}</strong>Registertreffer</div>
          <div><strong>{chosenJob.processed ?? '–'}</strong>Einträge verarbeitet</div>
          <div><strong>{chosenJob.saved}</strong>Organisationen gespeichert</div>
        </div>
        {chosenJob.partial && (
          <p className="notice">
            Teilstand · Der Bestand ist möglicherweise unvollständig. Du kannst den aktuellen Stand trotzdem
            exportieren.
          </p>
        )}
        {chosenJob.missing_purpose ? (
          <p>{chosenJob.missing_purpose} gespeicherte Organisationen ohne Zweckangabe.</p>
        ) : null}
        {waiting && (
          <p role="status">
            {chosenJob.request_state?.phase === 'backoff'
              ? 'Wartezeit nach einem Verbindungsfehler'
              : 'Wartezeit zwischen Registeranfragen'}{' '}
            · nächste Anfrage frühestens in{' '}
            {Math.floor(seconds / 60)
              .toString()
              .padStart(2, '0')}
            :{(seconds % 60).toString().padStart(2, '0')} · {chosenJob.request_state?.seconds} Sekunden
            Abrufabstand.
          </p>
        )}
        {chosenJob.request_state?.phase === 'request' && (
          <p role="status">Registerdaten werden abgerufen.</p>
        )}
        {chosenJob.error && (
          <p className="notice" role="alert">
            {chosenJob.error}
          </p>
        )}
        {chosenJob.status === 'Abgeschlossen' && (
          <p>
            Die Recherche ist abgeschlossen. Die Registerabdeckung ist damit nicht vollständig bestätigt.
          </p>
        )}
        {chosenJob.status === 'Downloadlimit erreicht' && (
          <p>Der gewählte Umfang ist verarbeitet. Es können weitere passende Einträge existieren.</p>
        )}
        <div className="actions progress-actions">
          <button
            className="link"
            disabled={busy}
            onClick={() =>
              void perform('Registerliste heruntergeladen', () =>
                request('/researches/' + jobId + '/export'),
              )
            }
          >
            <Icon name="download" /> {chosenJob.partial ? 'Teilstand als Excel herunterladen' : 'Excel herunterladen'}
          </button>
          <button
            onClick={() => {
              navigate('KI-Bewertungen');
              setProfileId(profileId || profiles[0]?.id || '');
            }}
          >
            <Icon name="spark" /> Diese Recherche bewerten
          </button>
          {chosenJob.status === 'Läuft' ? (
            <button className="primary" disabled={busy}
              onClick={() =>
                void perform('Pause angefordert', () =>
                  request('/researches/' + jobId + '/pause', { method: 'POST' }),
                )
              }
            >
              Abruf pausieren
            </button>
          ) : ['Pausiert', 'Unterbrochen', 'Konfiguriert'].includes(chosenJob.status) ? (
            <button className="primary" disabled={busy}
              onClick={() =>
                void perform('Recherche fortgesetzt', () =>
                  request('/researches/' + jobId + '/resume', { method: 'POST' }),
                )
              }
            >
              Fortsetzen
            </button>
          ) : (
            <button className="primary" onClick={() => document.getElementById('results')?.focus()}>
              Zur Ergebnisliste
            </button>
          )}
        </div>
        {chosenJob.counters && Object.keys(chosenJob.counters).length > 0 && (
          <details>
            <summary>Abrufdetails</summary>
            <p>
              Lokal wiederverwendet: {chosenJob.counters.reused || 0} · Nicht passend:{' '}
              {chosenJob.counters.not_matching || 0} · Nicht mehr verfügbar:{' '}
              {chosenJob.counters.missing || 0} · Zu prüfen: {chosenJob.counters.review || 0}
            </p>
          </details>
        )}
      </Card>
      <Card title="Organisationen" icon="building">
        <div className="toolbar">
          <input type="search"
            id="results"
            aria-label="Organisation suchen"
            placeholder="Organisation suchen"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setResultPage(0);
            }}
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                e.preventDefault();
                void refresh();
              }
            }}
          />
          <button onClick={() => void refresh()}>Suchen</button>
          <button
            disabled={chosenJob.status === 'Läuft' || chosenJob.status === 'Pause angefordert'}
            onClick={() => setManual(!manual)}
          >
            <Icon name="plus" /> Organisation ergänzen
          </button>
        </div>
        {manual && (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const f = new FormData(e.currentTarget);
              void perform('Organisation gespeichert', () =>
                request('/researches/' + jobId + '/organizations', {
                  method: 'POST',
                  body: JSON.stringify(Object.fromEntries(f)),
                }),
              ).then((result) => {
                if (result) setManual(false);
              });
            }}
          >
            <Field label="Organisation" name="name" required />
            <Field label="Rechtsform / Typ" name="form" />
            <Field label="Ort" name="town" />
            <Field label="Zweck / Tätigkeit" name="purpose" />
            <Field label="Quelle" name="source" required />
            <div className="actions">
              <button type="button" onClick={() => setManual(false)}>Abbrechen</button>
              <button className="primary" disabled={busy}>Speichern</button>
            </div>
          </form>
        )}
        <p>
          {resultMeta.visible} {resultMeta.visible === 1 ? 'passende Organisation' : 'passende Organisationen'}.
          Der Export enthält den vollständigen gespeicherten
          Stand.
        </p>
        {!rows.length ? <p>Keine Organisationen für diese Suche.</p> : <Grid rows={rows} />}
        <PageControls page={resultPage} total={resultMeta.visible} onChange={setResultPage} />
      </Card>
    </>
  );
}
