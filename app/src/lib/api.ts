export const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

/** Typed API error so callers can distinguish 404 from 5xx. */
export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = "ApiError";
  }
}

export const API_KEY = process.env.NEXT_PUBLIC_API_KEY || "";

export async function apiFetch(path: string, init?: RequestInit) {
  const headers = new Headers(init?.headers || {});
  if (API_KEY && !headers.has("X-API-Key")) {
    headers.set("X-API-Key", API_KEY);
  }
  const res = await fetch(`${API_BASE}${path}`, { 
    cache: "no-store", 
    ...init,
    headers 
  });
  if (!res.ok) throw new ApiError(res.status, `API error: ${res.status}`);
  return res.json();
}

type Params = Record<string, string | number | boolean | undefined | null>;

/** Build a query string, dropping empty values so the API's validators don't see "" for numbers. */
export function toQuery(params?: Params): string {
  if (!params) return "";
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v === undefined || v === null || v === "" || v === false) continue;
    qs.set(k, v === true ? "1" : String(v));
  }
  const s = qs.toString();
  return s ? `?${s}` : "";
}

export const api = {
  globalStats: () => apiFetch("/api/stats/global"),
  dashboard: () => apiFetch("/api/dashboard"),
  search: (params: Record<string, string | number>) => {
    const qs = new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])).toString();
    return apiFetch(`/api/search?${qs}`);
  },
  topics: () => apiFetch("/api/topics"),
  topic: (slug: string) => apiFetch(`/api/topics/${slug}`),
  institutions: () => apiFetch("/api/institutions"),
  institution: (slug: string) => apiFetch(`/api/institutions/${slug}`),
  institutionPapers: (slug: string, params?: Params) => apiFetch(`/api/institutions/${slug}/papers${toQuery(params)}`),
  // ── AgroTech / AgroMecha / Robotics ──
  agrotechTaxonomy: () => apiFetch("/api/agrotech/taxonomy"),
  agrotechOverview: () => apiFetch("/api/agrotech/overview"),
  agrotechIdeas: (params?: Params) => apiFetch(`/api/agrotech/ideas${toQuery(params)}`),
  agrotechIdea: (id: number | string) => apiFetch(`/api/agrotech/ideas/${encodeURIComponent(String(id))}`),
  agrotechSuites: () => apiFetch("/api/agrotech/suites"),
  agrotechExportUrl: (params?: Params) => `${API_BASE}/api/agrotech/export${toQuery(params)}`,
  scholars: (params?: Record<string, string | number>) => {
    const qs = params ? new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])).toString() : "";
    return apiFetch(`/api/scholars?${qs}`);
  },
  scholarsAll: (params?: Record<string, string | number>) => {
    const p = { limit: 500, ...(params || {}) };
    const qs = new URLSearchParams(Object.entries(p).map(([k, v]) => [k, String(v)])).toString();
    return apiFetch(`/api/scholars?${qs}`);
  },
  scholar: (id: number) => apiFetch(`/api/scholars/${id}`),
  trends: (params?: Record<string, string | number>) => {
    const qs = params ? new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])).toString() : "";
    return apiFetch(`/api/trends?${qs}`);
  },
  methods: (params?: Record<string, string | number>) => {
    const qs = params ? new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])).toString() : "";
    return apiFetch(`/api/methods?${qs}`);
  },
  methodInstitutionPapers: (slug: string, instSlug: string) => apiFetch(`/api/methods/${slug}/institutions/${instSlug}`),
  business: (params?: Record<string, string>) => {
    const qs = params ? new URLSearchParams(params).toString() : "";
    return apiFetch(`/api/business?${qs}`);
  },
  businessDetail: (id: string | number) => apiFetch(`/api/business/${id}`),
  gaps: (params?: Record<string, string | number>) => {
    const qs = params ? new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])).toString() : "";
    return apiFetch(qs ? `/api/gaps?${qs}` : "/api/gaps");
  },
  funding: (params?: Record<string, string | number>) => {
    const qs = params ? new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])).toString() : "";
    return apiFetch(`/api/funding?${qs}`);
  },
  health: () => apiFetch("/api/health"),
  paper: (id: string) => apiFetch(`/api/papers/${encodeURIComponent(id)}`),
  askPaper: (payload: { paper_id: string, question: string, language: string }) => apiFetch("/api/papers/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  }),
  generateLitReview: (payload: { query: string, topics?: string[], year_from?: number, year_to?: number, limit?: number }, signal?: AbortSignal) => apiFetch("/api/lit-review/generate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
    signal
  }),
  generateLitReviewStream: async (
    payload: { query: string, topics?: string[], year_from?: number, year_to?: number, limit?: number },
    signal?: AbortSignal,
    onSources?: (sources: any[]) => void,
    onChunk?: (chunk: string) => void,
    onError?: (err: string) => void
  ) => {
    const res = await fetch(`${API_BASE}/api/lit-review/generate`, {
      method: "POST",
      headers: { 
        "Content-Type": "application/json",
        ...(API_KEY ? { "X-API-Key": API_KEY } : {})
      },
      body: JSON.stringify(payload),
      signal
    });
    
    if (!res.ok) throw new ApiError(res.status, `API error: ${res.status}`);
    if (!res.body) throw new Error("No response body");
    
    const reader = res.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";
    
    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n\n');
        buffer = lines.pop() || "";
        
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6);
            try {
              const data = JSON.parse(dataStr);
              if (data.type === 'sources' && onSources) {
                onSources(data.data);
              } else if (data.type === 'content' && onChunk) {
                onChunk(data.data);
              } else if (data.type === 'error' && onError) {
                onError(data.data);
              } else if (data.type === 'done') {
                return;
              }
            } catch (e: any) {
              console.error("Error parsing stream data", e);
              if (onError) onError(e?.message || "Stream parsing error");
            }
          }
        }
      }
    } catch (err: any) {
      if (err.name !== 'AbortError' && onError) {
        onError(err.message || "Network error during streaming");
      }
      throw err;
    } finally {
      reader.releaseLock();
    }
  },
  getProjects: () => apiFetch("/api/projects"),
  getProject: (id: string) => apiFetch(`/api/projects/${id}`),
  createProject: (payload: { title: string, research_topic?: string }) => apiFetch("/api/projects", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  }),
  addPaperToProject: (projectId: string, paperId: string) => apiFetch(`/api/projects/${projectId}/papers`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ paper_id: paperId })
  }),
  getMatrix: (matrixId: string) => apiFetch(`/api/matrices/${encodeURIComponent(matrixId)}`),
  getProjectNotes: (projectId: string) => apiFetch(`/api/projects/${projectId}/notes`),
  addProjectNote: (projectId: string, content: string) => apiFetch(`/api/projects/${projectId}/notes`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ content })
  }),
  createMatrix: (payload: { title: string, project_id?: string }) => apiFetch("/api/matrices", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  }),
  extractMatrixStream: async (
    payload: { matrix_id: string, paper_ids: string[], columns: string[] },
    signal?: AbortSignal,
    onStatus?: (status: string) => void,
    onPaperExtracted?: (data: { paper_id: string, cells: any[] }) => void,
    onError?: (err: string) => void
  ) => {
    const res = await fetch(`${API_BASE}/api/extract`, {
      method: "POST",
      headers: { 
        "Content-Type": "application/json",
        ...(API_KEY ? { "X-API-Key": API_KEY } : {})
      },
      body: JSON.stringify(payload),
      signal
    });
    
    if (!res.ok) throw new ApiError(res.status, `API error: ${res.status}`);
    if (!res.body) throw new Error("No response body");
    
    const reader = res.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";
    
    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n\n');
        buffer = lines.pop() || "";
        
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6);
            try {
              const data = JSON.parse(dataStr);
              if (data.type === 'status' && onStatus) {
                onStatus(data.data);
              } else if (data.type === 'paper_extracted' && onPaperExtracted) {
                onPaperExtracted(data);
              } else if (data.type === 'error' && onError) {
                onError(data.data || "Unknown Error");
              } else if (data.type === 'done') {
                return;
              }
            } catch (e: any) {
              console.error("Error parsing stream data", e);
              if (onError) onError(e?.message || "Stream parsing error");
            }
          }
        }
      }
    } catch (err: any) {
      if (err.name !== 'AbortError' && onError) {
        onError(err.message || "Network error during streaming");
      }
      throw err;
    } finally {
      reader.releaseLock();
    }
  },
  backendStatus: async () => {
    try {
      const res = await fetch("/api/backend-control/status", { cache: "no-store" });
      return await res.json();
    } catch {
      return { running: false };
    }
  },
  startBackend: async () => {
    const res = await fetch("/api/backend-control/start", { method: "POST" });
    const data = await res.json();
    if (!res.ok) throw new Error(data?.message || "Failed to start backend");
    return data;
  },
  getTopicSynthesis: (slug: string, force = false) => apiFetch(`/api/topics/${slug}/synthesis${force ? '?force=true' : ''}`),
  getInstitutionIntelligence: (slug: string, force = false) => apiFetch(`/api/institutions/${slug}/intelligence${force ? '?force=true' : ''}`),
  getScholarIntelligence: (id: number, force = false) => apiFetch(`/api/scholars/${id}/intelligence${force ? '?force=true' : ''}`),
  getNationalAudit: (force = false) => apiFetch(`/api/brain/national-audit${force ? '?force=true' : ''}`),
  streamBrainChat: async (
    payload: { message: string, history?: any[] },
    callbacks: {
      onReasoning?: (delta: string) => void,
      onContent?: (delta: string) => void,
      onError?: (err: string) => void,
      signal?: AbortSignal
    }
  ) => {
    const res = await fetch(`${API_BASE}/api/brain/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(API_KEY ? { "X-API-Key": API_KEY } : {})
      },
      body: JSON.stringify(payload),
      signal: callbacks.signal
    });

    if (!res.ok) throw new ApiError(res.status, `Brain API error: ${res.status}`);
    if (!res.body) throw new Error("No response body");

    const reader = res.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";

    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n\n');
        buffer = lines.pop() || "";

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6);
            try {
              const data = JSON.parse(dataStr);
              if (data.type === 'reasoning' && callbacks.onReasoning) {
                callbacks.onReasoning(data.delta);
              } else if (data.type === 'content' && callbacks.onContent) {
                callbacks.onContent(data.delta);
              } else if (data.type === 'error' && callbacks.onError) {
                callbacks.onError(data.data || "Unknown Error");
              } else if (data.type === 'done') {
                return;
              }
            } catch (e: any) {
              console.error("Brain SSE parse error", e);
            }
          }
        }
      }
    } finally {
      reader.releaseLock();
    }
  }
};

