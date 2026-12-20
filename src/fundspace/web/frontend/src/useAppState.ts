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
  const [researchView, changeView] = useState<'list' | 'map'>('list');
  const [archiveOpen, setArchiveOpen] = useState(false);
  const [listSort, setListSort] = useState('newest');
  const [listPage, setListPage] = useState(0);
  const [mapPlace, setMapPlace] = useState<number>();
  const [coverage, setCoverage] = useState(false);
  const [researchesLoaded, setResearchesLoaded] = useState(false);
  const [jobId, setJobId] = useState(''),
    [profileId, setProfileId] = useState(''),
    [rows, setRows] = useState<Result[]>([]),
    [resultsStatus, setResultsStatus] = useState<'loading' | 'ready' | 'error'>('loading'),
    [resultMeta, setResultMeta] = useState({ total: 0, visible: 0 }),
    [resultPage, setResultPage] = useState(0),
    [query, setQuery] = useState(''),
    [researchQuery, setResearchQuery] = useState(''),
    [statusFilter, setStatusFilter] = useState('Alle Status'),
    [townQuery, setTownQuery] = useState(''),
    [formQuery, setFormQuery] = useState(''),
    [assessmentSummary, setAssessmentSummary] = useState<AssessmentSummary | null>(null);
  const [step, changeStep] = useState(0),
    [reachedStep, setReachedStep] = useState(0),
    [townIds, setTownIds] = useState<number[]>([]),
    [formIds, setFormIds] = useState<string[]>([]),
    [count, setCount] = useState<number | null>(null),
    [confirmation, setConfirmation] = useState(''),
    [allEntries, setAllEntries] = useState(false),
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
  const [revision, reload] = useState(0);
  const refresh = () => reload((n) => n + 1);
  const analysisPage = page === 'KI-Bewertungen';
  const search = analysisPage ? '' : query;
  useLayoutEffect(() => {
    setRows([]);
    setResultsStatus('loading');
    setResultMeta({ total: 0, visible: 0 });
    setAssessmentSummary(null);
  }, [jobId, profileId, page, search, resultPage]);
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
      if (errors.length) setNotice(`Fundspace konnte folgende Bereiche nicht laden: ${errors.join(', ')}. Lade die Seite erneut.`);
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
        setResultsStatus('ready');
        setResultMeta({ total: result.value.total, visible: result.value.visible });
      } else {
        setRows([]);
        setResultsStatus('error');
      }
      if (summary.status === 'fulfilled') setAssessmentSummary(summary.value);
      else setNotice('Die Bewertungsübersicht konnte nicht geladen werden.');
    }
    void load().catch((e) => {
      if (current) {
        setResultsStatus('error');
        setNotice(e.message);
      }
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
      setNotice(label);
      refresh();
      return result;
    } catch (e) {
      setNotice((e as Error).message);
      return null;
    } finally {
      setBusy(false);
    }
  };
  // Keep only navigation context in memory. The wizard always uses the live draft.
  const current = {
    page, researchView, researchQuery, statusFilter, mapPlace, coverage, archiveOpen, listSort, listPage,
    jobId, profileId, filter, query, resultPage,
  };
  type Visit = typeof current;
  const [past, setPast] = useState<Visit[]>([]);
  const [future, setFuture] = useState<Visit[]>([]);

  function show(target: string) {
    if (target === 'Meine Recherchen' || target === 'Neue Recherche') setResearchTab(target);
    if (target === 'Recherche') setResearchTab('Meine Recherchen');
    setPage(target);
    setNotice('');
    setManual(false);
  }

  function remember() {
    setPast((visits) => [...visits, current]);
    setFuture([]);
  }

  function navigate(target: string) {
    const destination = target === 'Recherche' ? researchTab : target;
    if (destination === page) return;
    remember();
    setResultPage(0);
    show(destination);
  }

  function goHome() {
    if (!archiveOpen) return navigate('Meine Recherchen');
    remember();
    setArchiveOpen(false);
    resetOverviewFilters();
    setResultPage(0);
    show('Meine Recherchen');
  }

  function setResearchView(next: Visit['researchView']) {
    if (next === researchView) return;
    remember();
    changeView(next);
  }

  function selectMapPlace(id?: number) {
    if (mapPlace === id) return;
    remember();
    setMapPlace(id);
  }

  function openResearch(id: string) {
    if (page === 'Neue Recherche') {
      setArchiveOpen(false);
      setListPage(0);
      // Starting finishes the draft. Back should open the overview, never the start form.
      setPast((visits) => visits.filter((visit) => visit.page !== 'Neue Recherche'));
      setFuture([]);
    } else {
      remember();
    }
    setJobId(id);
    setResultPage(0);
    setQuery('');
    show('Recherche');
  }

  function travel(back: boolean) {
    const from = back ? past : future;
    const visit = from.at(-1);
    if (!visit || busy) return;
    const pop = back ? setPast : setFuture;
    const push = back ? setFuture : setPast;
    pop(from.slice(0, -1));
    push((visits) => [...visits, current]);
    if (visit.page === 'Meine Recherchen') {
      changeView(visit.researchView);
      setArchiveOpen(visit.archiveOpen);
      setListSort(visit.listSort);
      setListPage(visit.listPage);
      setMapPlace(visit.mapPlace);
      setCoverage(visit.coverage);
      setResearchQuery(visit.researchQuery);
      setStatusFilter(visit.statusFilter);
    }
    if (visit.page === 'Recherche' || visit.page === 'KI-Bewertungen') {
      setJobId(visit.jobId);
      setResultPage(visit.resultPage);
      if (visit.page === 'Recherche') setQuery(visit.query);
      else {
        setProfileId(visit.profileId);
        setFilter(visit.filter);
      }
    }
    show(visit.page);
  }

  function setStep(next: number) {
    changeStep(next);
    setReachedStep((reached) => Math.max(reached, next));
  }

  function resetSearchSelection() {
    setTownIds([]);
    setFormIds([]);
    setTownQuery('');
    setFormQuery('');
    setCount(null);
    setConfirmation('');
    changeStep(0);
    setReachedStep(0);
  }

  function switchArchive() {
    remember();
    setArchiveOpen(!archiveOpen);
    resetOverviewFilters();
  }

  function resetOverviewFilters() {
    setMapPlace(undefined);
    setStatusFilter('Alle Status');
    setResearchQuery('');
    setListPage(0);
  }

  async function moveResearch() {
    if (!chosenJob) return;
    const archived = !chosenJob.archived;
    const message = archived ? 'Recherche archiviert.' : 'Recherche wiederhergestellt.';
    const result = await perform(message,
      () => request('/researches/' + chosenJob.id + '/archive', {
        method: 'POST', body: JSON.stringify({ archived }),
      }));
    if (result?.archived === archived) {
      setJobs((previous) => previous.map((job) => job.id === chosenJob.id ? { ...job, archived } : job));
      navigate('Meine Recherchen');
      setNotice(message);
    }
  }

  return {
    archiveOpen,
    switchArchive,
    listPage,
    setListPage,
    listSort,
    setListSort: (value: string) => {
      setListSort(value);
      setListPage(0);
    },
    moveResearch,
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
    goHome,
    canBack: past.length > 0 && !busy,
    canForward: future.length > 0 && !busy,
    goBack: () => travel(true),
    goForward: () => travel(false),
    notice,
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
    resultsStatus,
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
    setProfileId,
    setQuery,
    mapPlace,
    selectMapPlace,
    coverage,
    setCoverage,
    setResearchQuery: (value: string) => {
      setResearchQuery(value);
      setListPage(0);
      setMapPlace(undefined);
    },
    setResearchView,
    setResultPage,
    allEntries,
    setAllEntries,
    setSpeed,
    setStatusFilter: (value: string) => {
      setStatusFilter(value);
      setListPage(0);
      setMapPlace(undefined);
    },
    setStep,
    reachedStep,
    setReachedStep,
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
