import { Icon } from './Icon';
import { request } from './api';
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
  | 'rows'
  | 'setAssessmentSummary'
  | 'setFilter'
  | 'setJobId'
  | 'setProfileId'
  | 'setResultPage'
  | 'settings'
>;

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
    rows,
    setAssessmentSummary,
    setFilter,
    setJobId,
    setProfileId,
    setResultPage,
    settings,
  } = state;
  const countLabels = [
    ['Geeignet', 'suitable'],
    ['Weitere Abklärung erforderlich', 'review'],
    ['Nicht geeignet', 'excluded'],
    ['Nicht bewertet', 'unrated'],
    ['Bewertung veraltet', 'stale'],
    ['Bewertung fehlgeschlagen', 'failed'],
  ];
  const activeForSelection =
    assessment.active && assessment.job_id === jobId && assessment.profile_id === profileId;
  const assessmentResult =
    assessment.job_id === jobId && assessment.profile_id === profileId ? assessment.result : null;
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
              <option value="">Verein auswählen</option>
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
        {assessmentPreview && (
          <p>
            {assessmentPreview.to_process} von {assessmentPreview.candidates} Organisationen für diesen Lauf
            ·{' '}
            {assessmentPreview.provider === 'openai'
              ? 'OpenAI · externe Verarbeitung'
              : 'Ollama · lokale Verarbeitung'}{' '}
            · {assessmentPreview.model}
            {assessmentPreview.not_sent
              ? ` · ${assessmentPreview.not_sent} werden in diesem Lauf nicht an OpenAI gesendet`
              : ''}
          </p>
        )}
        <p className={provider === 'openai' ? 'callout warning' : 'callout'}>
          {provider === 'openai'
            ? 'OpenAI erhält beim Start den ausgelesenen PDF-Text sowie Name, Rechtsform, Ort und Zweck der ausgewählten Organisationen. Je nach Einstellungen deines API-Projekts können übermittelte Daten für Modelltraining verwendet werden. Verwende keine PDFs mit sensiblen Daten. Es können API-Kosten entstehen.'
            : 'Ollama verarbeitet die Auswahl lokal.'}
        </p>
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
              `${(assessmentResult.processed || 0) - (assessmentResult.failed || 0)} Bewertungen gespeichert; ${assessmentResult.failed || 0} nicht erfolgreich.`}
          </p>
        )}
        <div className="actions">
          <button
            className="primary"
            disabled={
              busy ||
              !jobId ||
              !profileId ||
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
        <Card title="Bewertungsübersicht">
          <div className="summary-grid">
            {countLabels.map(([label, key]) => (
              <div key={key} data-result={key}>
                <strong>{assessmentSummary.counts[key] || 0}</strong>
                <span>{label}</span>
              </div>
            ))}
          </div>
          <p>{assessmentSummary.total} Organisationen in dieser Recherche.</p>
        </Card>
      )}
      {jobId && profileId && (
        <Card icon="list" title="Ergebnisse">
          {!rows.length ? (
            <p>Für diese Auswahl sind keine Organisationen gespeichert.</p>
          ) : (
            <Grid rows={rows} />
          )}
          <PageControls page={resultPage} total={resultMeta.visible} onChange={setResultPage} />
          <div className="actions">
            <button
              className="primary"
              disabled={busy}
              onClick={() =>
                void perform('Bewertete Excel heruntergeladen', () =>
                  request('/researches/' + jobId + '/export?profile_id=' + profileId),
                )
              }
            >
              <Icon name="download" /> Bewertete Excel herunterladen
            </button>
          </div>
        </Card>
      )}
    </>
  );
}
