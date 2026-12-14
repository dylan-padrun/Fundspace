import React, { useEffect, useLayoutEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';
import './shell.css';

type Research = {
  id: string;
  title: string;
  date: string;
  status: string;
  saved: number;
  partial: boolean;
  processed: number;
  limit: number | null;
  error?: string;
  counters?: Record<string, number>;
  missing_purpose?: number;
  request_state?: { phase: string; until: number; seconds: number } | null;
};
type Profile = { id: string; name: string; version: string; has_text: boolean };
type Catalogs = {
  ready: boolean;
  catalogs: {
    towns: Array<{ bfsId: number; name: string; canton: string }>;
    forms: Array<{ uid: string; name: { de?: string; fr?: string; it?: string } }>;
    date?: string;
  };
};
type Result = Record<string, string>;
type AssessmentSummary = { total: number; counts: Record<string, number> };
type AssessmentPreview = {
  confirmation: string;
  candidates: number;
  to_process: number;
  not_sent: number;
  provider: string;
  model: string;
};
type AssessmentState = {
  active: boolean;
  job_id?: string | null;
  profile_id?: string | null;
  count?: number;
  processed?: number;
  result: any;
};
const api = '/api';
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(api + path, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
      ...init?.headers,
    },
  });
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.detail || 'Die Anfrage konnte nicht abgeschlossen werden.');
  }
  if (response.headers.get('content-type')?.includes('spreadsheet')) {
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download =
      response.headers.get('content-disposition')?.match(/filename="([^"]+)/)?.[1] || 'Fundspace.xlsx';
    a.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    return undefined as T;
  }
  return response.json();
}
function dateLabel(value?: string) {
  if (!value) return '';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? '' : date.toLocaleString('de-CH');
}
const labels = [
  'Alle Organisationen',
  'Nur unbewertete Organisationen',
  'Nur veraltete Bewertungen',
  'Nur fehlgeschlagene Bewertungen',
];
function App() {
  const [page, setPage] = useState('Meine Recherchen'),
    [researchTab, setResearchTab] = useState('Meine Recherchen'),
    [notice, setNotice] = useState(''),
    [busy, setBusy] = useState(false);
  const [catalogs, setCatalogs] = useState<Catalogs | null>(null),
    [jobs, setJobs] = useState<Research[]>([]),
    [profiles, setProfiles] = useState<Profile[]>([]);
  const [jobId, setJobId] = useState(''),
    [profileId, setProfileId] = useState(''),
    [rows, setRows] = useState<Result[]>([]),
    [resultMeta, setResultMeta] = useState({ total: 0, visible: 0 }),
    [resultPage, setResultPage] = useState(0),
    [query, setQuery] = useState(''),
    [researchQuery, setResearchQuery] = useState(''),
    [statusFilter, setStatusFilter] = useState('Alle Status'),
    [townQuery, setTownQuery] = useState(''),
    [formQuery, setFormQuery] = useState(''),
    [assessmentSummary, setAssessmentSummary] = useState<AssessmentSummary | null>(null);
  const [step, setStep] = useState(0),
    [townIds, setTownIds] = useState<number[]>([]),
    [formIds, setFormIds] = useState<string[]>([]),
    [count, setCount] = useState<number | null>(null),
    [confirmation, setConfirmation] = useState(''),
    [limit, setLimit] = useState('100'),
    [speed, setSpeed] = useState('10'),
    [customSeconds, setCustomSeconds] = useState('15');
  const [filter, setFilter] = useState(labels[1]),
    [assessment, setAssessment] = useState<AssessmentState>({ active: false, result: null }),
    [provider, setProvider] = useState('ollama'),
    [model, setModel] = useState(''),
    [models, setModels] = useState<Array<{ name: string }>>([]);
  const [assessmentPreview, setAssessmentPreview] = useState<AssessmentPreview | null>(null);
  const [manual, setManual] = useState(false),
    [settings, setSettings] = useState<any>(null),
    [editZefix, setEditZefix] = useState(false);
  const [editingProfile, setEditingProfile] = useState<Profile | null>(null);
  const [openAICheck, setOpenAICheck] = useState('');
  const [revision, reload] = useState(0);
  const refresh = () => reload((n) => n + 1);
  const analysisPage = page === 'KI-Bewertungen';
  const search = analysisPage ? '' : query;
  useLayoutEffect(() => {
    setRows([]);
    setResultMeta({ total: 0, visible: 0 });
    setAssessmentSummary(null);
  }, [jobId, profileId, page, search, resultPage]);
  useEffect(() => {
    setResultPage(0);
  }, [jobId, profileId, page, search]);
  useEffect(() => {
    let current = true;
    async function load() {
      const loaded = await Promise.allSettled([
        request<Research[]>('/researches'),
        request<Profile[]>('/profiles'),
        request<Catalogs>('/catalogs'),
        request<any>('/settings'),
        request<AssessmentState>('/assessments/status'),
      ]);
      if (!current) return;
      const errors: string[] = [];
      const [j, p, c, s, a] = loaded;
      if (j.status === 'fulfilled') setJobs(j.value);
      else errors.push('Recherchen');
      if (p.status === 'fulfilled') setProfiles(p.value);
      else errors.push('Vereinsprofile');
      if (c.status === 'fulfilled') setCatalogs(c.value);
      else errors.push('Auswahllisten');
      if (s.status === 'fulfilled') {
        setSettings(s.value);
        setProvider(s.value.provider);
        setModel((previous) => previous || s.value.model?.name || '');
      } else errors.push('Einstellungen');
      if (a.status === 'fulfilled') setAssessment(a.value);
      else errors.push('Bewertungsstatus');
      if (errors.length) setNotice(`Nicht geladen: ${errors.join(', ')}.`);
      else setNotice('');
      if (!jobId || (page !== 'Recherche' && !(analysisPage && profileId))) return;
      const path = '/researches/' + jobId;
      const params = new URLSearchParams({ q: search, offset: String(resultPage * 50), page_size: '50' });
      if (analysisPage) params.set('profile_id', profileId);
      const [result, summary] = await Promise.allSettled([
        request<{ rows: Result[]; total: number; visible: number }>(path + '/results?' + params),
        analysisPage
          ? request<AssessmentSummary>(
              path + '/assessment-summary?profile_id=' + encodeURIComponent(profileId),
            )
          : Promise.resolve(null),
      ]);
      if (!current) return;
      if (result.status === 'fulfilled') {
        setRows(result.value.rows);
        setResultMeta({ total: result.value.total, visible: result.value.visible });
      } else setNotice('Die Organisationen konnten nicht geladen werden.');
      if (summary.status === 'fulfilled') setAssessmentSummary(summary.value);
      else setNotice('Die Bewertungsübersicht konnte nicht geladen werden.');
    }
    void load().catch((e) => {
      if (current) setNotice(e.message);
    });
    return () => {
      current = false;
    };
  }, [jobId, search, resultPage, page, analysisPage, profileId, revision]);
  const profileVersion = profiles.find((p) => p.id === profileId)?.version;
  useLayoutEffect(() => {
    setAssessmentPreview(null);
    if (!analysisPage || !jobId || !profileVersion || assessment.active || busy) return;
    let current = true;
    const params = new URLSearchParams({ job_id: jobId, profile_id: profileId, mode: filter });
    void request<AssessmentPreview>('/assessments/preview?' + params)
      .then((result) => {
        if (current && result.provider === provider) setAssessmentPreview(result);
      })
      .catch((e) => {
        if (current) setNotice(e.message);
      });
    return () => {
      current = false;
    };
  }, [
    analysisPage,
    jobId,
    profileId,
    profileVersion,
    filter,
    provider,
    model,
    assessment.active,
    busy,
    revision,
  ]);
  useEffect(() => {
    if (!jobs.some((j) => j.status === 'Läuft' || j.status === 'Pause angefordert') && !assessment.active)
      return;
    const timer = setTimeout(refresh, 2000);
    return () => clearTimeout(timer);
  }, [jobs, assessment.active, revision]);
  const chosenJob = jobs.find((j) => j.id === jobId);
  const perform = async (label: string, fn: () => Promise<any>) => {
    setBusy(true);
    setNotice('');
    try {
      const result = await fn();
      if (result?.status) setNotice(result.status);
      else setNotice(label);
      refresh();
      return result;
    } catch (e) {
      setNotice((e as Error).message);
      return null;
    } finally {
      setBusy(false);
    }
  };
  const navigate = (target: string) => {
    if (target === 'Recherche') target = researchTab;
    if (target === 'Meine Recherchen' || target === 'Neue Recherche') setResearchTab(target);
    setPage(target);
    setNotice('');
  };
  const setSelected = <T extends number | string>(list: T[], value: T, enabled: boolean) =>
    enabled ? Array.from(new Set([...list, value])) : list.filter((x) => x !== value);
  const resultBody = useMemo(
    () =>
      rows.map((r, i) => (
        <tr key={String(r.Organisation) + i}>
          <td>{r.Organisation}</td>
          <td>{r['Rechtsform / Typ']}</td>
          <td>{r.Ort}</td>
          <td>{r['Zweck / Tätigkeit']}</td>
          <td>{r.Bewertung}</td>
          <td>{r.Begründung}</td>
        </tr>
      )),
    [rows],
  );
  function openResearch(id: string) {
    setJobId(id);
    setResearchTab('Meine Recherchen');
    setPage('Recherche');
    setManual(false);
    setQuery('');
    setNotice('');
  }
  function wizard() {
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
        <aside className="steps">
          {titles.map((x, i) => (
            <button
              key={x}
              disabled={i > step || busy}
              aria-current={step === i ? 'step' : undefined}
              onClick={() => setStep(i)}
            >
              {i + 1}　{x}
            </button>
          ))}
        </aside>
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
                  .map((t) => t.name)
                  .join(', ')}
              </p>
              <p>
                <b>Rechtsformen</b> ·{' '}
                {forms
                  .filter((f) => formIds.includes(f.uid))
                  .map((f) => f.name.de)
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
                Fundspace fragt die ausgewählten Registereinträge bei der bestätigten Quelle ab und speichert
                Ergebnisse lokal.
              </p>
            </>
          )}
          <div className="actions">
            <button disabled={step === 0 || busy} onClick={() => setStep(step - 1)}>
              Zurück
            </button>
            {step < 4 ? (
              <button className="primary" disabled={!canNext || busy} onClick={() => setStep(step + 1)}>
                Weiter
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
  function overview() {
    const statuses = ['Alle Status', ...Array.from(new Set(jobs.map((j) => j.status))).sort()];
    const visible = jobs.filter(
      (j) =>
        (statusFilter === 'Alle Status' || j.status === statusFilter) &&
        researchQuery
          .trim()
          .toLocaleLowerCase()
          .split(/\s+/)
          .every((term) => `${j.title} ${j.date}`.toLocaleLowerCase().includes(term)),
    );
    return (
      <>
        <div className="actions">
          <button
            className="primary"
            onClick={() => {
              resetSearchSelection();
              navigate('Neue Recherche');
            }}
          >
            Neue Recherche
          </button>
        </div>
        {!jobs.length ? (
          <Card title="Noch keine Recherchen">
            <p>Erstelle eine Recherche, um eine Registerliste aufzubauen.</p>
          </Card>
        ) : (
          <Card title="Gespeicherte Recherchen">
            <div className="toolbar">
              <input
                aria-label="Recherchen suchen"
                placeholder="Gemeinde oder Datum"
                value={researchQuery}
                onChange={(e) => setResearchQuery(e.target.value)}
              />
              <label>
                Status
                <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
                  {statuses.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </label>
            </div>
            {!visible.length ? (
              <p>Keine passende Recherche. Ändere Suchbegriff oder Statusfilter.</p>
            ) : (
              <div className="scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Recherche</th>
                      <th>Datum</th>
                      <th>Gespeichert</th>
                      <th>Status</th>
                      <th></th>
                    </tr>
                  </thead>
                  <tbody>
                    {visible.map((j) => (
                      <tr key={j.id}>
                        <td>{j.title}</td>
                        <td>{j.date}</td>
                        <td>{j.saved}</td>
                        <td>{j.status}</td>
                        <td>
                          <button
                            onClick={() => {
                              openResearch(j.id);
                            }}
                          >
                            Öffnen
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        )}
      </>
    );
  }
  function detail() {
    if (!chosenJob)
      return (
        <Card title="Recherche wählen">
          <button onClick={() => navigate('Meine Recherchen')}>Zur Übersicht</button>
        </Card>
      );
    const waiting =
      chosenJob.request_state?.phase === 'waiting' || chosenJob.request_state?.phase === 'backoff';
    const seconds =
      waiting && chosenJob.request_state
        ? Math.max(0, Math.ceil(chosenJob.request_state.until - Date.now() / 1000))
        : 0;
    return (
      <>
        <Card title={chosenJob.title}>
          <p>
            <strong>{chosenJob.status}</strong> · {chosenJob.saved} gespeicherte Organisationen
          </p>
          {chosenJob.limit && (
            <>
              <progress
                max={chosenJob.limit}
                value={Math.min(chosenJob.processed, chosenJob.limit)}
                aria-label="Verarbeitete Registereinträge"
              />
              <p>
                {chosenJob.processed} von maximal {chosenJob.limit} Registereinträgen verarbeitet
              </p>
            </>
          )}
          {chosenJob.partial && (
            <p className="notice">
              Teilstand · Der Bestand ist möglicherweise unvollständig. Du kannst den aktuellen Stand trotzdem
              exportieren.
            </p>
          )}
          {chosenJob.missing_purpose ? (
            <p>{chosenJob.missing_purpose} gespeicherte Organisationen ohne Zweckangabe.</p>
          ) : null}
          {waiting && (
            <p role="status">
              {chosenJob.request_state?.phase === 'backoff'
                ? 'Wartezeit nach einem Verbindungsfehler'
                : 'Wartezeit zwischen Registeranfragen'}{' '}
              · nächste Anfrage frühestens in{' '}
              {Math.floor(seconds / 60)
                .toString()
                .padStart(2, '0')}
              :{(seconds % 60).toString().padStart(2, '0')} · {chosenJob.request_state?.seconds} Sekunden
              Abrufabstand.
            </p>
          )}
          {chosenJob.request_state?.phase === 'request' && (
            <p role="status">Registerdaten werden abgerufen.</p>
          )}
          {chosenJob.error && (
            <p className="notice" role="alert">
              {chosenJob.error}
            </p>
          )}
          {chosenJob.status === 'Abgeschlossen' && (
            <p>
              Die Recherche ist abgeschlossen. Die Registerabdeckung ist damit nicht vollständig bestätigt.
            </p>
          )}
          {chosenJob.status === 'Downloadlimit erreicht' && (
            <p>Der gewählte Umfang ist verarbeitet. Es können weitere passende Einträge existieren.</p>
          )}
          <div className="actions">
            {chosenJob.status === 'Läuft' ? (
              <button
                onClick={() =>
                  void perform('Pause angefordert', () =>
                    request('/researches/' + jobId + '/pause', { method: 'POST' }),
                  )
                }
              >
                Pausieren
              </button>
            ) : ['Pausiert', 'Unterbrochen', 'Konfiguriert'].includes(chosenJob.status) ? (
              <button
                onClick={() =>
                  void perform('Recherche fortgesetzt', () =>
                    request('/researches/' + jobId + '/resume', { method: 'POST' }),
                  )
                }
              >
                Fortsetzen
              </button>
            ) : null}
            <button
              className="primary"
              disabled={busy}
              onClick={() =>
                void perform('Registerliste heruntergeladen', () =>
                  request('/researches/' + jobId + '/export'),
                )
              }
            >
              Registerliste herunterladen
            </button>
            <button
              onClick={() => {
                navigate('KI-Bewertungen');
                setProfileId(profileId || profiles[0]?.id || '');
              }}
            >
              Diese Recherche bewerten
            </button>
          </div>
          {chosenJob.counters && Object.keys(chosenJob.counters).length > 0 && (
            <details>
              <summary>Abrufdetails</summary>
              <p>
                Lokal wiederverwendet: {chosenJob.counters.reused || 0} · Nicht passend:{' '}
                {chosenJob.counters.not_matching || 0} · Nicht mehr verfügbar:{' '}
                {chosenJob.counters.missing || 0} · Zu prüfen: {chosenJob.counters.review || 0}
              </p>
            </details>
          )}
        </Card>
        <Card title="Organisationen">
          <div className="toolbar">
            <input
              aria-label="Organisation suchen"
              placeholder="Organisation suchen"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setResultPage(0);
              }}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  e.preventDefault();
                  void refresh();
                }
              }}
            />
            <button onClick={() => void refresh()}>Suchen</button>
            <button
              disabled={chosenJob.status === 'Läuft' || chosenJob.status === 'Pause angefordert'}
              onClick={() => setManual(!manual)}
            >
              Organisation ergänzen
            </button>
          </div>
          {manual && (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const f = new FormData(e.currentTarget);
                void perform('Organisation gespeichert', () =>
                  request('/researches/' + jobId + '/organizations', {
                    method: 'POST',
                    body: JSON.stringify(Object.fromEntries(f)),
                  }),
                ).then((result) => {
                  if (result) setManual(false);
                });
              }}
            >
              <Field label="Organisation" name="name" required />
              <Field label="Rechtsform / Typ" name="form" />
              <Field label="Ort" name="town" />
              <Field label="Zweck / Tätigkeit" name="purpose" />
              <Field label="Quelle" name="source" required />
              <button className="primary">Speichern</button>
            </form>
          )}
          <p>
            {resultMeta.visible} passende Organisationen. Der Export enthält den vollständigen gespeicherten
            Stand.
          </p>
          {!rows.length ? <p>Keine Organisationen für diese Suche.</p> : <Grid rows={resultBody} />}
          <PageControls page={resultPage} total={resultMeta.visible} onChange={setResultPage} />
        </Card>
      </>
    );
  }
  function analysis() {
    const countLabels = [
      ['Geeignet', 'suitable'],
      ['Weitere Abklärung erforderlich', 'review'],
      ['Nicht geeignet', 'excluded'],
      ['Nicht bewertet', 'unrated'],
      ['Bewertung veraltet', 'stale'],
      ['Bewertung fehlgeschlagen', 'failed'],
    ];
    const activeForSelection =
      assessment.active && assessment.job_id === jobId && assessment.profile_id === profileId;
    const assessmentResult =
      assessment.job_id === jobId && assessment.profile_id === profileId ? assessment.result : null;
    return (
      <>
        <Card title="Bewertung vorbereiten">
          <label>
            Recherche
            <select
              value={jobId}
              onChange={(e) => {
                setJobId(e.target.value);
                setAssessmentSummary(null);
              }}
            >
              <option value="">Recherche auswählen</option>
              {jobs.map((j) => (
                <option key={j.id} value={j.id}>
                  {j.title} · {j.date}
                </option>
              ))}
            </select>
          </label>
          <label>
            Vereinsprofil
            <select
              value={profileId}
              onChange={(e) => {
                setProfileId(e.target.value);
                setAssessmentSummary(null);
              }}
            >
              <option value="">Verein auswählen</option>
              {profiles.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Bewertungsumfang
            <select value={filter} onChange={(e) => setFilter(e.target.value)}>
              {labels.map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
          {assessmentPreview && (
            <p>
              {assessmentPreview.to_process} von {assessmentPreview.candidates} Organisationen für diesen Lauf
              ·{' '}
              {assessmentPreview.provider === 'openai'
                ? 'OpenAI · externe Verarbeitung'
                : 'Ollama · lokale Verarbeitung'}{' '}
              · {assessmentPreview.model}
              {assessmentPreview.not_sent
                ? ` · ${assessmentPreview.not_sent} werden in diesem Lauf nicht an OpenAI gesendet`
                : ''}
            </p>
          )}
          <p>
            {provider === 'openai'
              ? 'OpenAI erhält beim Start den ausgelesenen PDF-Text und Angaben zu den ausgewählten Organisationen. Je nach Einstellungen deines API-Projekts können übermittelte Daten für Modelltraining verwendet werden. Verwende keine PDFs mit sensiblen Daten. Es können API-Kosten entstehen.'
              : 'Ollama verarbeitet die Auswahl lokal.'}
          </p>
          {activeForSelection && (
            <p role="status">
              Bewertung läuft: {assessment.processed || 0} von{' '}
              {assessment.count || assessmentPreview?.to_process || 0} verarbeitet. Die Ergebnisse werden
              lokal gespeichert.
            </p>
          )}
          {assessmentResult?.finished && (
            <p role={assessmentResult.message || assessmentResult.failed === 0 ? 'status' : 'alert'}>
              {assessmentResult.message ||
                `${(assessmentResult.processed || 0) - (assessmentResult.failed || 0)} Bewertungen gespeichert; ${assessmentResult.failed || 0} nicht erfolgreich.`}
            </p>
          )}
          <button
            className="primary"
            disabled={
              busy ||
              !jobId ||
              !profileId ||
              !assessmentPreview?.to_process ||
              (provider === 'openai' && !settings?.openai_key_saved) ||
              assessment.active
            }
            onClick={() =>
              void perform('Bewertung gestartet', () =>
                request('/assessments', {
                  method: 'POST',
                  body: JSON.stringify({
                    job_id: jobId,
                    profile_id: profileId,
                    mode: filter,
                    confirmation: assessmentPreview?.confirmation,
                  }),
                }),
              )
            }
          >
            {provider === 'openai' ? 'Mit OpenAI bewerten' : 'Lokal bewerten'}
          </button>
        </Card>
        {jobId && profileId && assessmentSummary && (
          <Card title="Bewertungsübersicht">
            <div
              style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(150px,1fr))', gap: 16 }}
            >
              {countLabels.map(([label, key]) => (
                <div
                  key={key}
                  style={{
                    border: '1px solid #d6deea',
                    borderRadius: 8,
                    padding: 16,
                    display: 'flex',
                    flexDirection: 'column',
                    gap: 8,
                  }}
                >
                  <span>{label}</span>
                  <strong style={{ fontSize: 24 }}>{assessmentSummary.counts[key] || 0}</strong>
                </div>
              ))}
            </div>
            <p>{assessmentSummary.total} Organisationen in dieser Recherche.</p>
          </Card>
        )}
        {jobId && profileId && (
          <Card title="Ergebnisse">
            {!rows.length ? (
              <p>Für diese Auswahl sind keine Organisationen gespeichert.</p>
            ) : (
              <Grid rows={resultBody} />
            )}
            <PageControls page={resultPage} total={resultMeta.visible} onChange={setResultPage} />
            <button
              className="primary"
              disabled={busy}
              onClick={() =>
                void perform('Bewertete Excel heruntergeladen', () =>
                  request('/researches/' + jobId + '/export?profile_id=' + profileId),
                )
              }
            >
              Bewertete Excel herunterladen
            </button>
          </Card>
        )}
      </>
    );
  }
  function profilePage() {
    return (
      <>
        <Card title={editingProfile ? 'Vereinsprofil bearbeiten' : 'Vereinsprofile'}>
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
              <input type="text" name="name" defaultValue={editingProfile?.name || ''} required />
            </label>
            <label>
              PDF mit auswählbarem Text
              <input type="file" name="file" accept="application/pdf" required />
            </label>
            <div className="actions">
              <button type="button" disabled={!editingProfile} onClick={() => setEditingProfile(null)}>
                Abbrechen
              </button>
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
            <button onClick={() => setEditingProfile(p)}>Profil bearbeiten</button>
          </Card>
        ))}
      </>
    );
  }
  function resetSearchSelection() {
    setTownIds([]);
    setFormIds([]);
    setTownQuery('');
    setFormQuery('');
    setCount(null);
    setConfirmation('');
    setStep(0);
  }
  function settingsPage() {
    return (
      <>
        <Card title="Zefix-Zugang">
          <p>
            {settings?.zefix_user_saved ? 'Zugang hinterlegt' : 'Noch nicht eingerichtet'} ·{' '}
            {settings?.connection?.date
              ? `Letzte Prüfung ${settings.connection.ok ? 'erfolgreich' : 'fehlgeschlagen'} · ${dateLabel(settings.connection.date)}`
              : 'Verbindung noch nicht geprüft'}
          </p>
          {catalogs?.catalogs?.date && (
            <p>Amtliche Auswahllisten geladen · {dateLabel(catalogs.catalogs.date)}</p>
          )}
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
              <button className="primary">Verbinden und Auswahllisten laden</button>
              <button type="button" onClick={() => setEditZefix(false)}>
                Abbrechen
              </button>
            </form>
          ) : (
            <>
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
            </>
          )}
        </Card>
        <Card title="KI-Anbieter">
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
                <select value={model} onChange={(e) => setModel(e.target.value)}>
                  {models.map((m) => (
                    <option key={m.name}>{m.name}</option>
                  ))}
                </select>
              </label>
              <button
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
        <Card title="Lokale Daten">
          <p>Fundspace speichert Arbeitsstände und Profile lokal auf diesem Gerät.</p>
          <code className="path">{settings?.data_folder}</code>
          <p>Passwörter bleiben im System-Schlüsselbund.</p>
        </Card>
      </>
    );
  }
  const pageBody =
    page === 'Neue Recherche'
      ? wizard()
      : page === 'Recherche'
        ? detail()
        : page === 'KI-Bewertungen'
          ? analysis()
          : page === 'Vereinsprofile'
            ? profilePage()
            : page === 'Einstellungen'
              ? settingsPage()
              : overview();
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
function Field({
  label,
  name,
  type = 'text',
  required = false,
}: {
  label: string;
  name: string;
  type?: string;
  required?: boolean;
}) {
  return (
    <label>
      {label}
      <input type={type} name={name} required={required} />
    </label>
  );
}
function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="card">
      <h2>{title}</h2>
      {children}
    </section>
  );
}
function Grid({ rows }: { rows: React.ReactNode }) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            <th>Organisation</th>
            <th>Rechtsform / Typ</th>
            <th>Ort</th>
            <th>Zweck / Tätigkeit</th>
            <th>Bewertung</th>
            <th>Begründung</th>
          </tr>
        </thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
  );
}
function PageControls({
  page,
  total,
  onChange,
}: {
  page: number;
  total: number;
  onChange: (page: number) => void;
}) {
  const pages = Math.max(1, Math.ceil(total / 50));
  return (
    <div className="actions">
      <button disabled={page === 0} onClick={() => onChange(page - 1)}>
        Vorherige 50
      </button>
      <span>
        Seite {page + 1} von {pages} · {total} Treffer
      </span>
      <button disabled={page + 1 >= pages} onClick={() => onChange(page + 1)}>
        Nächste 50
      </button>
    </div>
  );
}
createRoot(document.getElementById('root')!).render(<App />);
