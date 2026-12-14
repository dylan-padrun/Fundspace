import { useLayoutEffect } from 'react';
import { useAppState } from './useAppState';
import { Icon } from './Icon';
import { renderResearchWizard } from './researchWizard';
import { renderResearchOverview } from './researchOverview';
import { renderResearchDetail } from './researchDetail';
import { renderAssessmentPage } from './assessmentPage';
import { renderProfilesPage } from './profilesPage';
import { renderSettingsPage } from './settingsPage';

const sections = [
  ['Recherche', 'research'],
  ['KI-Bewertungen', 'spark'],
  ['Vereinsprofile', 'people'],
  ['Einstellungen', 'settings'],
] as const;

function Brand() {
  return (
    <div className="brand">
      <svg width="40" height="36" viewBox="0 0 40 36" aria-hidden="true">
        <path fill="#1259df" d="M0 31 15 5l5 9.2L10.4 31Z" />
        <path fill="#389af5" d="M13.2 31 27 7l13 24H29.7l-3.1-6.5-3.8 6.5Z" />
        <path fill="#113cb5" d="M13.2 31 27 7l5 9.2L22.8 31Z" />
      </svg>
      fundspace<span>.</span>
    </div>
  );
}

export function App() {
  const state = useAppState();
  const { navigate, notice, page, provider, settings, chosenJob, step } = state;
  const overview = page === 'Meine Recherchen';
  const wizard = page === 'Neue Recherche';
  const detail = page === 'Recherche';
  const section = overview || wizard ? 'Recherche' : page;

  useLayoutEffect(() => {
    window.scrollTo(0, 0);
    if (wizard) {
      document.querySelector<HTMLButtonElement>('.steps [aria-current="step"]')?.focus();
    }
  }, [page, step, wizard]);

  const pageBody =
    wizard ? renderResearchWizard(state)
    : detail ? renderResearchDetail(state)
    : page === 'KI-Bewertungen' ? renderAssessmentPage(state)
    : page === 'Vereinsprofile' ? renderProfilesPage(state)
    : page === 'Einstellungen' ? renderSettingsPage(state)
    : renderResearchOverview(state);

  return (
    <>
      <header className="topbar">
        <div className="wrap bar">
          <Brand />
          <nav aria-label="Hauptnavigation">
            {sections.map(([title, icon]) => (
              <button
                key={title}
                aria-current={section === title ? 'page' : undefined}
                onClick={() => navigate(title === 'Recherche' && section === title ? 'Meine Recherchen' : title)}
              >
                <Icon name={icon} />{title}
              </button>
            ))}
          </nav>
        </div>
      </header>
      <main className="wrap">
        <div role="status" className="notice">{notice}</div>
        {(wizard || detail) && (
          <button className="link back" onClick={() => navigate('Meine Recherchen')}>
            <Icon name="back" size={17} /> Meine Recherchen
          </button>
        )}
        {!overview && <h1>{detail && chosenJob ? chosenJob.title : page}</h1>}
        {pageBody}
      </main>
      <footer className="wrap">
        <span><Icon name="database" /> Lokale Daten</span>
        <span><Icon name="key" /> Zefix-Zugang {settings ? (settings.zefix_user_saved ? 'hinterlegt' : 'nicht eingerichtet') : 'unbekannt'}</span>
        <span><Icon name="spark" /> {settings ? (provider === 'openai' ? 'OpenAI extern' : 'Ollama lokal') : 'KI-Status unbekannt'}</span>
        <span className="version">Version 0.9.22-rc.2</span>
      </footer>
    </>
  );
}
