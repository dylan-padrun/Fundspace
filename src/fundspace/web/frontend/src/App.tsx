import { useLayoutEffect } from 'react';
import { useAppState, type AppState } from './useAppState';
import { Icon } from './Icon';
import { renderResearchWizard } from './researchWizard';
import { ResearchOverview } from './researchOverview';
import { ResearchDetail } from './researchDetail';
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
      <button type="button" className="brand" aria-label="Fundspace – zur Startseite" onClick={state.goHome}>
        <svg aria-hidden="true" viewBox="0 0 92 100" width="52" height="56">
          {['#3061c6', '#5499ff', '#a2d6ff'].map((color, index) => (
            <g key={color} transform={`translate(0 ${index * 21 - 7})`}>
              <path fill={color} stroke="var(--canvas)" strokeWidth="5"
                d="M8 33L41 17Q46 14 51 17L84 33Q89 36 84 39L51 55Q46 58 41 55L8 39Q3 36 8 33Z" />
            </g>
          ))}
        </svg>
        <span className="brand-wordmark">fundspace<span>.</span></span>
      </button>
      <nav aria-label="Hauptnavigation">
        {sections.map(([title, icon]) => (
          <button
            key={title === 'Recherche' ? 'Meine Recherchen' : title}
            aria-current={section === title ? 'page' : undefined}
            onClick={() => navigate(title === 'Recherche' ? 'Meine Recherchen' : title)}
          >
            <Icon name={icon} />
            {title === 'Recherche' ? 'Meine Recherchen' : title}
          </button>
        ))}
      </nav>
      <div className="history" role="group" aria-label="Seitenverlauf">
        <button disabled={!state.canBack} onClick={state.goBack} aria-label="Seite zurück" title="Seite zurück">
          <Icon name="back" /> <span>Zurück</span>
        </button>
        <button disabled={!state.canForward} onClick={state.goForward} aria-label="Seite vor" title="Seite vor">
          <span>Vor</span> <Icon name="arrow" />
        </button>
      </div>
    </header>
  );
}

function SystemStatus({ settings, provider }: Pick<AppState, 'settings' | 'provider'>) {
  const credentials = settings?.zefix_user_saved ? 'gespeichert' : 'nicht eingerichtet';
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
      return <ResearchDetail key={state.jobId} {...state} />;
    case 'KI-Bewertungen':
      return renderAssessmentPage(state);
    case 'Vereinsprofile':
      return renderProfilesPage(state);
    case 'Einstellungen':
      return renderSettingsPage(state);
    default:
      return <ResearchOverview {...state} />;
  }
}

export function App() {
  const state = useAppState();
  const { notice, page, provider, settings, step } = state;
  const wizard = page === 'Neue Recherche';
  const detail = page === 'Recherche';

  useLayoutEffect(() => {
    window.scrollTo(0, 0);
    if (wizard) {
      document.querySelector<HTMLButtonElement>('.steps [aria-current="step"]')?.focus();
    }
  }, [page, step, wizard]);

  useLayoutEffect(() => {
    if (detail) document.querySelector<HTMLElement>('.research-heading h1')?.focus({ preventScroll: true });
  }, [detail, state.chosenJob?.id]);

  return (
    <>
      <Navigation state={state} />
      <main className={wizard ? 'wizard' : undefined}>
        <div className="notice" role="status">{notice}</div>
        {(detail || wizard) && (
          <button className="link overview-link" onClick={() => state.navigate('Meine Recherchen')}>
            <Icon name="back" size={18} /> {state.archiveOpen ? 'Archiv' : 'Meine Recherchen'}
          </button>
        )}
        {page !== 'Meine Recherchen' && !detail && (!wizard || !state.catalogs?.ready) && (
          <h1>{page}</h1>
        )}
        <PageBody state={state} />
      </main>
      <SystemStatus settings={settings} provider={provider} />
    </>
  );
}
