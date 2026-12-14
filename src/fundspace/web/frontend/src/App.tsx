import { useLayoutEffect } from 'react';
import { useAppState, type AppState } from './useAppState';
import { Icon } from './Icon';
import { ResearchMark } from './ResearchMark';
import { renderResearchWizard } from './researchWizard';
import { renderResearchOverview } from './researchOverview';
import { renderResearchDetail } from './researchDetail';
import { renderAssessmentPage } from './assessmentPage';
import { renderProfilesPage } from './profilesPage';
import { renderSettingsPage } from './settingsPage';

const sections = [
  ['Recherche', 'collection'],
  ['KI-Bewertungen', 'spark'],
  ['Vereinsprofile', 'people'],
  ['Einstellungen', 'settings'],
] as const;

function Navigation({ page, navigate }: Pick<AppState, 'page' | 'navigate'>) {
  const section = page === 'Meine Recherchen' || page === 'Neue Recherche' ? 'Recherche' : page;
  return (
    <header className="sidebar">
      <div className="brand">
        <span className="symbol" aria-hidden="true" />
        fundspace<span>.</span>
      </div>
      <nav aria-label="Hauptnavigation">
        {sections.map(([title, icon]) => (
          <button
            key={title}
            aria-current={section === title ? 'page' : undefined}
            onClick={() => navigate(title === 'Recherche' && section === title ? 'Meine Recherchen' : title)}
          >
            <Icon name={icon} />
            {title}
          </button>
        ))}
      </nav>
    </header>
  );
}

function SystemStatus({ settings, provider }: Pick<AppState, 'settings' | 'provider'>) {
  const credentials = settings?.zefix_user_saved ? 'hinterlegt' : 'nicht eingerichtet';
  const model = provider === 'openai' ? 'OpenAI extern' : 'Ollama lokal';
  return (
    <footer>
      <span><Icon name="database" /> Lokale Daten</span>
      <span><Icon name="key" /> Zefix-Zugang {settings ? credentials : 'unbekannt'}</span>
      <span><Icon name="chip" /> {settings ? model : 'KI-Status unbekannt'}</span>
      <small>Version 0.9.22-rc.2</small>
    </footer>
  );
}

function PageBody({ state }: { state: AppState }) {
  switch (state.page) {
    case 'Neue Recherche':
      return renderResearchWizard(state);
    case 'Recherche':
      return renderResearchDetail(state);
    case 'KI-Bewertungen':
      return renderAssessmentPage(state);
    case 'Vereinsprofile':
      return renderProfilesPage(state);
    case 'Einstellungen':
      return renderSettingsPage(state);
    default:
      return renderResearchOverview(state);
  }
}

export function App() {
  const state = useAppState();
  const { navigate, notice, page, provider, settings, chosenJob, step } = state;
  const wizard = page === 'Neue Recherche';
  const detail = page === 'Recherche';

  useLayoutEffect(() => {
    window.scrollTo(0, 0);
    if (wizard) {
      document.querySelector<HTMLButtonElement>('.steps [aria-current="step"]')?.focus();
    }
  }, [page, step, wizard]);

  return (
    <>
      <div className="rail">
        <Navigation page={page} navigate={navigate} />
        <SystemStatus settings={settings} provider={provider} />
      </div>
      <main>
        <div className="notice" role="status">{notice}</div>
        {(wizard || detail) && (
          <button className="link back" onClick={() => navigate('Meine Recherchen')}>
            <Icon name="back" size={17} /> Meine Recherchen
          </button>
        )}
        {page !== 'Meine Recherchen' && (
          <h1>
            {detail && chosenJob ? (
              <>
                <ResearchMark id={chosenJob.id} />
                {chosenJob.title}
              </>
            ) : page}
          </h1>
        )}
        <PageBody state={state} />
      </main>
    </>
  );
}
