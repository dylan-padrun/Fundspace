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
      <Card title="Bewertung vorbereiten">
        <label>
          Recherche
          <select
            value={jobId}
            onChange={(e) => {
              setJobId(e.target.value);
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
        <p>
          {provider === 'openai'
            ? 'OpenAI erhält beim Start den ausgelesenen PDF-Text und Angaben zu den ausgewählten Organisationen. Je nach Einstellungen deines API-Projekts können übermittelte Daten für Modelltraining verwendet werden. Verwende keine PDFs mit sensiblen Daten. Es können API-Kosten entstehen.'
            : 'Ollama verarbeitet die Auswahl lokal.'}
        </p>
        {activeForSelection && (
          <p role="status">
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
      </Card>
      {jobId && profileId && assessmentSummary && (
        <Card title="Bewertungsübersicht">
          <div
            style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(150px,1fr))', gap: 16 }}
          >
            {countLabels.map(([label, key]) => (
              <div
                key={key}
                style={{
                  border: '1px solid #d6deea',
                  borderRadius: 8,
                  padding: 16,
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 8,
                }}
              >
                <span>{label}</span>
                <strong style={{ fontSize: 24 }}>{assessmentSummary.counts[key] || 0}</strong>
              </div>
            ))}
          </div>
          <p>{assessmentSummary.total} Organisationen in dieser Recherche.</p>
        </Card>
      )}
      {jobId && profileId && (
        <Card title="Ergebnisse">
          {!rows.length ? (
            <p>Für diese Auswahl sind keine Organisationen gespeichert.</p>
          ) : (
            <Grid rows={rows} />
          )}
          <PageControls page={resultPage} total={resultMeta.visible} onChange={setResultPage} />
          <button
            className="primary"
            disabled={busy}
            onClick={() =>
              void perform('Bewertete Excel heruntergeladen', () =>
                request('/researches/' + jobId + '/export?profile_id=' + profileId),
              )
            }
          >
            Bewertete Excel herunterladen
          </button>
        </Card>
      )}
    </>
  );
}
