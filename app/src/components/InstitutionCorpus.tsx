"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Search, Quote, Calendar } from "lucide-react";
import { api } from "@/lib/api";
import Pagination from "./Pagination";

const PAGE = 25;
const SORTS = [
  { id: "citations", label: "Most cited" },
  { id: "newest", label: "Newest" },
  { id: "oldest", label: "Oldest" },
  { id: "title", label: "Title A–Z" },
];

interface Paper { id: string; title: string; year: number | null; citations: number | null; journal: string | null; summary: string | null; authors: string | null }

/** Server-paginated research corpus (an institution can have 20k+ papers). */
export default function InstitutionCorpus({ slug, total }: { slug: string; total: number }) {
  const router = useRouter();
  const [qInput, setQInput] = useState("");
  const [q, setQ] = useState("");
  const [sort, setSort] = useState("citations");
  const [page, setPage] = useState(1);
  const key = `${slug}|${q}|${sort}|${page}`;
  const [res, setRes] = useState<{ key: string; total: number; results: Paper[]; error?: string } | null>(null);

  useEffect(() => {
    const t = setTimeout(() => { if (qInput.trim() !== q) { setQ(qInput.trim()); setPage(1); } }, 350);
    return () => clearTimeout(t);
  }, [qInput, q]);

  useEffect(() => {
    let alive = true;
    api.institutionPapers(slug, { q, sort, limit: PAGE, offset: (page - 1) * PAGE })
      .then((d) => alive && setRes({ key, total: d.total, results: d.results }))
      .catch((e: Error) => alive && setRes({ key, total: 0, results: [], error: e.message }));
    return () => { alive = false; };
  }, [slug, q, sort, page, key]);

  const loading = res?.key !== key;
  const shownTotal = res?.total ?? total;

  return (
    <div>
      <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginBottom: "1rem" }}>
        <label className="search-bar" style={{ flex: "1 1 260px", maxWidth: "none", padding: "0.55rem 1rem" }}>
          <Search size={15} color="var(--slate)" />
          <input value={qInput} onChange={(e) => setQInput(e.target.value)} placeholder="Filter this institution's papers by title…" aria-label="Filter papers" />
        </label>
        <select value={sort} onChange={(e) => { setSort(e.target.value); setPage(1); }} aria-label="Sort papers"
          style={{ padding: "0 12px", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", background: "var(--surface)", fontSize: "0.85rem", fontWeight: 600 }}>
          {SORTS.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
        </select>
      </div>
      <div style={{ fontSize: "0.8rem", color: "var(--slate)", marginBottom: 8 }}>
        {shownTotal.toLocaleString()} paper{shownTotal === 1 ? "" : "s"}{q && ` matching “${q}”`}{loading && " · loading…"}
      </div>
      {res?.error && <div style={{ color: "var(--danger)", fontSize: "0.85rem" }}>Could not load papers: {res.error}</div>}
      <div style={{ display: "flex", flexDirection: "column", gap: 8, opacity: loading && res ? 0.55 : 1, transition: "opacity .2s" }}>
        {!res && Array.from({ length: 6 }).map((_, i) => <div key={i} className="skeleton" style={{ height: 64, borderRadius: 10 }} />)}
        {res?.results.map((p) => (
          <button key={p.id} className="paper-card" onClick={() => router.push(`/papers/${encodeURIComponent(p.id)}`)}
            style={{ textAlign: "left", padding: "0.9rem 1.1rem", width: "100%", font: "inherit" }}>
            <div style={{ fontWeight: 700, color: "var(--green-dark)", fontSize: "0.92rem", lineHeight: 1.4 }}>{p.title}</div>
            <div style={{ display: "flex", gap: 14, flexWrap: "wrap", fontSize: "0.76rem", color: "var(--slate)", marginTop: 4, alignItems: "center" }}>
              {p.authors && <span style={{ maxWidth: 420, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{p.authors}</span>}
              {p.journal && <span>{p.journal}</span>}
              {p.year && <span style={{ display: "inline-flex", gap: 4, alignItems: "center" }}><Calendar size={11} />{p.year}</span>}
              <span style={{ display: "inline-flex", gap: 4, alignItems: "center" }}><Quote size={11} />{(p.citations || 0).toLocaleString()}</span>
            </div>
          </button>
        ))}
        {res && !res.error && res.results.length === 0 && <div className="empty-state">No papers match this filter.</div>}
      </div>
      <div style={{ marginTop: "1rem" }}>
        <Pagination currentPage={page} totalPages={Math.max(1, Math.ceil(shownTotal / PAGE))} onPageChange={setPage} disabled={loading} />
      </div>
    </div>
  );
}
