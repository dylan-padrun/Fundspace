import { Icon } from './Icon';
import { request } from './api';
import { Card } from './components';
import type { AppState } from './useAppState';

type Props = Pick<AppState, 'editingProfile' | 'perform' | 'profiles' | 'setEditingProfile'>;

export function renderProfilesPage(state: Props) {
  const { editingProfile, perform, profiles, setEditingProfile } = state;
  return (
    <div className="profiles">
      <Card icon="people" title="Vereinsprofil anlegen">
        <p>
          Lade eine kurze PDF-Zusammenfassung mit auswählbarem Text hoch. Beschreibe, was dein Verein macht,
          wen er erreicht, wo er tätig ist und wofür er Unterstützung sucht. Lass sensible Daten weg. Wenn du im PDF
          Text markieren und kopieren kannst, ist es in der Regel geeignet.
        </p>
        <form onSubmit={(event) => {
          event.preventDefault();
          const form = event.currentTarget;
          void perform('Vereinsprofil gespeichert', () => request('/profiles', {
            method: 'POST', body: new FormData(form),
          })).then((result) => { if (result) form.reset(); });
        }}>
          <label>Vereinsname<input type="text" name="name" required /></label>
          <label>
            Bewertungs-PDF
            <input type="file" name="file" accept="application/pdf" required />
          </label>
          <button className="primary">Vereinsprofil speichern</button>
        </form>
      </Card>
      {profiles.map((profile) => (
        <Card key={profile.id} title={profile.name}>
          {profile.documents.length === 1 && <p>Aktuelles Bewertungs-PDF <strong>{profile.documents[0].name}</strong></p>}
          {profile.assessment_problem && <p role="status">{profile.assessment_problem}</p>}
          {profile.documents.length > 1 && (
            <form key={profile.version + '-selection'} onSubmit={(event) => {
              event.preventDefault();
              const documentId = new FormData(event.currentTarget).get('document');
              void perform('Bewertungs-PDF ausgewählt', () => request(`/profiles/${profile.id}/assessment-pdf`, {
                method: 'POST',
                body: JSON.stringify({ document_id: documentId, expected_version: profile.version }),
              }));
            }}>
              <p>Die bisherigen Dateien bleiben gespeichert.</p>
              <label>
                Vorhandenes PDF auswählen
                <select name="document" defaultValue="" required>
                  <option value="">PDF auswählen</option>
                  {profile.documents.map((document) => (
                    <option key={document.id} value={document.id}>{document.name}</option>
                  ))}
                </select>
              </label>
              <button className="primary">Ausgewähltes PDF verwenden</button>
            </form>
          )}
          <form key={profile.version} onSubmit={(event) => {
            event.preventDefault();
            const form = event.currentTarget;
            void perform('Bewertungs-PDF gespeichert', () => request(`/profiles/${profile.id}`, {
              method: 'PUT', body: new FormData(form),
            })).then((result) => { if (result) form.reset(); });
          }}>
            <input type="hidden" name="name" value={profile.name} />
            <input type="hidden" name="expected_version" value={profile.version} />
            <label>
              Neues Bewertungs-PDF
              <input type="file" name="file" accept="application/pdf" required />
            </label>
            <button className="primary">{profile.documents.length ? 'Bewertungs-PDF ersetzen' : 'PDF speichern'}</button>
          </form>
          {editingProfile?.id === profile.id ? (
            <form onSubmit={(event) => {
              event.preventDefault();
              const form = event.currentTarget;
              const name = new FormData(form).get('name');
              void perform('Vereinsname gespeichert', () => request(`/profiles/${profile.id}`, {
                method: 'PATCH', body: JSON.stringify({ name, expected_version: profile.version }),
              })).then((result) => { if (result) setEditingProfile(null); });
            }}>
              <label>Vereinsname<input name="name" defaultValue={profile.name} required /></label>
              <button className="primary">Namen speichern</button>{' '}
              <button type="button" onClick={() => setEditingProfile(null)}>Abbrechen</button>
            </form>
          ) : (
            <button type="button" onClick={() => setEditingProfile(profile)}>
              <Icon name="edit" size={16} /> Namen bearbeiten
            </button>
          )}
          <p>Wenn du ein anderes Bewertungs-PDF verwendest, können frühere Bewertungen als veraltet angezeigt werden. Sie bleiben gespeichert.</p>
        </Card>
      ))}
    </div>
  );
}
