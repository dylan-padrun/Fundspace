import { Icon } from './Icon';
import { request, type AssessmentSummary } from './api';
import { Card, Grid, PageControls } from './components';
import { labels } from './useAppState';
import type { AppState } from './useAppState';

type Props = Pick<
  AppState,
  | 'assessment'
  | 'assessmentPreview'
  | 'assessmentSummary'
  | 'busy'
  | 'filter'
  | 'jobId'
  | 'jobs'
  | 'perform'
  | 'profileId'
  | 'profiles'
  | 'provider'
  | 'resultMeta'
  | 'resultPage'
  | 'resultsStatus'
  | 'rows'
  | 'setAssessmentSummary'
  | 'setFilter'
  | 'setJobId'
  | 'setProfileId'
  | 'setResultPage'
  | 'settings'
>;

const ratingCategories = [
  ['suitable', 'Geeignet'],
  ['review', 'Weitere Abklärung erforderlich'],
  ['excluded', 'Nicht geeignet'],
] as const;

function RatingSummary({ summary }: { summary: AssessmentSummary }) {
  const { counts, total } = summary;
  const rated = ratingCategories.reduce((sum, [key]) => sum + (counts[key] ?? 0), 0);
  const unrated = counts.unrated ?? 0;
  const stale = counts.stale ?? 0;
  const failed = counts.failed ?? 0;
  const format = (count: number) => count.toLocaleString('de-CH');

  return (
    <Card title="Bewertungsübersicht" icon="spark">
      {total === 0 ? <p>Diese Recherche enthält noch keine Organisationen.</p>
        : rated === 0 ? (
          <div className="rating-summary-lead">
            <strong>Noch keine aktuellen Bewertungen</strong>
            {unrated > 0 && <p>{format(unrated)} {unrated === 1
              ? 'Organisation wartet auf eine Bewertung.'
              : 'Organisationen warten auf eine Bewertung.'}</p>}
          </div>
        ) : (
          <>
            <p className="rating-summary-lead">
              <strong>{format(rated)} von {format(total)}</strong> Organisationen aktuell bewertet
            </p>
            <dl className="rating-breakdown">
              {ratingCategories.map(([key, label]) => {
                const count = counts[key] ?? 0;
                return (
                  <div key={key} data-result={key}>
                    <dt>{label}</dt>
                    <dd>
                      <strong>{format(count)}</strong>
                      <span className="rating-track" aria-hidden="true">
                        <span style={{ width: `${count / rated * 100}%` }} />
                      </span>
                    </dd>
                  </div>
                );
              })}
            </dl>
            {unrated > 0 && <p>{format(unrated)} noch nicht bewertet</p>}
            {(counts.suitable ?? 0) > 0 &&
              <p>«Geeignet» bedeutet, dass sich eine Kontaktaufnahme lohnen kann.</p>}
          </>
        )}
      {(stale > 0 || failed > 0) && (
        <ul className="rating-follow-up" aria-label="Bewertungen zur Nachbearbeitung">
          {stale > 0 && <li><strong>{format(stale)}</strong> {stale === 1 ? 'veraltete Bewertung' : 'veraltete Bewertungen'}</li>}
          {failed > 0 && <li><strong>{format(failed)}</strong> {failed === 1 ? 'fehlgeschlagene Bewertung' : 'fehlgeschlagene Bewertungen'}</li>}
        </ul>
      )}
    </Card>
  );
}

export function renderAssessmentPage(state: Props) {
  const {
    assessment,
    assessmentPreview,
    assessmentSummary,
    busy,
    filter,
    jobId,
    jobs,
    perform,
    profileId,
    profiles,
    provider,
    resultMeta,
    resultPage,
    resultsStatus,
    rows,
    setAssessmentSummary,
    setFilter,
    setJobId,
    setProfileId,
    setResultPage,
    settings,
  } = state;
  const selectedProfile = profiles.find((p) => p.id === profileId);
  const activeForSelection =
    assessment.active && assessment.job_id === jobId && assessment.profile_id === profileId;
  const assessmentResult =
    assessment.job_id === jobId && assessment.profile_id === profileId ? assessment.result : null;
  const failed = assessmentResult?.failed ?? 0;
  const saved = (assessmentResult?.processed ?? 0) - failed;
  const startHint = assessment.active && !activeForSelection
    ? (assessment.job_id === jobId
      ? 'Für diese Recherche läuft bereits eine KI-Bewertung mit einem anderen Profil.'
      : 'Für eine andere Recherche läuft bereits eine KI-Bewertung. Du kannst hier starten, sobald sie abgeschlossen ist.')
    : !jobId || !profileId ? 'Wähle eine Recherche und ein Vereinsprofil.'
    : !selectedProfile ? 'Wähle ein verfügbares Vereinsprofil.'
    : provider === 'openai' && !settings?.openai_key_saved ? 'Hinterlege zuerst deinen OpenAI-Schlüssel in den Einstellungen.'
    : assessmentPreview?.to_process === 0 ? 'Für diesen Umfang gibt es keine Organisationen zu bewerten.'
    : '';
  return (
    <>
      <Card title="Bewertung vorbereiten" icon="spark">
        <div className="assessment-fields">
          <label>
            Recherche
            <select
              value={jobId}
              onChange={(e) => {
                setJobId(e.target.value);
                setResultPage(0);
                setAssessmentSummary(null);
              }}
            >
              <option value="">Recherche auswählen</option>
              {jobs.map((j) => (
                <option key={j.id} value={j.id}>
                  {j.title} · {j.date}
                </option>
              ))}
            </select>
          </label>
          <label>
            Vereinsprofil
            <select
              value={profileId}
              onChange={(e) => {
                setProfileId(e.target.value);
                setResultPage(0);
                setAssessmentSummary(null);
              }}
            >
              <option value="">Vereinsprofil auswählen</option>
              {profiles.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Bewertungsumfang
            <select value={filter} onChange={(e) => setFilter(e.target.value)}>
              {labels.map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
        </div>
        {selectedProfile?.assessment_problem && (
          <p role="status" className="callout warning">
            {selectedProfile.assessment_problem}
          </p>
        )}
        {assessmentPreview && (
          <p>
            {assessmentPreview.provider === 'openai'
              ? `OpenAI bewertet in diesem Lauf bis zu ${assessmentPreview.to_process} von ${assessmentPreview.candidates} ausgewählten Organisationen. `
              : `${assessmentPreview.to_process} ausgewählte Organisationen werden auf diesem Gerät bewertet. `}
            {assessmentPreview.not_sent > 0 && 'Danach kannst du die übrigen in weiteren Läufen bewerten. '}
            Modell {assessmentPreview.model}.
          </p>
        )}
        {provider === 'openai' ? (
          <div className="callout warning">
            <p>OpenAI erhält für die Bewertung den Text deines PDFs sowie Name, Rechtsform, Ort und Zweck der ausgewählten Organisationen. Bei neu hochgeladenen PDFs wird auch der Dateiname übertragen.</p>
            <p>Verwende ein PDF ohne sensible Daten. Es können Kosten entstehen. Die Nutzung der Daten für Modelltraining hängt von den Einstellungen deines API-Projekts ab.</p>
          </div>
        ) : <p className="callout">Ollama verarbeitet dein Bewertungs-PDF und die Registerdaten auf diesem Gerät.</p>}
        {activeForSelection && (
          <p role="status" className="processing">
            Bewertung läuft: {assessment.processed || 0} von{' '}
            {assessment.count || assessmentPreview?.to_process || 0} verarbeitet. Die Ergebnisse werden
            lokal gespeichert.
          </p>
        )}
        {assessmentResult?.finished && (
          <p role={assessmentResult.message || assessmentResult.failed === 0 ? 'status' : 'alert'}>
            {assessmentResult.message ||
              `${saved} ${saved === 1 ? 'Bewertung' : 'Bewertungen'} gespeichert. ${failed} ${failed === 1 ? 'Bewertung' : 'Bewertungen'} fehlgeschlagen.`}
          </p>
        )}
        {startHint && <p role="status">{startHint}</p>}
        <div className="actions">
          <button
            className="primary"
            disabled={
              busy ||
              !jobId ||
              !profileId ||
              !selectedProfile || Boolean(selectedProfile.assessment_problem) ||
              !assessmentPreview?.to_process ||
              (provider === 'openai' && !settings?.openai_key_saved) ||
              assessment.active
            }
            onClick={() =>
              void perform('Bewertung gestartet', () =>
                request('/assessments', {
                  method: 'POST',
                  body: JSON.stringify({
                    job_id: jobId,
                    profile_id: profileId,
                    mode: filter,
                    confirmation: assessmentPreview?.confirmation,
                  }),
                }),
              )
            }
          >
            {provider === 'openai' ? 'Mit OpenAI bewerten' : 'Lokal bewerten'}
          </button>
        </div>
      </Card>
      {jobId && profileId && assessmentSummary && (
        <RatingSummary summary={assessmentSummary} />
      )}
      {jobId && profileId && (
        <Card icon="list" title="Ergebnisse">
          {resultsStatus === 'loading' ? <p role="status">Ergebnisse werden geladen …</p>
            : resultsStatus === 'error' ? <p role="alert">Die Ergebnisse konnten nicht geladen werden.</p>
            : rows.length ? <Grid rows={rows} />
            : <p>Diese Recherche enthält noch keine Organisationen.</p>}
          {resultsStatus === 'ready' && <PageControls page={resultPage} total={resultMeta.visible} onChange={setResultPage} />}
          <p>Die Excel-Datei enthält alle gespeicherten Organisationen mit ihrem aktuellen Bewertungsstand.</p>
          <div className="actions">
            <button
              className="primary"
              disabled={busy}
              onClick={() =>
                void perform('Recherche mit KI-Bewertungen als Excel exportiert', () =>
                  request('/researches/' + jobId + '/export?profile_id=' + profileId),
                )
              }
            >
              <Icon name="download" /> Recherche mit KI-Bewertungen als Excel exportieren
            </button>
          </div>
        </Card>
      )}
    </>
  );
}
