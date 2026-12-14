import { Icon } from './Icon';
import { request } from './api';
import { Card } from './components';
import type { AppState } from './useAppState';

type Props = Pick<
  AppState,
  | 'editingProfile'
  | 'perform'
  | 'profiles'
  | 'setEditingProfile'
>;

export function renderProfilesPage(state: Props) {
  const {
    editingProfile,
    perform,
    profiles,
    setEditingProfile,
  } = state;
  return (
    <div className="profiles">
      <Card icon="people" title={editingProfile ? 'Vereinsprofil bearbeiten' : 'Vereinsprofil anlegen'}>
        <p>
          Ein textlesbares PDF ist Voraussetzung für eine Bewertung. Die Recherche funktioniert ohne Profil.
          Bitte keine sensiblen Daten in die PDF aufnehmen.
        </p>
        {editingProfile && (
          <p>
            Ein neues PDF macht frühere Bewertungen für dieses Profil veraltet. Die bisherige
            Bewertungshistorie bleibt erhalten.
          </p>
        )}
        <form
          key={editingProfile?.id || 'new-profile'}
          onSubmit={(e) => {
            e.preventDefault();
            const f = e.currentTarget;
            const data = new FormData(f);
            const path = editingProfile ? '/profiles/' + editingProfile.id : '/profiles';
            void perform('Vereinsprofil gespeichert', () =>
              request(path, { method: editingProfile ? 'PUT' : 'POST', body: data }),
            ).then((result) => {
              if (result) {
                setEditingProfile(null);
                f.reset();
              }
            });
          }}
        >
          <label>
            Vereinsname
            <input
              type="text"
              name="name"
              autoFocus={Boolean(editingProfile)}
              defaultValue={editingProfile?.name || ''}
              required
            />
          </label>
          <label>
            PDF mit auswählbarem Text
            <input type="file" name="file" accept="application/pdf" required />
          </label>
          <div className="actions">
            {editingProfile && (
              <button type="button" onClick={() => setEditingProfile(null)}>Abbrechen</button>
            )}
            <button className="primary">
              {editingProfile ? 'Änderungen speichern' : 'Vereinsprofil speichern'}
            </button>
          </div>
        </form>
      </Card>
      {profiles.map((p) => (
        <Card key={p.id} title={p.name}>
          <p>
            Profilversion {p.version.slice(0, 12)} ·{' '}
            {p.has_text ? 'PDF-Text vorhanden' : 'Kein lesbarer Text'}
          </p>
          <button onClick={() => setEditingProfile(p)}>
            <Icon name="edit" size={16} /> Profil bearbeiten
          </button>
        </Card>
      ))}
    </div>
  );
}
