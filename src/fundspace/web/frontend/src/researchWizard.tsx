import { CatalogPicker } from './CatalogPicker';
import { Icon } from './Icon';
import { request } from './api';
import { Card, Field } from './components';
import type { AppState } from './useAppState';

type Props = Pick<
  AppState,
  | 'busy'
  | 'notice'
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
  | 'allEntries'
  | 'setAllEntries'
  | 'navigate'
  | 'setSpeed'
  | 'setStep'
  | 'reachedStep'
  | 'setReachedStep'
  | 'setTownIds'
  | 'setTownQuery'
  | 'speed'
  | 'step'
  | 'townIds'
  | 'townQuery'
>;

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
    allEntries,
    setAllEntries,
    navigate,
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
  if (!catalogs?.ready)
    return (
      <Card title="Gemeinden und Rechtsformen laden">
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
          <button className="primary">Verbinden und Listen laden</button>
        </form>
      </Card>
    );
  const titles = ['Gemeinden', 'Rechtsformen', 'Trefferzahl', 'Umfang', 'Bestätigung'];
  const questions = [
    'Wo sollen die Organisationen ihren Sitz haben?',
    'Welche Rechtsformen kommen infrage?',
    'Wie viele Registereinträge gibt es für deine Auswahl?',
    'Wie viele Einträge möchtest du verarbeiten?',
    'Stimmen deine Angaben?',
  ];
  const actions = ['Zu den Rechtsformen', 'Zur Trefferzahl', 'Zum Umfang', 'Angaben prüfen'];
  const chosenIds = new Set(townIds);
  const selectedTowns = towns.filter((town) => chosenIds.has(town.bfsId));
  const selectedForms = forms.filter((form) => formIds.includes(form.uid));
  const formName = (form: typeof forms[number]) => form.name.de || Object.values(form.name)[0] || form.uid;
  const townNames = selectedTowns.map((town) => `${town.name} (${town.canton})`).join(', ');
  const formNames = selectedForms.map(formName).join(', ');
  const amount = allEntries ? count : Number(limit);
  const validAmount = count !== null && amount !== null && Number.isInteger(amount) && amount >= 1 && amount <= count;
  const validCount = !!confirmation && count !== null && count > 0 && validSpeed;
  const complete = selectedTowns.length > 0 && selectedForms.length > 0 &&
    selectedTowns.length === townIds.length && selectedForms.length === formIds.length;
  const validSteps = [selectedTowns.length > 0, complete, validCount, validAmount, validAmount && validCount && complete];
  const canNext = validSteps[step];

  function invalidate() {
    state.setReachedStep(step);
    setCount(null);
    setConfirmation('');
  }
  function countEntries() {
    invalidate();
    void perform('Trefferzahl ermittelt', async () => {
      const data = await request<{ count: number; confirmation: string }>('/research-count', {
        method: 'POST',
        body: JSON.stringify({ towns: selectedTowns, forms: selectedForms, request_config: cfg }),
      });
      setCount(data.count);
      setConfirmation(data.count > 0 ? data.confirmation : '');
      setLimit(String(Math.min(100, data.count)));
      setAllEntries(data.count === 1);
      return data;
    });
  }
  return (
    <div className="layout">
      <nav className="steps" aria-label="Schritte der Recherche">
        {titles.map((x, i) => (
          <button
            key={x}
            aria-label={`Schritt ${i + 1} · ${x}`}
            disabled={busy || i > state.reachedStep || (i > step && !validSteps.slice(step, i).every(Boolean))}
            aria-current={step === i ? 'step' : undefined}
            onClick={() => setStep(i)}
          >
            <span>{i < step ? <Icon name="check" size={18} /> : i + 1}</span>
            <b className="step-label">{x}</b>
          </button>
        ))}
      </nav>
      <section className="question">
        <h1>{questions[step]}</h1>
        {step === 0 && (
          <>
            <p>Wähle eine oder mehrere Gemeinden. Der Sitz allein sagt nichts über das Fördergebiet aus.</p>
            <CatalogPicker options={towns.map((town) => ({ ...town, id: town.bfsId }))}
              selected={townIds} query={townQuery} search={setTownQuery}
              change={(ids) => { setTownIds(ids); invalidate(); }} />
          </>
        )}
        {step === 1 && (
          <>
            <p>Wähle mindestens eine Rechtsform, zum Beispiel Stiftung oder Verein.</p>
            <CatalogPicker forms options={forms.map((form) => ({ id: form.uid, name: formName(form) }))}
              selected={formIds} query={formQuery} search={setFormQuery}
              change={(ids) => { setFormIds(ids); invalidate(); }} />
          </>
        )}
        {step === 2 && (
          <>
            <p>Fundspace zählt bei LINDAS, einer Quelle für Schweizer Registerdaten, die aktiven Einträge für deine Gemeinden und Rechtsformen.</p>
            <div className="selection-summary">
              <div><b>Gemeinden</b>{townNames}</div>
              <div><b>Rechtsformen</b>{formNames}</div>
              <button className="link" disabled={busy} onClick={() => setStep(0)}>Auswahl ändern</button>
            </div>
            <div className="field">
              <label htmlFor="speed">Wartezeit zwischen Registeranfragen</label>
              <select
                id="speed"
                disabled={busy}
                value={speed}
                onChange={(e) => {
                  setSpeed(e.target.value);
                  invalidate();
                }}
              >
                <option value="5">Standard · 5 Sekunden</option>
                <option value="10">Schonend · 10 Sekunden</option>
                <option value="30">Besonders schonend · 30 Sekunden</option>
                <option value="custom">Benutzerdefiniert</option>
              </select>
              {speed === 'custom' && (
                <label>
                  Wartezeit in Sekunden
                  <input
                    type="number"
                    min="5"
                    max="120"
                    disabled={busy}
                    value={customSeconds}
                    onChange={(e) => {
                      setCustomSeconds(e.target.value);
                      invalidate();
                    }}
                  />
                </label>
              )}
              {!validSpeed && <p role="alert">Wähle eine ganze Zahl zwischen 5 und 120 Sekunden.</p>}
            </div>
            <div className="count-result" role="status">
              {count === null && !state.notice && (busy ? 'Zählung läuft …' : 'Beim Zählen sendet Fundspace die Gemeinden und Rechtsformen an LINDAS. Der Import beginnt erst nach deiner Bestätigung.')}
              {count === null && state.notice && 'Zählung ausstehend. Prüfe die Meldung oben und versuche es erneut.'}
              {count === 0 && 'Keine Registereinträge für diese Auswahl gefunden. Ändere Gemeinden oder Rechtsformen und zähle erneut.'}
              {count !== null && count > 0 && (
                <>
                  <strong>{count} {count === 1 ? 'Registereintrag gefunden' : 'Registereinträge gefunden'}</strong>
                  <button className="link" disabled={busy} onClick={countEntries}>Neu zählen</button>
                </>
              )}
            </div>
          </>
        )}
        {step === 3 && (
          <>
            <p>{count === 1 ? 'Der einzige passende Registereintrag wird verarbeitet.' :
              `LINDAS hat ${count} {count === 1 ? 'Registereintrag gefunden' : 'Registereinträge gefunden'} gezählt.`}</p>
            {count !== 1 && (
              <>
                <div className="scope">
                  <label><input type="radio" name="scope" checked={!allEntries}
                    onChange={() => setAllEntries(false)} />Nur einen Teil abrufen</label>
                  <label>Maximale Anzahl Einträge
                    <input type="number" min="1" max={count ?? 1} value={limit} disabled={allEntries}
                      onChange={(e) => setLimit(e.target.value)} />
                  </label>
                  {!validAmount && <p role="alert">Wähle eine ganze Zahl zwischen 1 und {count}.</p>}
                </div>
                <label className="scope"><input type="radio" name="scope" checked={allEntries}
                  onChange={() => setAllEntries(true)} />Alle {count} Einträge abrufen</label>
              </>
            )}
            <p>Mehrere Einträge können zur selben Organisation gehören. Deine Liste kann deshalb kürzer sein.</p>
          </>
        )}
        {step === 4 && (
          <>
            <p>Prüfe die Angaben unten. Mit «Recherche starten» ruft Fundspace die Einträge bei LINDAS ab und speichert die Ergebnisse auf diesem Gerät. Du kannst den Abruf pausieren.</p>
            <dl className="confirmation">
              {([
                ['Gemeinden', townNames, 0],
                ['Rechtsformen', formNames, 1],
                ['Registertreffer', count, 2],
                ['Umfang', amount === 1 ? 'Ein Eintrag' : `Höchstens ${amount} Einträge`, 3],
                ['Wartezeit zwischen Anfragen', `${speed === 'custom' ? customSeconds : speed} Sekunden`, 2],
              ] as const).map(([label, value, target]) => (
                <div key={label}>
                  <dt>{label}</dt>
                  <dd>{value}</dd>
                  <dd><button className="link" disabled={busy} aria-label={label + ' ändern'}
                    onClick={() => setStep(target)}>Ändern</button></dd>
                </div>
              ))}
            </dl>
            <p>Die Registerquelle kann Lücken enthalten.</p>
          </>
        )}
        <div className="actions" tabIndex={-1} id="wizard-actions">
          <button className="link" disabled={busy} onClick={() => step ? setStep(step - 1) : navigate('Meine Recherchen')}>
            <Icon name="back" size={17} /> {step ? 'Zurück' : 'Zur Übersicht'}
          </button>
          {step === 2 && !validCount ? (
            <button className="primary" disabled={busy || !validSpeed || !complete} onClick={countEntries}>
              {count === 0 ? 'Neu zählen' : 'Trefferzahl ermitteln'}
            </button>
          ) : step < 4 ? (
            <button className="primary" disabled={!canNext || busy} onClick={() => setStep(step + 1)}>
              {actions[step]} <Icon name="arrow" size={17} />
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
                      towns: selectedTowns,
                      forms: selectedForms,
                      count,
                      limit: amount,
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
              Recherche starten
            </button>
          )}
        </div>
      </section>
    </div>
  );
}
