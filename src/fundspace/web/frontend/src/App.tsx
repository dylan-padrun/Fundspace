import { useLayoutEffect } from 'react';
import { useAppState, type AppState } from './useAppState';
import { Icon } from './Icon';
import { renderResearchWizard } from './researchWizard';
import { renderResearchOverview, StartActions } from './researchOverview';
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

function Navigation({ state }: { state: AppState }) {
  const { page, navigate } = state;
  const section = page === 'Meine Recherchen' || page === 'Neue Recherche' ? 'Recherche' : page;
  return (
    <header className="topbar">
      <div className="brand">
        <svg aria-hidden="true" viewBox="0 0 92 100" width="52" height="56">
          {['#3061c6', '#5499ff', '#a2d6ff'].map((color, index) => (
            <g key={color} transform={`translate(0 ${index * 21 - 7})`}>
              <path fill={color} stroke="var(--canvas)" strokeWidth="5"
                d="M8 33L41 17Q46 14 51 17L84 33Q89 36 84 39L51 55Q46 58 41 55L8 39Q3 36 8 33Z" />
            </g>
          ))}
        </svg>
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
      {page === 'Meine Recherchen' && state.jobs.length > 0 && <StartActions {...state} />}
      {(page === 'Neue Recherche' || page === 'Recherche') && (
        <button className="link" onClick={() => navigate('Meine Recherchen')}>
          <Icon name="back" size={17} /> Meine Recherchen
        </button>
      )}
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
  const { notice, page, provider, settings, chosenJob, step } = state;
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
      <Navigation state={state} />
      <main className={wizard ? 'wizard' : undefined}>
        <div className="notice" role="status">{notice}</div>
        {page !== 'Meine Recherchen' && (!wizard || !state.catalogs?.ready) && (
          <h1>{detail && chosenJob ? chosenJob.title : page}</h1>
        )}
        <PageBody state={state} />
      </main>
      <SystemStatus settings={settings} provider={provider} />
    </>
  );
}
