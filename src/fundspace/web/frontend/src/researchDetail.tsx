import { useState } from 'react';
import { Icon } from './Icon';
import { request, type Research } from './api';
import { Card, Field, Grid, PageControls, Status } from './components';
import { areaLabel, formLabels, formSummary, townLabel } from './researchLabels';
import type { AppState } from './useAppState';

type Props = Pick<AppState,
  | 'busy' | 'chosenJob' | 'jobId' | 'manual' | 'moveResearch' | 'navigate' | 'perform'
  | 'profileId' | 'profiles' | 'query' | 'refresh' | 'resultMeta' | 'resultPage' | 'rows'
  | 'setManual' | 'setProfileId' | 'setQuery' | 'setResultPage' | 'researchesLoaded'
>;

function ResearchCriteria({ job }: { job: Research }) {
  const [search, setSearch] = useState('');
  const towns = job.towns ?? [];
  const term = search.trim().toLocaleLowerCase();
  const matches = term ? towns.filter((town) => townLabel(town).toLocaleLowerCase().includes(term)) : towns;
  const forms = formLabels(job);
  const counters = job.counters;
  return (
    <details className="criteria">
      <summary>
        Suchkriterien und Abrufdetails
        {towns.length > 0 && ` · ${towns.length} ${towns.length === 1 ? 'Gemeinde' : 'Gemeinden'}`}
      </summary>
      <div className="criteria-content">
        <dl>
          <dt>Registertreffer bei der Zählung</dt><dd>{job.estimated_total?.toLocaleString('de-CH') ?? '–'}</dd>
          <dt>Gewählter Umfang</dt><dd>{job.limit?.toLocaleString('de-CH') ?? '–'}</dd>
          <dt>Einträge verarbeitet</dt><dd>{job.processed?.toLocaleString('de-CH') ?? '–'}</dd>
          <dt>Organisationen gespeichert</dt><dd>{job.saved.toLocaleString('de-CH')}</dd>
          <dt>Abrufabstand</dt><dd>{job.interval_seconds ? `${job.interval_seconds} Sekunden` : '–'}</dd>
        </dl>
        <div>
          <h3>Rechtsformen</h3>
          <p>{job.all_forms ? 'Alle Rechtsformen' : forms.join(', ') || 'Keine Angabe'}</p>
          {towns.length > 0 && (
            <>
              <h3>Gemeinden</h3>
              {towns.length > 1 && (
                <input type="search" aria-label="In gewählten Gemeinden suchen" placeholder="Gemeinde oder Kanton suchen"
                  value={search} onChange={(event) => setSearch(event.target.value)} />
              )}
              <ul tabIndex={matches.length > 8 ? 0 : undefined} aria-label="Gewählte Gemeinden">
                {matches.map((town, index) => <li key={town.bfsId ?? index}>{townLabel(town)}</li>)}
              </ul>
              {!matches.length && <p role="status">Keine passende Gemeinde.</p>}
            </>
          )}
        </div>
      </div>
      {counters && Object.keys(counters).length > 0 && (
        <p>{counters.reused ?? 0} lokal wiederverwendet · {counters.not_matching ?? 0} nicht passend ·{' '}
          {counters.missing ?? 0} nicht mehr verfügbar · {counters.review ?? 0} zu prüfen</p>
      )}
      <p>Die Registerdaten stammen aus LINDAS oder aus älteren Zefix-Abrufen.
        Die Registerabdeckung kann unvollständig sein. Die Excel-Datei weist die Herkunft je Eintrag aus.</p>
    </details>
  );
}

function ResearchProgress({ job }: { job: Research }) {
  const phase = job.request_state?.phase;
  const waiting = phase === 'waiting' || phase === 'backoff';
  const seconds = Math.max(0, Math.ceil((job.request_state?.until ?? 0) - Date.now() / 1000));
  return (
    <div className="research-progress">
      {job.limit != null && (
        <>
          <span>{job.processed} von {job.limit} gewählten Registereinträgen verarbeitet</span>
          <progress max={job.limit} value={Math.min(job.processed, job.limit)} aria-label="Verarbeitete Registereinträge" />
        </>
      )}
      {waiting && (
        <p role="status">
          {phase === 'backoff' ? 'Wartezeit nach einem Verbindungsfehler' : 'Wartezeit zwischen Registeranfragen'}
          {' · nächste Anfrage frühestens in '}
          {Math.floor(seconds / 60).toString().padStart(2, '0')}:{(seconds % 60).toString().padStart(2, '0')}
          {' · '}{job.request_state?.seconds} Sekunden Abrufabstand
        </p>
      )}
      {phase === 'request' && <p role="status">Registerdaten werden abgerufen.</p>}
    </div>
  );
}

function ManualOrganization({ jobId, perform, setManual, busy }: Props) {
  return (
    <form className="manual-organization" onSubmit={(event) => {
      event.preventDefault();
      const fields = new FormData(event.currentTarget);
      void perform('Organisation gespeichert', () =>
        request('/researches/' + jobId + '/organizations', {
          method: 'POST',
          body: JSON.stringify(Object.fromEntries(fields)),
        }),
      ).then((result) => {
        if (result) setManual(false);
      });
    }}>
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
  );
}

export function ResearchDetail(state: Props) {
  const { busy, chosenJob: job, jobId, manual, moveResearch, navigate, perform, profileId, profiles,
    query, refresh, resultMeta, resultPage, rows, setManual, setProfileId, setQuery, setResultPage } = state;
  const [more, setMore] = useState(false);
  if (!job) return <p role="status">{state.researchesLoaded ? 'Recherche wird geöffnet …' : 'Recherchen werden geladen …'}</p>;
  if (job.status === 'Sicherung prüfen') {
    return <Card title={job.title}><p role="alert">Die Recherche konnte nicht gelesen werden. Bitte Sicherung prüfen.</p></Card>;
  }
  const running = job.status === 'Läuft' || job.status === 'Pause angefordert';
  const resumable = ['Pausiert', 'Unterbrochen', 'Konfiguriert'].includes(job.status);
  const paused = job.status === 'Pausiert';
  const finished = ['Abgeschlossen', 'Downloadlimit erreicht', 'Manuelle Liste'].includes(job.status);
  const assessment = (
    <button onClick={() => {
      navigate('KI-Bewertungen');
      setProfileId(profileId || profiles[0]?.id || '');
    }}>
      <Icon name="spark" /> KI-Bewertung
    </button>
  );
  return (
    <div className="research-detail">
      <div className="research-heading">
        <h1 tabIndex={-1}>{areaLabel(job)}</h1>
        <Status value={job.status} />
        {job.archived && <span>Archiviert</span>}
      </div>
      <p className="research-meta">{[formSummary(job), job.date].filter(Boolean).join(' · ')}</p>
      {(running || paused) && <ResearchProgress job={job} />}
      {job.partial && (
        <p className="partial">
          <strong>Teilstand</strong>
          {job.status === 'Downloadlimit erreicht'
            ? ' · Gewählter Umfang verarbeitet. Weitere passende Einträge können vorhanden sein.'
            : ' · Der gespeicherte Bestand kann unvollständig sein.'}
        </p>
      )}
      {job.error && <p className="notice warning" role="alert">{job.error}</p>}
      {resumable && <p className="resume-info">Beim Fortsetzen ruft Fundspace weitere Registereinträge aus LINDAS ab und speichert sie lokal.</p>}
      <div className="research-actions">
        {job.archived ? (
          <button className="primary" disabled={busy} onClick={moveResearch}>Wiederherstellen</button>
        ) : running ? (
          <button className="primary" disabled={busy || job.status === 'Pause angefordert'}
            onClick={() => void perform('Pause angefordert', () => request('/researches/' + jobId + '/pause', { method: 'POST' }))}>
            {job.status === 'Pause angefordert' ? 'Pause angefordert' : 'Abruf pausieren'}
          </button>
        ) : resumable && (
          <button className="primary" disabled={busy}
            onClick={() => void perform('Recherche fortgesetzt', () => request('/researches/' + jobId + '/resume', { method: 'POST' }))}>
            Abruf fortsetzen
          </button>
        )}
        <button className={finished && !job.archived ? 'primary' : undefined} disabled={busy}
          onClick={() => void perform('Registerliste heruntergeladen', () => request('/researches/' + jobId + '/export'))}>
          <Icon name="download" /> {job.partial ? 'Teilstand als Excel' : 'Excel herunterladen'}
        </button>
        {finished && !job.archived && assessment}
        <button className="link" aria-expanded={more} onClick={() => setMore(!more)}>
          Weitere Aktionen <Icon name="down" size={16} />
        </button>
      </div>
      {more && (
        <div className="research-actions secondary-actions">
          {(!finished || job.archived) && assessment}
          {!running && !job.archived && (
            <button disabled={busy} onClick={() => { setManual(true); setMore(false); }}>
              <Icon name="plus" /> Organisation ergänzen
            </button>
          )}
          {finished && !job.archived && <button disabled={busy} onClick={moveResearch}>Archivieren</button>}
        </div>
      )}
      {manual && !running && !job.archived && <ManualOrganization {...state} />}
      {job.status !== 'Manuelle Liste' && <ResearchCriteria job={job} />}
      <div className="results-heading">
        <h2>{job.saved.toLocaleString('de-CH')} {job.saved === 1 ? 'Organisation' : 'Organisationen'}</h2>
        <form role="search" onSubmit={(event) => { event.preventDefault(); refresh(); }}>
          <input type="search" aria-label="Organisation suchen" placeholder="Organisation suchen"
            value={query} onChange={(event) => { setQuery(event.target.value); setResultPage(0); }} />
          <button aria-label="Suchen"><Icon name="research" /></button>
        </form>
      </div>
      {query && <p role="status">{resultMeta.visible} Treffer · Excel enthält den gesamten gespeicherten Stand.</p>}
      {job.missing_purpose ? <p>{job.missing_purpose} Organisationen ohne Zweckangabe.</p> : null}
      {!rows.length ? <p>{query ? 'Keine Organisationen für diese Suche.' : job.saved ? 'Organisationen werden geladen …' :
        'Noch keine Organisationen gespeichert.'}</p> : <Grid rows={rows} research />}
      <PageControls page={resultPage} total={resultMeta.visible} onChange={setResultPage} />
    </div>
  );
}
