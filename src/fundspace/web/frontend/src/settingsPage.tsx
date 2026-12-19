import { request } from './api';
import { Card, Field, dateLabel } from './components';
import type { AppState } from './useAppState';

type Props = Pick<
  AppState,
  | 'busy'
  | 'catalogs'
  | 'editZefix'
  | 'model'
  | 'models'
  | 'openAICheck'
  | 'perform'
  | 'provider'
  | 'resetSearchSelection'
  | 'setEditZefix'
  | 'setModel'
  | 'setModels'
  | 'setOpenAICheck'
  | 'settings'
>;

export function renderSettingsPage(state: Props) {
  const {
    busy,
    catalogs,
    editZefix,
    model,
    models,
    openAICheck,
    perform,
    provider,
    resetSearchSelection,
    setEditZefix,
    setModel,
    setModels,
    setOpenAICheck,
    settings,
  } = state;
  return (
    <div className="settings">
      <Card icon="key" title="Zefix-Zugang">
        <p>
          {settings?.zefix_user_saved ? 'Zugang hinterlegt' : 'Noch nicht eingerichtet'} ·{' '}
          {settings?.connection?.date
            ? `Letzte Prüfung ${settings.connection.ok ? 'erfolgreich' : 'fehlgeschlagen'} · ${dateLabel(settings.connection.date)}`
            : 'Verbindung noch nicht geprüft'}
        </p>
        {catalogs?.catalogs?.date && (
          <p>Amtliche Auswahllisten geladen · {dateLabel(catalogs.catalogs.date)}</p>
        )}
        <p>Fundspace prüft den Zugang bei Zefix. Das Laden der amtlichen Gemeinden und Rechtsformen setzt deine Auswahl im Rechercheentwurf zurück.</p>
        {editZefix || !settings?.zefix_user_saved ? (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const f = new FormData(e.currentTarget);
              void perform('Zugang geprüft und Auswahllisten geladen', () =>
                request('/zefix/setup', {
                  method: 'POST',
                  body: JSON.stringify({ user: f.get('user'), password: f.get('password') }),
                }),
              ).then((result) => {
                if (result) {
                  setEditZefix(false);
                  resetSearchSelection();
                }
              });
            }}
          >
            <Field label="Zefix-Benutzername" name="user" required />
            <Field label="Zefix-Passwort" name="password" type="password" required />
            <div className="actions">
              {editZefix && <button type="button" onClick={() => setEditZefix(false)}>Abbrechen</button>}
              <button className="primary" disabled={busy}>Verbinden und Auswahllisten laden</button>
            </div>
          </form>
        ) : (
          <div className="toolbar">
            <button
              onClick={() =>
                void perform('Verbindung geprüft', () => request('/zefix/check', { method: 'POST' }))
              }
            >
              Verbindung prüfen
            </button>
            <button
              onClick={() =>
                void perform('Auswahllisten aktualisiert', () =>
                  request('/zefix/refresh', { method: 'POST' }),
                ).then((result) => {
                  if (result) resetSearchSelection();
                })
              }
            >
              Amtliche Auswahllisten aktualisieren
            </button>
            <button onClick={() => setEditZefix(true)}>Zugang ändern</button>
          </div>
        )}
      </Card>
      <Card icon="spark" title="KI-Anbieter">
        <label>
          Anbieter
          <select
            value={provider}
            onChange={(e) => {
              setOpenAICheck('');
              setModels([]);
              setModel('');
              void perform('Anbieter gespeichert', () =>
                request('/settings/provider', {
                  method: 'POST',
                  body: JSON.stringify({ provider: e.target.value }),
                }),
              );
            }}
          >
            <option value="ollama">Ollama · lokal</option>
            <option value="openai">OpenAI · extern</option>
          </select>
        </label>
        {provider === 'ollama' ? (
          <>
            <button
              onClick={() =>
                void perform('Modellliste geladen', async () => {
                  const x = await request<any>('/models');
                  setModels(x.models);
                  setModel(
                    x.models.some((m: { name: string }) => m.name === x.selected.name)
                      ? x.selected.name
                      : x.models[0]?.name || '',
                  );
                  return x;
                })
              }
            >
              Installierte Modelle laden
            </button>
            <label>
              Modell
              <select disabled={!models.length} value={model} onChange={(e) => setModel(e.target.value)}>
                {!models.length && <option value={model}>{model || 'Zuerst Modelle laden'}</option>}
                {models.map((m) => (
                  <option key={m.name}>{m.name}</option>
                ))}
              </select>
            </label>
            <button className="primary"
              disabled={busy || !models.some((m) => m.name === model)}
              onClick={() =>
                void perform('Modell gespeichert', () =>
                  request('/settings/model', { method: 'POST', body: JSON.stringify({ name: model }) }),
                )
              }
            >
              Modell speichern
            </button>
          </>
        ) : (
          <>
            <p>
              {settings?.credential_error
                ? 'Der OpenAI-Schlüsselstatus kann im System-Schlüsselbund gerade nicht geprüft werden.'
                : settings?.openai_key_saved
                  ? 'API-Schlüssel im System-Schlüsselbund gespeichert.'
                  : 'Kein API-Schlüssel gespeichert.'}{' '}
              Der Schlüssel wird nicht in Fundspace-Dateien abgelegt.
            </p>
            <p>Modell: GPT-5.4 mini. Die Zugriffsprüfung sendet keine Bewertungsdaten.</p>
            <button
              disabled={!settings?.openai_key_saved || busy}
              onClick={() =>
                void perform('OpenAI-Modellzugriff geprüft', async () => {
                  const result = await request<any>('/settings/openai-check', { method: 'POST' });
                  setOpenAICheck('Das API-Projekt hat Zugriff auf das Modell.');
                  return result;
                })
              }
            >
              Modellzugriff prüfen
            </button>
            {openAICheck && <p role="status">{openAICheck}</p>}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const key = new FormData(e.currentTarget).get('key');
                void perform('API-Schlüssel im System-Schlüsselbund gespeichert', () =>
                  request('/settings/openai-key', { method: 'POST', body: JSON.stringify({ key }) }),
                );
              }}
            >
              <Field label="OpenAI-API-Schlüssel" name="key" type="password" required />
              <button className="primary">Schlüssel sicher speichern</button>
            </form>
            {settings?.openai_key_saved && (
              <button
                onClick={() =>
                  void perform('API-Schlüssel entfernt', () =>
                    request('/settings/openai-key', { method: 'DELETE' }),
                  )
                }
              >
                Schlüssel entfernen
              </button>
            )}
          </>
        )}
      </Card>
      <Card icon="database" title="Lokale Daten">
        <p>Fundspace speichert Arbeitsstände und Profile lokal auf diesem Gerät.</p>
        <code className="path">{settings?.data_folder}</code>
        <p>Passwörter bleiben im System-Schlüsselbund.</p>
      </Card>
    </div>
  );
}
