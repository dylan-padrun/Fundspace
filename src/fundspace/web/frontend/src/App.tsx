import { useAppState } from './useAppState';
import { renderResearchWizard } from './researchWizard';
import { renderResearchOverview } from './researchOverview';
import { renderResearchDetail } from './researchDetail';
import { renderAssessmentPage } from './assessmentPage';
import { renderProfilesPage } from './profilesPage';
import { renderSettingsPage } from './settingsPage';

export function App() {
  const state = useAppState();
  const { navigate, notice, page, provider, settings } = state;
  const pageBody =
    page === 'Neue Recherche'
      ? renderResearchWizard(state)
      : page === 'Recherche'
        ? renderResearchDetail(state)
        : page === 'KI-Bewertungen'
          ? renderAssessmentPage(state)
          : page === 'Vereinsprofile'
            ? renderProfilesPage(state)
            : page === 'Einstellungen'
              ? renderSettingsPage(state)
              : renderResearchOverview(state);
  return (
    <>
      <header>
        <div className="bar">
          <b className="brand">
            fundspace<span>.</span>
          </b>
          <nav className="main-nav" aria-label="Hauptnavigation">
            <button
              aria-current={
                ['Meine Recherchen', 'Neue Recherche', 'Recherche'].includes(page) ? 'page' : undefined
              }
              onClick={() => navigate('Recherche')}
            >
              Recherche
            </button>
            <button
              aria-current={page === 'KI-Bewertungen' ? 'page' : undefined}
              onClick={() => navigate('KI-Bewertungen')}
            >
              KI-Bewertungen
            </button>
          </nav>
          <nav className="utility-nav" aria-label="Verwaltung">
            <button
              aria-current={page === 'Vereinsprofile' ? 'page' : undefined}
              onClick={() => navigate('Vereinsprofile')}
            >
              Vereinsprofile
            </button>
            <button
              aria-current={page === 'Einstellungen' ? 'page' : undefined}
              onClick={() => navigate('Einstellungen')}
            >
              Einstellungen
            </button>
          </nav>
        </div>
      </header>
      {['Meine Recherchen', 'Neue Recherche', 'Recherche'].includes(page) && (
        <div className="subnav">
          <nav aria-label="Rechercheansichten">
            {['Meine Recherchen', 'Neue Recherche'].map((x) => (
              <button
                key={x}
                aria-current={
                  page === x || (page === 'Recherche' && x === 'Meine Recherchen') ? 'page' : undefined
                }
                onClick={() => navigate(x)}
              >
                {x}
              </button>
            ))}
          </nav>
        </div>
      )}
      <main>
        <div role="status" className="notice">
          {notice}
        </div>
        <h1>{page}</h1>
        {pageBody}
      </main>
      <footer>
        Lokale Daten · Zefix-Zugang {settings?.zefix_user_saved ? 'hinterlegt' : 'nicht eingerichtet'} · KI{' '}
        {provider === 'openai' ? 'OpenAI extern' : 'Ollama lokal'} · Version 0.9.22-rc.2
      </footer>
    </>
  );
}
