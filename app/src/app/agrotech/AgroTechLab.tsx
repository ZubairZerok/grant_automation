"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import {
  Bot, Search, Download, Wrench, Layers, Sparkles, BarChart3, Rocket, X, ChevronLeft, ChevronRight,
  AlertTriangle, RefreshCw, Lightbulb, SlidersHorizontal, ChevronDown, ChevronUp, Cpu,
} from "lucide-react";
import { api, apiFetch, toQuery } from "@/lib/api";
import styles from "./agrotech.module.css";
import {
  FOCUS_PILLARS, PILLAR_FALLBACK, IdeaCardView, IdeaGridSkeleton, PillarIcon, accent, nf,
  type IdeaCard, type Pillar, type PillarId, type Track,
} from "./shared";

/* ── API shapes ────────────────────────────────────────────────────── */
interface Overview {
  totals: {
    ideas: number; hardware: number; robotics: number; agromecha: number; focus: number;
    focus_high_high: number; focus_evidence_papers: number; flagship_suites: number; sectors: number;
  };
  pillars: Pillar[];
  tracks: Track[];
  sectors: { name: string; count: number; by_pillar: Partial<Record<PillarId, number>> }[];
  feasibility_impact: { feasibility: string; impact: string; count: number }[];
  spotlight: Record<"robotics" | "agromecha" | "sensing", IdeaCard[]>;
  top_tech: { name: string; count: number }[];
  evidence_years: { year: number; count: number }[];
}
interface IdeasResponse {
  total: number;
  page: number;
  limit: number;
  total_pages: number;
  items: IdeaCard[];
  facets: {
    pillars: Partial<Record<PillarId, number>>;
    tracks: Record<string, number>;
    sectors: Record<string, number>;
    hardware: number;
    base_total: number;
  };
}
interface Suite {
  id: string; name: string; short_name: string; slug: string; tier: string; headline: string;
  problem_statement: string; target_users: string; purpose: string; differentiator: string;
  complexity: string; commercial_potential: string; feasibility: string; revenue_model: string;
  mvp_scope: string; expansion_path: string; domain_name: string; modules?: unknown[]; absorbed_ideas_count?: number;
}

/* ── URL-backed filter state ───────────────────────────────────────── */
type View = "explore" | "spotlight" | "insights" | "suites";
const VIEWS: { id: View; label: string; icon: typeof Search }[] = [
  { id: "explore", label: "Idea Explorer", icon: Search },
  { id: "spotlight", label: "Spotlight", icon: Sparkles },
  { id: "insights", label: "Market Insights", icon: BarChart3 },
  { id: "suites", label: "Flagship Suites", icon: Layers },
];
const SORTS = [
  { id: "score", label: "Venture score" },
  { id: "citations", label: "Evidence strength" },
  { id: "recent", label: "Most recent evidence" },
  { id: "papers", label: "Most supporting papers" },
  { id: "alpha", label: "A → Z" },
];
const LEVELS = ["High", "Medium", "Low"];
const PAGE_SIZE = 24;

interface Filters {
  view: View; q: string; pillar: string; track: string; sector: string;
  feasibility: string; impact: string; hw: boolean; suite: boolean; sort: string; page: number;
}

// `pillar` in the URL: absent → Robotics + AgroMecha focus, "all" → every pillar.
const FOCUS_KEY = FOCUS_PILLARS.join(",");

function readFilters(sp: URLSearchParams): Filters {
  const view = (sp.get("view") as View) || "explore";
  const page = Math.max(1, parseInt(sp.get("page") || "1", 10) || 1);
  return {
    view: VIEWS.some((v) => v.id === view) ? view : "explore",
    q: sp.get("q") || "",
    pillar: sp.get("pillar") ?? FOCUS_KEY,
    track: sp.get("track") || "",
    sector: sp.get("sector") || "",
    feasibility: sp.get("feasibility") || "",
    impact: sp.get("impact") || "",
    hw: sp.get("hw") === "1",
    suite: sp.get("suite") === "1",
    sort: SORTS.some((s) => s.id === sp.get("sort")) ? (sp.get("sort") as string) : "score",
    page,
  };
}

function writeFilters(f: Filters): string {
  const qs = new URLSearchParams();
  if (f.view !== "explore") qs.set("view", f.view);
  if (f.q) qs.set("q", f.q);
  if (f.pillar !== FOCUS_KEY) qs.set("pillar", f.pillar || "all");
  if (f.track) qs.set("track", f.track);
  if (f.sector) qs.set("sector", f.sector);
  if (f.feasibility) qs.set("feasibility", f.feasibility);
  if (f.impact) qs.set("impact", f.impact);
  if (f.hw) qs.set("hw", "1");
  if (f.suite) qs.set("suite", "1");
  if (f.sort !== "score") qs.set("sort", f.sort);
  if (f.page > 1) qs.set("page", String(f.page));
  return qs.toString();
}

function apiParams(f: Filters) {
  return {
    q: f.q,
    pillar: f.pillar === "all" ? "" : f.pillar,
    track: f.track,
    sector: f.sector,
    feasibility: f.feasibility,
    impact: f.impact,
    hardware: f.hw ? 1 : undefined,
    suite_only: f.suite,
    sort: f.sort,
    page: f.page,
    limit: PAGE_SIZE,
  };
}

/* ══════════════════════════════════════════════════════════════════ */

export default function AgroTechLab() {
  const sp = useSearchParams();
  const router = useRouter();
  const pathname = usePathname();
  const filters = useMemo(() => readFilters(new URLSearchParams(sp.toString())), [sp]);

  const update = useCallback(
    (patch: Partial<Filters>, keepPage = false) => {
      const next: Filters = { ...filters, ...patch };
      if (!keepPage && patch.page === undefined) next.page = 1;
      const qs = writeFilters(next);
      router.replace(qs ? `${pathname}?${qs}` : pathname, { scroll: false });
    },
    [filters, pathname, router],
  );

  /* overview + taxonomy + suites (one round-trip, cached server-side) */
  const [reloadToken, setReloadToken] = useState(0);
  const [meta, setMeta] = useState<{ overview?: Overview; suites?: Suite[]; error?: string } | null>(null);
  useEffect(() => {
    let alive = true;
    Promise.all([api.agrotechOverview(), api.agrotechSuites()])
      .then(([overview, suites]) => alive && setMeta({ overview, suites: suites.suites || [] }))
      .catch((e: Error) => alive && setMeta({ error: e.message || "Failed to load" }));
    return () => {
      alive = false;
    };
  }, [reloadToken]);

  const overview = meta?.overview;
  const pillars = useMemo(() => {
    const map: Record<string, Pillar> = { ...PILLAR_FALLBACK };
    overview?.pillars.forEach((p) => (map[p.id] = p));
    return map;
  }, [overview]);
  const trackLabels = useMemo(() => {
    const map: Record<string, string> = {};
    overview?.tracks.forEach((t) => (map[t.id] = t.label));
    return map;
  }, [overview]);

  /* ideas list — derived loading state, stale results stay visible while fetching */
  const params = useMemo(() => apiParams(filters), [filters]);
  const key = useMemo(() => JSON.stringify(params), [params]);
  const [ideas, setIdeas] = useState<{ key: string; data?: IdeasResponse; error?: string } | null>(null);
  useEffect(() => {
    if (filters.view !== "explore") return;
    const ctrl = new AbortController();
    apiFetch(`/api/agrotech/ideas${toQuery(params)}`, { signal: ctrl.signal })
      .then((data: IdeasResponse) => setIdeas({ key, data }))
      .catch((e: Error) => {
        if (e.name !== "AbortError") setIdeas({ key, error: e.message || "Failed to load ideas" });
      });
    return () => ctrl.abort();
  }, [key, params, filters.view, reloadToken]);
  const loadingIdeas = ideas?.key !== key;

  /* debounced search box; re-sync when the URL changes underneath it */
  const [qInput, setQInput] = useState(filters.q);
  const [syncedQ, setSyncedQ] = useState(filters.q);
  const [committedQ, setCommittedQ] = useState(filters.q);
  if (syncedQ !== filters.q) {
    setSyncedQ(filters.q);
    // Only overwrite the box for external changes (chip removal, back button),
    // not for the echo of our own debounced commit — the user may have kept typing.
    if (filters.q !== committedQ) setQInput(filters.q);
  }
  useEffect(() => {
    const t = setTimeout(() => {
      const v = qInput.trim();
      if (v !== filters.q) {
        setCommittedQ(v);
        update({ q: v });
      }
    }, 350);
    return () => clearTimeout(t);
  }, [qInput, filters.q, update]);

  const goExplore = (patch: Partial<Filters>) => {
    update({ view: "explore", ...patch });
    requestAnimationFrame(() => document.getElementById("lab-tabs")?.scrollIntoView({ behavior: "smooth", block: "start" }));
  };

  const exportHref = api.agrotechExportUrl({ ...params, page: undefined, limit: undefined, sort: undefined });

  if (meta?.error) {
    return (
      <div className={styles.page}>
        <div className={styles.errorBox} role="alert">
          <AlertTriangle size={18} />
          <div>
            <strong>Could not load the AgroTech Lab.</strong>
            <div style={{ marginTop: 4 }}>The API at port 8000 did not respond ({meta.error}). Start the backend and retry.</div>
            <button className="btn btn-ghost" style={{ marginTop: 10 }} onClick={() => { setMeta(null); setReloadToken((n) => n + 1); }}>
              <RefreshCw size={14} /> Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  const t = overview?.totals;

  return (
    <div className={styles.page}>
      {/* ── Hero ─────────────────────────────────────────────────── */}
      <section className={styles.hero} aria-labelledby="lab-title">
        <span className={styles.heroEyebrow}><Bot size={13} /> AgroTech · AgroMecha · Robotics Venture Lab</span>
        <h1 id="lab-title" className={styles.heroTitle}>
          Machines, robots &amp; smart-farm products — <em>backed by Bangladesh&apos;s research</em>
        </h1>
        <p className={styles.heroLead}>
          Every idea here is a buildable product distilled from peer-reviewed agricultural research: classified into
          pillars and tracks, scored on feasibility, impact and evidence, and linked to the papers, scholars and
          institutions behind it.
        </p>
        <div className={styles.heroActions}>
          <button className={`${styles.heroBtn} ${styles.heroBtnPrimary}`} onClick={() => goExplore({ pillar: FOCUS_KEY, track: "" })}>
            <Rocket size={15} /> Explore Robotics &amp; AgroMecha
          </button>
          <button className={styles.heroBtn} onClick={() => goExplore({ pillar: FOCUS_KEY, hw: true })}>
            <Wrench size={15} /> Hardware products only
          </button>
          <a className={styles.heroBtn} href={exportHref} download>
            <Download size={15} /> Export current view (CSV)
          </a>
        </div>
        <div className={styles.heroStats}>
          {[
            { label: "AgroTech product ideas", value: t?.ideas, color: "#10b981" },
            { label: "Robotics & autonomy", value: t?.robotics, color: pillars.robotics.color },
            { label: "AgroMecha machines", value: t?.agromecha, color: pillars.agromecha.color },
            { label: "Hardware products", value: t?.hardware, color: "#f59e0b" },
            { label: "High feas. × high impact (focus)", value: t?.focus_high_high, color: "#a78bfa" },
            { label: "Evidence papers (focus)", value: t?.focus_evidence_papers, color: "#38bdf8" },
          ].map((s) => (
            <div key={s.label} className={styles.heroStat} style={accent(s.color)}>
              <div className={styles.heroStatValue}>
                {s.value === undefined ? <span className="skeleton" style={{ display: "inline-block", width: 70, height: 24, opacity: 0.3 }} /> : nf.format(s.value)}
              </div>
              <div className={styles.heroStatLabel}><span className={styles.heroStatDot} />{s.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* ── Pillars ──────────────────────────────────────────────── */}
      <section aria-labelledby="pillars-title">
        <div className={styles.sectionHead}>
          <div>
            <h2 id="pillars-title" className={styles.sectionTitle}>Five technology pillars</h2>
            <p className={styles.sectionSub}>Robotics and AgroMecha are this lab&apos;s focus; pick any pillar to explore its ideas.</p>
          </div>
        </div>
        <div className={styles.pillarGrid}>
          {(overview?.pillars || Object.values(PILLAR_FALLBACK)).map((p) => {
            const active = filters.view === "explore" && filters.pillar === p.id;
            return (
              <button
                key={p.id}
                className={`${styles.pillarCard} ${active ? styles.pillarCardActive : ""}`}
                style={accent(p.color)}
                onClick={() => goExplore({ pillar: p.id, track: "" })}
                aria-pressed={active}
              >
                {FOCUS_PILLARS.includes(p.id) && <span className={styles.focusRibbon}>Focus</span>}
                <div className={styles.pillarIcon}><PillarIcon icon={p.icon} size={19} /></div>
                <div className={styles.pillarName}>{p.label}</div>
                <div className={styles.pillarTag}>{p.tagline}</div>
                <div className={styles.pillarCount}>
                  {p.count === undefined ? "—" : nf.format(p.count)} <small>ideas</small>
                </div>
                <div className={styles.pillarMeta}>
                  <span><b>{nf.format(p.hardware_count || 0)}</b> hardware</span>
                  <span><b>{p.avg_score_pct ?? "—"}</b> avg score</span>
                </div>
              </button>
            );
          })}
        </div>
      </section>

      {/* ── Tabs ─────────────────────────────────────────────────── */}
      <section id="lab-tabs" style={{ scrollMarginTop: 16 }}>
        <div className={styles.tabs} role="tablist" aria-label="AgroTech Lab views">
          {VIEWS.map((v) => (
            <button
              key={v.id}
              role="tab"
              aria-selected={filters.view === v.id}
              className={`${styles.tab} ${filters.view === v.id ? styles.tabActive : ""}`}
              onClick={() => update({ view: v.id }, true)}
            >
              <v.icon size={15} /> {v.label}
              {v.id === "suites" && t && <span className={styles.tabCount}>{t.flagship_suites}</span>}
            </button>
          ))}
        </div>

        <div style={{ marginTop: "1.25rem" }}>
          {filters.view === "explore" && (
            <Explorer
              filters={filters}
              update={update}
              qInput={qInput}
              setQInput={setQInput}
              overview={overview}
              pillars={pillars}
              trackLabels={trackLabels}
              result={ideas?.data}
              error={ideas?.key === key ? ideas?.error : undefined}
              loading={loadingIdeas}
              exportHref={exportHref}
              onRetry={() => setReloadToken((n) => n + 1)}
            />
          )}
          {filters.view === "spotlight" && <Spotlight overview={overview} pillars={pillars} trackLabels={trackLabels} />}
          {filters.view === "insights" && <Insights overview={overview} pillars={pillars} goExplore={goExplore} />}
          {filters.view === "suites" && <Suites suites={meta?.suites} />}
        </div>
      </section>
    </div>
  );
}

/* ── Explorer ──────────────────────────────────────────────────────── */
function Explorer({
  filters, update, qInput, setQInput, overview, pillars, trackLabels, result, error, loading, exportHref, onRetry,
}: {
  filters: Filters;
  update: (patch: Partial<Filters>, keepPage?: boolean) => void;
  qInput: string;
  setQInput: (v: string) => void;
  overview?: Overview;
  pillars: Record<string, Pillar>;
  trackLabels: Record<string, string>;
  result?: IdeasResponse;
  error?: string;
  loading: boolean;
  exportHref: string;
  onRetry: () => void;
}) {
  const [showMore, setShowMore] = useState(Boolean(filters.sector || filters.feasibility || filters.impact));
  const facets = result?.facets;
  const selectedPillars = filters.pillar === "all" ? [] : filters.pillar.split(",").filter(Boolean);
  const pillarCount = (ids: string[]) => ids.reduce((n, id) => n + (facets?.pillars?.[id as PillarId] || 0), 0);

  const visibleTracks = (overview?.tracks || []).filter(
    (tr) => (selectedPillars.length === 0 || selectedPillars.includes(tr.pillar)) && ((facets?.tracks?.[tr.id] || 0) > 0 || tr.id === filters.track),
  );

  const activeChips: { label: string; clear: Partial<Filters> }[] = [];
  if (filters.q) activeChips.push({ label: `“${filters.q}”`, clear: { q: "" } });
  if (filters.track) activeChips.push({ label: trackLabels[filters.track] || filters.track, clear: { track: "" } });
  if (filters.sector) activeChips.push({ label: filters.sector, clear: { sector: "" } });
  if (filters.feasibility) activeChips.push({ label: `${filters.feasibility} feasibility`, clear: { feasibility: "" } });
  if (filters.impact) activeChips.push({ label: `${filters.impact} impact`, clear: { impact: "" } });
  if (filters.hw) activeChips.push({ label: "Hardware only", clear: { hw: false } });
  if (filters.suite) activeChips.push({ label: "Flagship-linked", clear: { suite: false } });

  const pillarOptions: { key: string; label: string; color?: string; ids: string[] }[] = [
    { key: FOCUS_KEY, label: "Robotics + AgroMecha", color: "#7c3aed", ids: FOCUS_PILLARS },
    ...(overview?.pillars || Object.values(PILLAR_FALLBACK)).map((p) => ({ key: p.id, label: p.short, color: p.color, ids: [p.id] })),
    { key: "all", label: "All pillars", ids: [] },
  ];

  const total = result?.total ?? 0;
  const start = total === 0 ? 0 : (filters.page - 1) * PAGE_SIZE + 1;
  const end = Math.min(total, filters.page * PAGE_SIZE);

  return (
    <div>
      <div className={styles.filterPanel}>
        <div className={styles.filterRow}>
          <label className={styles.searchBox}>
            <Search size={16} color="var(--slate)" />
            <input
              type="search"
              value={qInput}
              onChange={(e) => setQInput(e.target.value)}
              placeholder="Search ideas, customers, technologies — e.g. transplanter, drone, solar dryer"
              aria-label="Search AgroTech ideas"
            />
            {qInput && (
              <button onClick={() => setQInput("")} aria-label="Clear search" style={{ border: "none", background: "none", cursor: "pointer", color: "var(--slate)", display: "flex" }}>
                <X size={15} />
              </button>
            )}
          </label>
          <select className={styles.select} value={filters.sort} onChange={(e) => update({ sort: e.target.value })} aria-label="Sort ideas">
            {SORTS.map((s) => <option key={s.id} value={s.id}>Sort: {s.label}</option>)}
          </select>
          <button className={`${styles.toggle} ${filters.hw ? styles.toggleOn : ""}`} onClick={() => update({ hw: !filters.hw })} aria-pressed={filters.hw}>
            <Wrench size={14} /> Hardware{facets ? ` (${nf.format(facets.hardware)})` : ""}
          </button>
          <button className={`${styles.toggle} ${filters.suite ? styles.toggleOn : ""}`} onClick={() => update({ suite: !filters.suite })} aria-pressed={filters.suite}>
            <Layers size={14} /> Flagship-linked
          </button>
          <button className={`${styles.toggle} ${showMore ? styles.toggleOn : ""}`} onClick={() => setShowMore((v) => !v)} aria-expanded={showMore}>
            <SlidersHorizontal size={14} /> Filters
          </button>
        </div>

        <div className={styles.pillarChips} role="group" aria-label="Pillar">
          {pillarOptions.map((o) => {
            const on = filters.pillar === o.key;
            const count = o.key === "all" ? facets?.base_total : pillarCount(o.ids);
            return (
              <button
                key={o.key}
                className={`${styles.pillarChip} ${on ? styles.pillarChipOn : ""}`}
                style={o.color ? accent(o.color) : undefined}
                onClick={() => update({ pillar: o.key, track: "" })}
                aria-pressed={on}
              >
                {o.color && <span className={styles.dot} />}
                {o.label}
                {count !== undefined && <span className={styles.chipCount}>{nf.format(count)}</span>}
              </button>
            );
          })}
        </div>

        {visibleTracks.length > 0 && (
          <div className={styles.pillarChips} role="group" aria-label="Track">
            {visibleTracks.map((tr) => {
              const on = filters.track === tr.id;
              return (
                <button
                  key={tr.id}
                  className={`${styles.trackChip} ${on ? styles.trackChipOn : ""}`}
                  style={accent(pillars[tr.pillar]?.color || "#64748b")}
                  onClick={() => update({ track: on ? "" : tr.id })}
                  aria-pressed={on}
                >
                  {tr.label}
                  <span className={styles.chipCount}>{nf.format(facets?.tracks?.[tr.id] || 0)}</span>
                </button>
              );
            })}
          </div>
        )}

        {showMore && (
          <div className={styles.filterRow}>
            <select className={styles.select} value={filters.sector} onChange={(e) => update({ sector: e.target.value })} aria-label="Sector">
              <option value="">All sectors</option>
              {(overview?.sectors || []).map((s) => <option key={s.name} value={s.name}>{s.name}</option>)}
            </select>
            <select className={styles.select} value={filters.feasibility} onChange={(e) => update({ feasibility: e.target.value })} aria-label="Feasibility">
              <option value="">Any feasibility</option>
              {LEVELS.map((l) => <option key={l} value={l}>{l} feasibility</option>)}
            </select>
            <select className={styles.select} value={filters.impact} onChange={(e) => update({ impact: e.target.value })} aria-label="Impact">
              <option value="">Any impact</option>
              {LEVELS.map((l) => <option key={l} value={l}>{l} impact</option>)}
            </select>
          </div>
        )}

        {activeChips.length > 0 && (
          <div className={styles.activeFilters}>
            Active:
            {activeChips.map((c) => (
              <button key={c.label} className="chip" style={{ border: "none", cursor: "pointer", gap: 4, alignItems: "center" }} onClick={() => update(c.clear)}>
                {c.label} <X size={11} />
              </button>
            ))}
            <button className={styles.clearBtn} onClick={() => update({ q: "", track: "", sector: "", feasibility: "", impact: "", hw: false, suite: false })}>
              Clear all
            </button>
          </div>
        )}
      </div>

      <div className={styles.resultBar} aria-live="polite">
        <div>
          {result ? (
            <>Showing <strong>{nf.format(start)}–{nf.format(end)}</strong> of <strong>{nf.format(total)}</strong> ideas{loading && " · updating…"}</>
          ) : loading ? "Loading ideas…" : null}
        </div>
        <a className="btn btn-ghost" href={exportHref} download style={{ padding: "0.45rem 0.9rem", fontSize: "0.8rem" }}>
          <Download size={14} /> CSV ({nf.format(total)})
        </a>
      </div>

      {error ? (
        <div className={styles.errorBox} role="alert">
          <AlertTriangle size={18} />
          <div>
            Could not load ideas: {error}
            <div><button className={styles.clearBtn} onClick={onRetry} style={{ padding: 0, marginTop: 6 }}>Retry</button></div>
          </div>
        </div>
      ) : !result ? (
        <IdeaGridSkeleton n={9} />
      ) : result.items.length === 0 ? (
        <div className={styles.empty}>
          <Lightbulb size={30} />
          <h4>No ideas match these filters</h4>
          <p>Try a broader pillar, remove a filter, or search a simpler keyword.</p>
          <button className="btn btn-ghost" style={{ marginTop: 12 }} onClick={() => update({ q: "", track: "", sector: "", feasibility: "", impact: "", hw: false, suite: false, pillar: "all" })}>
            Reset filters
          </button>
        </div>
      ) : (
        <div style={{ opacity: loading ? 0.55 : 1, transition: "opacity 0.2s" }}>
          <div className={styles.ideaGrid}>
            {result.items.map((idea) => (
              <IdeaCardView key={idea.id} idea={idea} pillars={pillars} trackLabels={trackLabels} />
            ))}
          </div>
          <Pager page={filters.page} totalPages={result.total_pages} onPage={(p) => {
            update({ page: p }, true);
            document.getElementById("lab-tabs")?.scrollIntoView({ behavior: "smooth", block: "start" });
          }} />
        </div>
      )}
    </div>
  );
}

function Pager({ page, totalPages, onPage }: { page: number; totalPages: number; onPage: (p: number) => void }) {
  if (totalPages <= 1) return null;
  const pages: (number | "…")[] = [];
  const add = (p: number) => pages[pages.length - 1] !== p && pages.push(p);
  add(1);
  if (page - 2 > 2) pages.push("…");
  for (let p = Math.max(2, page - 2); p <= Math.min(totalPages - 1, page + 2); p++) add(p);
  if (page + 2 < totalPages - 1) pages.push("…");
  add(totalPages);
  return (
    <nav className={styles.pager} aria-label="Pagination">
      <button className={styles.pageBtn} disabled={page <= 1} onClick={() => onPage(page - 1)} aria-label="Previous page"><ChevronLeft size={15} /></button>
      {pages.map((p, i) =>
        p === "…" ? (
          <span key={`gap-${i}`} style={{ color: "var(--slate)", padding: "0 4px" }}>…</span>
        ) : (
          <button key={p} className={`${styles.pageBtn} ${p === page ? styles.pageBtnOn : ""}`} onClick={() => onPage(p)} aria-current={p === page ? "page" : undefined}>
            {p}
          </button>
        ),
      )}
      <button className={styles.pageBtn} disabled={page >= totalPages} onClick={() => onPage(page + 1)} aria-label="Next page"><ChevronRight size={15} /></button>
    </nav>
  );
}

/* ── Spotlight ─────────────────────────────────────────────────────── */
function Spotlight({ overview, pillars, trackLabels }: { overview?: Overview; pillars: Record<string, Pillar>; trackLabels: Record<string, string> }) {
  const [tab, setTab] = useState<"robotics" | "agromecha" | "sensing">("robotics");
  const items = overview?.spotlight?.[tab];
  return (
    <div>
      <div className={styles.sectionHead}>
        <div>
          <h2 className={styles.sectionTitle}><Sparkles size={18} color="#7c3aed" /> Top-ranked machines</h2>
          <p className={styles.sectionSub}>Highest venture scores among physical products on each pillar&apos;s core tracks.</p>
        </div>
        <div className={styles.pillarChips}>
          {(["robotics", "agromecha", "sensing"] as const).map((id) => (
            <button key={id} className={`${styles.pillarChip} ${tab === id ? styles.pillarChipOn : ""}`} style={accent(pillars[id].color)} onClick={() => setTab(id)} aria-pressed={tab === id}>
              <span className={styles.dot} /> {pillars[id].label}
            </button>
          ))}
        </div>
      </div>
      {!items ? (
        <IdeaGridSkeleton n={6} />
      ) : (
        <div className={styles.ideaGrid}>
          {items.map((idea) => <IdeaCardView key={idea.id} idea={idea} pillars={pillars} trackLabels={trackLabels} />)}
        </div>
      )}
    </div>
  );
}

/* ── Insights ──────────────────────────────────────────────────────── */
function PillarLegend({ order, pillars }: { order: string[]; pillars: Record<string, Pillar> }) {
  return (
    <div className={styles.legend}>
      {order.map((id) => (
        <span key={id} style={accent(pillars[id].color)}><i /> {pillars[id].short}</span>
      ))}
    </div>
  );
}

// Sequential violet ramp (light → dark) for the feasibility × impact heatmap.
const HEAT_RAMP = ["#f5f3ff", "#ede9fe", "#ddd6fe", "#c4b5fd", "#a78bfa", "#8b5cf6", "#7c3aed", "#6d28d9", "#5b21b6"];

function Insights({ overview, pillars, goExplore }: {
  overview?: Overview;
  pillars: Record<string, Pillar>;
  goExplore: (patch: Partial<Filters>) => void;
}) {
  const [allTracks, setAllTracks] = useState(false);
  if (!overview) return <IdeaGridSkeleton n={4} />;
  const pillarOrder = overview.pillars.map((p) => p.id);
  const tracks = [...overview.tracks]
    .filter((tr) => (tr.count || 0) > 0 && (allTracks || FOCUS_PILLARS.includes(tr.pillar)))
    .sort((a, b) => (b.count || 0) - (a.count || 0));
  const maxTrack = Math.max(1, ...tracks.map((tr) => tr.count || 0));
  const fiMax = Math.max(1, ...overview.feasibility_impact.map((c) => c.count));
  const fi = (f: string, i: string) => overview.feasibility_impact.find((c) => c.feasibility === f && c.impact === i)?.count || 0;
  const sectorMax = Math.max(1, ...overview.sectors.map((s) => s.count));
  const years = overview.evidence_years.filter((y) => y.year >= 2005);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
      <div className={styles.panelGrid}>
        <div className={styles.panel}>
          <div className={styles.panelHead}>
            <h3 className={styles.panelTitle}>Opportunity tracks</h3>
            <div className={styles.miniSeg} role="group" aria-label="Track scope">
              <button aria-pressed={!allTracks} onClick={() => setAllTracks(false)}>Robotics + AgroMecha</button>
              <button aria-pressed={allTracks} onClick={() => setAllTracks(true)}>All pillars</button>
            </div>
          </div>
          <p className={styles.panelSub}>Ideas per track (an idea can sit on several tracks). Click a bar to explore it.</p>
          <PillarLegend order={allTracks ? pillarOrder : FOCUS_PILLARS} pillars={pillars} />
          <div className={styles.barList}>
            {tracks.map((tr) => (
              <button
                key={tr.id}
                className={styles.barRow}
                style={accent(pillars[tr.pillar]?.color || "#64748b")}
                onClick={() => goExplore({ pillar: allTracks ? "all" : FOCUS_KEY, track: tr.id })}
                title={`${tr.label}: ${nf.format(tr.count || 0)} ideas · avg score ${tr.avg_score_pct}`}
              >
                <span className={styles.barLabel}>{tr.label}</span>
                <span className={styles.barTrack}>
                  <span className={styles.barFill} style={{ display: "block", width: `${((tr.count || 0) / maxTrack) * 100}%` }} />
                </span>
                <span className={styles.barValue}>{nf.format(tr.count || 0)}</span>
              </button>
            ))}
          </div>
        </div>

        <div className={styles.panel}>
          <h3 className={styles.panelTitle}>Feasibility × impact</h3>
          <p className={styles.panelSub}>Robotics + AgroMecha ideas. Darker = more ideas. Click a cell to list them.</p>
          <div className={styles.heat} role="table" aria-label="Feasibility by impact counts">
            <div />
            {LEVELS.map((i) => <div key={i} className={styles.heatAxis} role="columnheader">{i} impact</div>)}
            {LEVELS.map((f) => (
              <div key={f} style={{ display: "contents" }} role="row">
                <div className={styles.heatAxis} role="rowheader" style={{ justifyContent: "flex-end", paddingRight: 6 }}>{f} feas.</div>
                {LEVELS.map((i) => {
                  const n = fi(f, i);
                  const step = n === 0 ? 0 : Math.min(HEAT_RAMP.length - 1, Math.round((Math.sqrt(n) / Math.sqrt(fiMax)) * (HEAT_RAMP.length - 1)));
                  const dark = step >= 5;
                  return (
                    <button
                      key={i}
                      role="cell"
                      className={styles.heatCell}
                      style={{ background: n === 0 ? "#f8fafc" : HEAT_RAMP[step], color: dark ? "#fff" : "#1e293b" }}
                      onClick={() => goExplore({ pillar: FOCUS_KEY, feasibility: f, impact: i, track: "" })}
                      title={`${f} feasibility · ${i} impact: ${nf.format(n)} ideas`}
                    >
                      {nf.format(n)}
                      <small>ideas</small>
                    </button>
                  );
                })}
              </div>
            ))}
          </div>
          <p className={styles.heatNote}>
            <strong>{nf.format(overview.totals.focus_high_high)}</strong> of {nf.format(overview.totals.focus)} focus ideas are rated high on both axes — the shortlist for pilots.
          </p>
        </div>
      </div>

      <div className={styles.panelGridEven}>
        <div className={styles.panel}>
          <h3 className={styles.panelTitle}>Where each pillar plays</h3>
          <p className={styles.panelSub}>Ideas per sector, split by pillar.</p>
          <PillarLegend order={pillarOrder} pillars={pillars} />
          {overview.sectors.map((s) => (
            <div key={s.name} className={styles.stackRow}>
              <span className={styles.barLabel} title={s.name}>{s.name}</span>
              <div className={styles.stack} style={{ width: `${(s.count / sectorMax) * 100}%` }}>
                {pillarOrder.map((pid) => {
                  const n = s.by_pillar[pid] || 0;
                  if (!n) return null;
                  return (
                    <div
                      key={pid}
                      style={{ ...accent(pillars[pid].color), flexGrow: n, flexBasis: 0, cursor: "pointer" }}
                      title={`${s.name} · ${pillars[pid].short}: ${nf.format(n)} ideas`}
                      onClick={() => goExplore({ pillar: pid, sector: s.name, track: "" })}
                    />
                  );
                })}
              </div>
              <span className={styles.barValue}>{nf.format(s.count)}</span>
            </div>
          ))}
        </div>

        <div className={styles.panel}>
          <h3 className={styles.panelTitle}>Freshness of the evidence</h3>
          <p className={styles.panelSub}>Robotics + AgroMecha ideas by the year of their newest supporting paper.</p>
          <div className={styles.chartBox}>
            <ResponsiveContainer width="100%" height="100%" initialDimension={{ width: 520, height: 220 }}>
              <AreaChart data={years} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
                <defs>
                  <linearGradient id="yearsFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#7c3aed" stopOpacity={0.28} />
                    <stop offset="100%" stopColor="#7c3aed" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="#eef2f7" vertical={false} />
                <XAxis dataKey="year" tick={{ fontSize: 11, fill: "#64748b" }} tickLine={false} axisLine={{ stroke: "#e2e8f0" }} minTickGap={16} />
                <YAxis tick={{ fontSize: 11, fill: "#64748b" }} tickLine={false} axisLine={false} width={44} allowDecimals={false} />
                <Tooltip
                  cursor={{ stroke: "#7c3aed", strokeWidth: 1, strokeDasharray: "3 3" }}
                  contentStyle={{ borderRadius: 10, border: "1px solid #e2e8f0", fontSize: 12, boxShadow: "0 8px 24px rgba(15,23,42,0.08)" }}
                  formatter={(v) => [nf.format(Number(v)), "Ideas"]}
                  labelFormatter={(l) => `Newest evidence: ${l}`}
                />
                <Area type="monotone" dataKey="count" stroke="#7c3aed" strokeWidth={2} fill="url(#yearsFill)" activeDot={{ r: 5, stroke: "#fff", strokeWidth: 2 }} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className={styles.panel}>
        <h3 className={styles.panelTitle}><Cpu size={15} style={{ verticalAlign: -2, marginRight: 6 }} />Most-cited technologies in focus ideas</h3>
        <p className={styles.panelSub}>Components named in Robotics + AgroMecha tech stacks. Click to search.</p>
        <div className={styles.techCloud}>
          {overview.top_tech.map((tt) => (
            <button key={tt.name} onClick={() => goExplore({ q: tt.name, pillar: FOCUS_KEY, track: "" })}>
              {tt.name} <span>{nf.format(tt.count)}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

/* ── Flagship suites ───────────────────────────────────────────────── */
function Suites({ suites }: { suites?: Suite[] }) {
  const [open, setOpen] = useState<string | null>(null);
  if (!suites) return <IdeaGridSkeleton n={6} />;
  return (
    <div>
      <div className={styles.sectionHead}>
        <div>
          <h2 className={styles.sectionTitle}><Layers size={18} color="#0284c7" /> Flagship product suites</h2>
          <p className={styles.sectionSub}>Platform-scale ventures that consolidate many related ideas into one company-sized product.</p>
        </div>
      </div>
      <div className={styles.suiteGrid}>
        {suites.map((s) => {
          const isOpen = open === s.id;
          const tierClass = s.tier === "S" ? styles.tierS : s.tier === "A" ? styles.tierA : styles.tierB;
          return (
            <article key={s.id} className={styles.suiteCard}>
              <div className={styles.suiteHead}>
                <div>
                  <div className={styles.suiteName}>{s.short_name}</div>
                  <div className={styles.suiteDomain}>{s.domain_name}</div>
                </div>
                <span className={`${styles.tier} ${tierClass}`} title={`Tier ${s.tier}`}>{s.tier}</span>
              </div>
              <p className={styles.suiteBody}>{s.headline}</p>
              <div className={styles.suiteFacts}>
                <div>Potential<b>{s.commercial_potential}</b></div>
                <div>Feasibility<b>{s.feasibility}</b></div>
                <div>Modules<b>{Array.isArray(s.modules) ? s.modules.length : "—"}</b></div>
              </div>
              {isOpen && (
                <div className={styles.suiteMore}>
                  <div><h5>Problem</h5>{s.problem_statement}</div>
                  <div><h5>Target users</h5>{s.target_users}</div>
                  <div><h5>MVP scope</h5>{s.mvp_scope}</div>
                  <div><h5>Revenue model</h5>{s.revenue_model}</div>
                  <div><h5>Differentiator</h5>{s.differentiator}</div>
                  {s.expansion_path && <div><h5>Expansion path</h5>{s.expansion_path}</div>}
                </div>
              )}
              <button className={styles.linkBtn} onClick={() => setOpen(isOpen ? null : s.id)} aria-expanded={isOpen}>
                {isOpen ? <>Hide details <ChevronUp size={14} /></> : <>Problem, MVP &amp; revenue model <ChevronDown size={14} /></>}
              </button>
            </article>
          );
        })}
      </div>
    </div>
  );
}
