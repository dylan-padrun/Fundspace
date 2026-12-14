import { Icon } from './Icon';
import { request } from './api';
import { Card, Field } from './components';
import type { AppState } from './useAppState';

type Props = Pick<
  AppState,
  | 'busy'
  | 'catalogs'
  | 'confirmation'
  | 'count'
  | 'customSeconds'
  | 'formIds'
  | 'formQuery'
  | 'limit'
  | 'openResearch'
  | 'perform'
  | 'resetSearchSelection'
  | 'setConfirmation'
  | 'setCount'
  | 'setCustomSeconds'
  | 'setFormIds'
  | 'setFormQuery'
  | 'setLimit'
  | 'setSelected'
  | 'setSpeed'
  | 'setStep'
  | 'setTownIds'
  | 'setTownQuery'
  | 'speed'
  | 'step'
  | 'townIds'
  | 'townQuery'
>;

function SkipSelection() {
  return (
    <button className="skip" onClick={() => document.getElementById('wizard-actions')?.focus()}>
      Zum Listenende
    </button>
  );
}

export function renderResearchWizard(state: Props) {
  const {
    busy,
    catalogs,
    confirmation,
    count,
    customSeconds,
    formIds,
    formQuery,
    limit,
    openResearch,
    perform,
    resetSearchSelection,
    setConfirmation,
    setCount,
    setCustomSeconds,
    setFormIds,
    setFormQuery,
    setLimit,
    setSelected,
    setSpeed,
    setStep,
    setTownIds,
    setTownQuery,
    speed,
    step,
    townIds,
    townQuery,
  } = state;
  const seconds = Number(customSeconds);
  const validSpeed = speed !== 'custom' || (Number.isInteger(seconds) && seconds >= 5 && seconds <= 120);
  const cfg = {
    mode: speed === '5' ? 'normal' : speed === '10' ? 'gentle' : speed === '30' ? 'slow' : 'custom',
    custom_seconds: speed === 'custom' ? seconds : 15,
  };

  const towns = catalogs?.catalogs.towns || [],
    forms = catalogs?.catalogs.forms || [];
  const shownTowns = towns.filter((t) =>
    `${t.name} ${t.canton}`.toLocaleLowerCase().includes(townQuery.trim().toLocaleLowerCase()),
  );
  const shownForms = forms.filter((f) =>
    (f.name.de || Object.values(f.name)[0] || '')
      .toLocaleLowerCase()
      .includes(formQuery.trim().toLocaleLowerCase()),
  );
  if (!catalogs?.ready)
    return (
      <Card title="Amtliche Auswahllisten laden">
        <p>Fundspace verwendet deinen Zefix-Zugang, um amtliche Gemeinden und Rechtsformen zu laden.</p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const f = new FormData(e.currentTarget);
            void perform('Auswahllisten geladen', () =>
              request('/zefix/setup', {
                method: 'POST',
                body: JSON.stringify({ user: f.get('user'), password: f.get('password') }),
              }),
            );
          }}
        >
          <Field label="Zefix-Benutzername" name="user" />
          <Field label="Zefix-Passwort" name="password" type="password" />
          <button className="primary">Verbinden und Auswahllisten laden</button>
        </form>
      </Card>
    );
  const titles = ['Gemeinden', 'Rechtsformen', 'Trefferzahl', 'Umfang', 'Bestätigung'];
  const canNext = [
    townIds.length > 0,
    formIds.length > 0,
    count !== null && count > 0,
    Number.isInteger(Number(limit)) && Number(limit) >= 1 && Number(limit) <= Number(count),
    true,
  ][step];
  return (
    <div className="layout">
      <nav className="steps" aria-label="Schritte der Recherche">
        {titles.map((x, i) => (
          <button
            key={x}
            aria-label={`Schritt ${i + 1} · ${x}`}
            disabled={i > step || busy}
            aria-current={step === i ? 'step' : undefined}
            onClick={() => setStep(i)}
          >
            <span>{i < step ? <Icon name="check" size={18} /> : i + 1}</span>
            <b className="step-label">{x}</b>
          </button>
        ))}
      </nav>
      <Card title={'Schritt ' + (step + 1) + ' · ' + titles[step]}>
        {step === 0 && (
          <>
            <p>Wähle eine oder mehrere Gemeinden aus dem amtlichen Katalog.</p>
            <label>
              Gemeinden suchen
              <input
                type="search"
                value={townQuery}
                onChange={(e) => setTownQuery(e.target.value)}
                placeholder="Gemeinde oder Kanton"
              />
            </label>
            <p>
              {townIds.length} ausgewählt · {shownTowns.length} von {towns.length} angezeigt
            </p>
            {!shownTowns.length && <p>Keine Gemeinde gefunden. Ändere den Suchbegriff.</p>}
            <SkipSelection />
            <div className="selection">
              {shownTowns.map((t) => (
                <label className="pick" key={t.bfsId}>
                  <input
                    type="checkbox"
                    checked={townIds.includes(t.bfsId)}
                    onChange={(e) => {
                      setTownIds(setSelected(townIds, t.bfsId, e.target.checked));
                      setCount(null);
                      setConfirmation('');
                    }}
                  />
                  {t.name} ({t.canton})
                </label>
              ))}
            </div>
          </>
        )}
        {step === 1 && (
          <>
            <p>Wähle mindestens eine offizielle Rechtsform. Zu Beginn ist keine ausgewählt.</p>
            <div className="toolbar">
              <button
                type="button"
                onClick={() => {
                  setFormIds(forms.map((f) => f.uid));
                  setCount(null);
                  setConfirmation('');
                }}
              >
                Alle auswählen
              </button>
              <button
                type="button"
                onClick={() => {
                  setFormIds([]);
                  setCount(null);
                  setConfirmation('');
                }}
              >
                Auswahl aufheben
              </button>
            </div>
            <label>
              Rechtsformen suchen
              <input
                type="search"
                value={formQuery}
                onChange={(e) => setFormQuery(e.target.value)}
                placeholder="Name der Rechtsform"
              />
            </label>
            <p>
              {formIds.length} ausgewählt · {shownForms.length} von {forms.length} angezeigt
            </p>
            {!shownForms.length && <p>Keine Rechtsform gefunden. Ändere den Suchbegriff.</p>}
            <SkipSelection />
            <div className="selection">
              {shownForms.map((f) => (
                <label className="pick" key={f.uid}>
                  <input
                    type="checkbox"
                    checked={formIds.includes(f.uid)}
                    onChange={(e) => {
                      setFormIds(setSelected(formIds, f.uid, e.target.checked));
                      setCount(null);
                      setConfirmation('');
                    }}
                  />
                  {f.name.de || Object.values(f.name)[0]}
                </label>
              ))}
            </div>
          </>
        )}
        {step === 2 && (
          <>
            <p>
              Die manuelle Zählung fragt LINDAS nach passenden aktiven Registereinträgen. Eine Trefferzahl
              beschreibt die Registerquelle und bestätigt keine vollständige Abdeckung.
            </p>
            <div className="field">
              <label htmlFor="speed">Abrufabstand</label>
              <select
                id="speed"
                disabled={busy}
                value={speed}
                onChange={(e) => {
                  setSpeed(e.target.value);
                  setCount(null);
                  setConfirmation('');
                }}
              >
                <option value="5">Standard · 5 Sekunden</option>
                <option value="10">Schonend · 10 Sekunden</option>
                <option value="30">Besonders schonend · 30 Sekunden</option>
                <option value="custom">Benutzerdefiniert</option>
              </select>
              {speed === 'custom' && (
                <label>
                  Sekunden
                  <input
                    type="number"
                    min="5"
                    max="120"
                    disabled={busy}
                    value={customSeconds}
                    onChange={(e) => {
                      setCustomSeconds(e.target.value);
                      setCount(null);
                      setConfirmation('');
                    }}
                  />
                </label>
              )}
            </div>
            <button
              className="primary"
              disabled={busy || !validSpeed || !townIds.length || !formIds.length}
              onClick={() =>
                void perform('Trefferzahl ermittelt', async () => {
                  setCount(null);
                  setConfirmation('');
                  const townData = towns.filter((t) => townIds.includes(t.bfsId)),
                    formData = forms.filter((f) => formIds.includes(f.uid));
                  const data = await request<any>('/research-count', {
                    method: 'POST',
                    body: JSON.stringify({ towns: townData, forms: formData, request_config: cfg }),
                  });
                  setCount(data.count);
                  setConfirmation(data.confirmation);
                  setLimit(String(Math.min(100, data.count)));
                  return data;
                })
              }
            >
              Trefferzahl ermitteln
            </button>
            {count !== null && <p className="notice">{count} passende Registereinträge</p>}
          </>
        )}
        {step === 3 && (
          <>
            <p>{count} passende Registereinträge</p>
            <label>
              Maximal zu verarbeitende Registereinträge
              <input
                type="number"
                min="1"
                max={count || 1}
                value={limit}
                onChange={(e) => setLimit(e.target.value)}
              />
            </label>
            <p>
              Das Limit gilt für verarbeitete Registereinträge. Die Zahl gespeicherter Organisationen kann
              abweichen.
            </p>
          </>
        )}
        {step === 4 && (
          <>
            <p>
              <b>Gemeinden</b> ·{' '}
              {towns
                .filter((t) => townIds.includes(t.bfsId))
                .map((t) => `${t.name} (${t.canton})`)
                .join(', ')}
            </p>
            <p>
              <b>Rechtsformen</b> ·{' '}
              {forms
                .filter((f) => formIds.includes(f.uid))
                .map((f) => f.name.de || Object.values(f.name)[0])
                .join(', ')}
            </p>
            <p>
              <b>Trefferzahl</b> · {count}
            </p>
            <p>
              <b>Umfang</b> · höchstens {limit} Registereinträge
            </p>
            <p>
              <b>Abrufabstand</b> · {speed === 'custom' ? customSeconds : speed} Sekunden
            </p>
            <p>
              Fundspace fragt die ausgewählten Registereinträge bei LINDAS ab und speichert
              Ergebnisse lokal.
            </p>
          </>
        )}
        <div className="actions" tabIndex={-1} id="wizard-actions">
          <button disabled={step === 0 || busy} onClick={() => setStep(step - 1)}>
            <Icon name="back" size={17} /> Zurück
          </button>
          {step < 4 ? (
            <button className="primary" disabled={!canNext || busy} onClick={() => setStep(step + 1)}>
              Weiter <Icon name="arrow" size={17} />
            </button>
          ) : (
            <button
              className="primary"
              disabled={busy || !canNext || !confirmation}
              onClick={() =>
                void perform('Recherche gestartet', async () => {
                  const result = await request<any>('/researches', {
                    method: 'POST',
                    body: JSON.stringify({
                      towns: towns.filter((t) => townIds.includes(t.bfsId)),
                      forms: forms.filter((f) => formIds.includes(f.uid)),
                      count,
                      limit: Number(limit),
                      confirmation,
                      request_config: cfg,
                    }),
                  });
                  resetSearchSelection();
                  openResearch(result.id);
                  return result;
                })
              }
            >
              Download starten
            </button>
          )}
        </div>
      </Card>
    </div>
  );
}
