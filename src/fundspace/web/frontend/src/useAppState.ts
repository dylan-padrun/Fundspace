import { useEffect, useLayoutEffect, useState } from 'react';
import { request } from './api';
import type { AssessmentPreview, AssessmentState, AssessmentSummary, Catalogs, Profile, Research, Result } from './api';

export const labels = [
  'Alle Organisationen',
  'Nur unbewertete Organisationen',
  'Nur veraltete Bewertungen',
  'Nur fehlgeschlagene Bewertungen',
];

export function useAppState() {
  const [page, setPage] = useState('Meine Recherchen'),
    [researchTab, setResearchTab] = useState('Meine Recherchen'),
    [notice, setNotice] = useState(''),
    [busy, setBusy] = useState(false);
  const [catalogs, setCatalogs] = useState<Catalogs | null>(null),
    [jobs, setJobs] = useState<Research[]>([]),
    [profiles, setProfiles] = useState<Profile[]>([]);
  const [researchView, setResearchView] = useState<'gallery' | 'list'>('gallery');
  const [researchesLoaded, setResearchesLoaded] = useState(false);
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
      if (j.status === 'fulfilled') {
        setJobs(j.value);
        setResearchesLoaded(true);
      } else errors.push('Recherchen');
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
  function openResearch(id: string) {
    setJobId(id);
    setResearchTab('Meine Recherchen');
    setPage('Recherche');
    setManual(false);
    setQuery('');
    setNotice('');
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

  return {
    assessment,
    assessmentPreview,
    assessmentSummary,
    busy,
    catalogs,
    chosenJob,
    confirmation,
    count,
    customSeconds,
    editZefix,
    editingProfile,
    filter,
    formIds,
    formQuery,
    jobId,
    jobs,
    limit,
    manual,
    model,
    models,
    navigate,
    notice,
    openAICheck,
    openResearch,
    page,
    perform,
    profileId,
    profiles,
    provider,
    query,
    refresh,
    researchQuery,
    researchesLoaded,
    researchView,
    resetSearchSelection,
    resultMeta,
    resultPage,
    rows,
    setAssessmentSummary,
    setConfirmation,
    setCount,
    setCustomSeconds,
    setEditZefix,
    setEditingProfile,
    setFilter,
    setFormIds,
    setFormQuery,
    setJobId,
    setLimit,
    setManual,
    setModel,
    setModels,
    setOpenAICheck,
    setProfileId,
    setQuery,
    setResearchQuery,
    setResearchView,
    setResultPage,
    setSelected,
    setSpeed,
    setStatusFilter,
    setStep,
    setTownIds,
    setTownQuery,
    settings,
    speed,
    statusFilter,
    step,
    townIds,
    townQuery,
  };
}

export type AppState = ReturnType<typeof useAppState>;
