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
  | 'perform'
  | 'provider'
  | 'resetSearchSelection'
  | 'setEditZefix'
  | 'setModel'
  | 'setModels'
  | 'settings'
>;

export function renderSettingsPage(state: Props) {
  const {
    busy,
    catalogs,
    editZefix,
    model,
    models,
    perform,
    provider,
    resetSearchSelection,
    setEditZefix,
    setModel,
    setModels,
    settings,
  } = state;
  return (
    <div className="settings">
      <Card icon="key" title="Zefix-Zugang">
        <p>
          {settings?.zefix_user_saved ? 'Zefix-Zugang gespeichert' : 'Noch nicht eingerichtet'} ·{' '}
          {settings?.connection?.date
            ? `Zuletzt geprüft am ${dateLabel(settings.connection.date)} · ${settings.connection.ok ? 'Verbindung erfolgreich' : 'Verbindung fehlgeschlagen'}`
            : 'Verbindung noch nicht geprüft'}
        </p>
        {catalogs?.catalogs?.date && (
          <p>Gemeinden und Rechtsformen geladen · {dateLabel(catalogs.catalogs.date)}</p>
        )}
        <p>Beim Laden von Gemeinden und Rechtsformen wird deine Auswahl in einem offenen Rechercheentwurf zurückgesetzt.</p>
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
              Gemeinden und Rechtsformen aktualisieren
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
            <option value="ollama">Ollama · auf diesem Gerät</option>
            <option value="openai">OpenAI · über die API</option>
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
                  if (!x.models.length) {
                    throw new Error('Keine geeigneten lokalen Modelle gefunden. Prüfe, ob Ollama läuft und ein Textmodell installiert ist.');
                  }
                  return x;
                })
              }
            >
              Lokal installierte Modelle anzeigen
            </button>
            <label>
              Modell
              <select disabled={!models.length} value={model} onChange={(e) => setModel(e.target.value)}>
                {!models.length && <option value={model}>{model || 'Zuerst lokale Modelle anzeigen'}</option>}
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
                void perform('Dein OpenAI-Projekt kann das ausgewählte Modell verwenden.', async () => {
                  const result = await request<any>('/settings/openai-check', { method: 'POST' });
                  return result;
                })
              }
            >
              Modellzugriff prüfen
            </button>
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
        <p>Datenordner</p>
        <code className="path">{settings?.data_folder}</code>
        <p>Zefix-Passwort und OpenAI-Schlüssel werden in der Windows-Anmeldeinformationsverwaltung gespeichert.</p>
      </Card>
    </div>
  );
}
