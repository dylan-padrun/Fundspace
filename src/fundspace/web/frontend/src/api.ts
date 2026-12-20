export type Research = {
  id: string;
  towns?: Array<{ bfsId: number | string | null; name: string; canton?: string | null }>;
  forms?: Array<{ uid: string; name?: { de?: string; fr?: string; it?: string } }>;
  title: string;
  date: string;
  archived?: boolean;
  all_forms?: boolean;
  interval_seconds?: number;
  created_at?: string;
  status: string;
  saved: number;
  partial: boolean;
  processed: number;
  estimated_total?: number | null;
  limit: number | null;
  error?: string;
  counters?: Record<string, number>;
  missing_purpose?: number;
  request_state?: { phase: string; until: number; seconds: number } | null;
};
export type Profile = {
  id: string;
  name: string;
  version: string;
  assessment_problem: string | null;
  documents: Array<{ id: string; name: string }>;
};
export type Catalogs = {
  ready: boolean;
  catalogs: {
    towns: Array<{ bfsId: number; name: string; canton: string }>;
    forms: Array<{ uid: string; name: { de?: string; fr?: string; it?: string } }>;
    date?: string;
  };
};
export type Result = Record<string, string>;
export type AssessmentSummary = { total: number; counts: Record<string, number> };
export type AssessmentPreview = {
  confirmation: string;
  candidates: number;
  to_process: number;
  not_sent: number;
  provider: string;
  model: string;
};
export type AssessmentState = {
  active: boolean;
  job_id?: string | null;
  profile_id?: string | null;
  count?: number;
  processed?: number;
  result: any;
};
const api = '/api';
export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(api + path, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
      ...init?.headers,
    },
  });
  if (!response.ok) {
    if (response.status === 405 && /^\/researches\/[^/]+\/archive$/.test(path)) {
      throw new Error('Der laufende Fundspace-Server unterstützt die Archivfunktion nicht. Beende Fundspace und starte es aus dem aktualisierten Ordner neu.');
    }
    const data = await response.json().catch(() => ({}));
    if (typeof data?.detail === 'string' && data.detail) throw new Error(data.detail);
    if (path.startsWith('/profiles') && response.status === 422) {
      throw new Error('Prüfe den Vereinsnamen und wähle ein lesbares Bewertungs-PDF aus.');
    }
    if (path === '/researches' || path === '/research-count') {
      throw new Error('Prüfe die Gemeinden, Rechtsformen und den gewählten Umfang.');
    }
    throw new Error('Die Aktion konnte nicht abgeschlossen werden. Prüfe deine Eingaben oder lade die Seite erneut.');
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
