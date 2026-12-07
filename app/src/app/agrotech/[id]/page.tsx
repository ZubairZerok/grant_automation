"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft, Wrench, Layers, Users2, Wallet, Building2, Cpu, BookOpen, Quote, Calendar, ExternalLink,
  GraduationCap, Sparkles, AlertTriangle, Gauge, Tag, MapPin,
} from "lucide-react";
import { api, ApiError } from "@/lib/api";
import styles from "../agrotech.module.css";
import {
  PILLAR_FALLBACK, PillarIcon, ScoreRing, accent, ideaTitle, nf,
  type IdeaCard, type Pillar, type PillarId,
} from "../shared";

interface IdeaDetail extends Omit<IdeaCard, "tech_chips"> {
  tech_stack: string;
  topics: string[];
  tech_components: string[];
  score_breakdown: Record<"feasibility" | "impact" | "evidence" | "tech_readiness" | "flagship_fit" | "total" | "max" | "percent", number>;
  pillar_info: Pillar;
  track_info: { id: string; label: string; pillar: PillarId }[];
  papers: { id: string; title: string; year: number | null; citations: number | null; journal: string | null; doi: string | null; summary: string | null }[];
  researchers: { id: number; name: string; total_papers: number; total_citations: number; h_index: number | null; is_bau_faculty: number }[];
  institutions: { slug: string; name: string; papers: number }[];
  similar: IdeaCard[];
  suite: { short_name?: string; name?: string; headline?: string; tier?: string } | null;
}

const BREAKDOWN: { key: keyof IdeaDetail["score_breakdown"]; label: string; max: number; hint: string }[] = [
  { key: "feasibility", label: "Feasibility", max: 30, hint: "How buildable it is with local skills and supply chains" },
  { key: "impact", label: "Impact", max: 36, hint: "Size of the farmer / market problem it solves" },
  { key: "evidence", label: "Evidence", max: 10, hint: "Citations of the strongest supporting paper" },
  { key: "tech_readiness", label: "Tech readiness", max: 4, hint: "A concrete technology stack is specified" },
  { key: "flagship_fit", label: "Flagship fit", max: 3, hint: "Belongs to a platform-scale flagship suite" },
];

const initials = (name: string) => name.split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();

export default function AgroTechIdeaPage() {
  const { id } = useParams<{ id: string }>();
  const [state, setState] = useState<{ id: string; data?: IdeaDetail; error?: string; notFound?: boolean } | null>(null);

  useEffect(() => {
    let alive = true;
    api
      .agrotechIdea(id)
      .then((data: IdeaDetail) => alive && setState({ id, data }))
      .catch((e: Error) => alive && setState({ id, error: e.message, notFound: e instanceof ApiError && (e.status === 404 || e.status === 422) }));
    return () => {
      alive = false;
    };
  }, [id]);

  const loading = state?.id !== id;
  const d = loading ? undefined : state?.data;

  if (!loading && !d) {
    return (
      <div>
        <Link href="/agrotech" className={styles.backLink}><ArrowLeft size={15} /> Back to AgroTech Lab</Link>
        <div className={styles.errorBox} role="alert">
          <AlertTriangle size={18} />
          <div>
            <strong>{state?.notFound ? "This idea doesn't exist in the AgroTech catalogue." : "Could not load this idea."}</strong>
            {!state?.notFound && <div style={{ marginTop: 4 }}>{state?.error}</div>}
          </div>
        </div>
      </div>
    );
  }

  if (!d) {
    return (
      <div aria-busy="true">
        <Link href="/agrotech" className={styles.backLink}><ArrowLeft size={15} /> Back to AgroTech Lab</Link>
        <div className="skeleton" style={{ height: 220, borderRadius: 22 }} />
        <div className={styles.detailGrid} style={{ marginTop: "1rem" }}>
          <div className="skeleton" style={{ height: 420, borderRadius: 16 }} />
          <div className="skeleton" style={{ height: 420, borderRadius: 16 }} />
        </div>
      </div>
    );
  }

  const pillar = d.pillar_info || PILLAR_FALLBACK[d.pillar];
  const sb = d.score_breakdown;

  return (
    <div style={{ ...accent(pillar.color), display: "flex", flexDirection: "column", gap: "1rem" }}>
      <Link href="/agrotech" className={styles.backLink} style={{ marginBottom: 0 }}><ArrowLeft size={15} /> Back to AgroTech Lab</Link>

      <section className={styles.detailHero}>
        <div>
          <div className={styles.detailTags}>
            <Link href={`/agrotech?pillar=${pillar.id}`} className={`${styles.darkTag} ${styles.darkTagAccent}`}>
              <PillarIcon icon={pillar.icon} size={12} /> {pillar.label}
            </Link>
            {d.track_info.map((t) => (
              <Link key={t.id} href={`/agrotech?pillar=all&track=${t.id}`} className={styles.darkTag}>{t.label}</Link>
            ))}
            {d.is_hardware && <span className={styles.darkTag}><Wrench size={11} /> Hardware</span>}
          </div>
          <h1>{ideaTitle(d.idea)}</h1>
          <p>{d.idea}</p>
          <div className={styles.detailTags} style={{ marginTop: "1rem" }}>
            <span className={styles.darkTag}><Tag size={11} /> {d.category}</span>
            <span className={styles.darkTag}><MapPin size={11} /> {d.sector}</span>
            {d.raw_type && <span className={styles.darkTag}>{d.raw_type}</span>}
          </div>
        </div>
        <div className={styles.detailScore}>
          <ScoreRing pct={sb.percent} color={pillar.color} size={112} stroke={9} label="OF 100" />
          <div className={styles.detailScoreCaption}>Venture score · {sb.total}/{sb.max} pts</div>
          <div className={styles.detailScoreCaption} style={{ color: "#cbd5e1" }}>
            {d.feasibility} feasibility · {d.impact} impact
          </div>
        </div>
      </section>

      <div className={styles.detailGrid}>
        <div className={styles.detailCol}>
          <section className={styles.panel}>
            <h2 className={styles.panelTitle}>Business model</h2>
            <p className={styles.panelSub}>Who pays, and how the venture earns.</p>
            <div className={styles.factGrid}>
              <div className={styles.fact}>
                <h5><Users2 size={13} /> Target customers</h5>
                <p>{d.target_customers || "Not specified"}</p>
              </div>
              <div className={styles.fact}>
                <h5><Wallet size={13} /> Revenue model</h5>
                <p>{d.revenue_model || "Not specified"}</p>
              </div>
            </div>
          </section>

          {d.tech_components.length > 0 && (
            <section className={styles.panel}>
              <h2 className={styles.panelTitle}><Cpu size={15} style={{ verticalAlign: -2, marginRight: 6 }} />Technology stack</h2>
              <p className={styles.panelSub}>Components to build or source.</p>
              <div className={styles.techCloud}>
                {d.tech_components.map((c) => (
                  <Link key={c} href={`/agrotech?pillar=all&q=${encodeURIComponent(c)}`} className={styles.techChip} style={{ maxWidth: "none", fontSize: "0.78rem", padding: "5px 10px", textDecoration: "none" }}>
                    {c}
                  </Link>
                ))}
              </div>
            </section>
          )}

          <section className={styles.panel}>
            <h2 className={styles.panelTitle}><Gauge size={15} style={{ verticalAlign: -2, marginRight: 6 }} />Why it scores {sb.percent}</h2>
            <p className={styles.panelSub}>Transparent scoring — every point traces to the catalogue.</p>
            <div className={styles.breakdown}>
              {BREAKDOWN.map((b) => {
                const v = sb[b.key] ?? 0;
                return (
                  <div key={b.key} className={styles.breakRow} title={b.hint}>
                    <span>{b.label}</span>
                    <span className={styles.breakTrack}><span className={styles.breakFill} style={{ display: "block", width: `${(v / b.max) * 100}%` }} /></span>
                    <b>{v}/{b.max}</b>
                  </div>
                );
              })}
            </div>
          </section>

          <section className={styles.panel}>
            <h2 className={styles.panelTitle}><BookOpen size={15} style={{ verticalAlign: -2, marginRight: 6 }} />Research evidence</h2>
            <p className={styles.panelSub}>{d.papers.length} paper{d.papers.length === 1 ? "" : "s"} this idea was derived from.</p>
            {d.papers.map((p) => (
              <Link key={p.id} href={`/papers/${encodeURIComponent(p.id)}`} className={styles.paperItem}>
                <div className={styles.paperTitle}>{p.title}</div>
                <div className={styles.paperMeta}>
                  {p.journal && <span>{p.journal}</span>}
                  {p.year && <span><Calendar size={11} /> {p.year}</span>}
                  <span><Quote size={11} /> {nf.format(p.citations || 0)} citation{p.citations === 1 ? "" : "s"}</span>
                </div>
                {p.summary && <p className={styles.paperSummary}>{p.summary.length > 320 ? p.summary.slice(0, 317) + "…" : p.summary}</p>}
              </Link>
            ))}
            {d.papers[0]?.doi && (
              <a href={d.papers[0].doi} target="_blank" rel="noopener noreferrer" className={styles.linkBtn} style={{ marginTop: 10 }}>
                Open primary paper DOI <ExternalLink size={12} />
              </a>
            )}
          </section>
        </div>

        <div className={styles.detailCol}>
          {d.suite && (
            <section className={styles.panel} style={{ background: "linear-gradient(180deg,#f0fdf4,#fff)" }}>
              <h2 className={styles.panelTitle}><Layers size={15} style={{ verticalAlign: -2, marginRight: 6 }} />Part of a flagship suite</h2>
              <p style={{ fontWeight: 800, color: "var(--ink)", marginTop: 6 }}>{d.suite.short_name || d.suite.name}</p>
              {d.suite.headline && <p style={{ fontSize: "0.82rem", marginTop: 4 }}>{d.suite.headline}</p>}
              <Link href="/agrotech?view=suites" className={styles.linkBtn} style={{ marginTop: 8 }}>See all suites →</Link>
            </section>
          )}

          <section className={styles.panel}>
            <h2 className={styles.panelTitle}><GraduationCap size={15} style={{ verticalAlign: -2, marginRight: 6 }} />Researchers to partner with</h2>
            <p className={styles.panelSub}>Authors of the evidence papers.</p>
            {d.researchers.length === 0 && <p style={{ fontSize: "0.82rem" }}>No linked researchers.</p>}
            {d.researchers.slice(0, 8).map((r) => (
              <Link key={r.id} href={`/scholars/${r.id}`} className={styles.personRow}>
                <span className={styles.avatar}>{initials(r.name)}</span>
                <span style={{ minWidth: 0 }}>
                  <div className={styles.personName}>{r.name}</div>
                  <div className={styles.personMeta}>
                    {nf.format(r.total_papers)} paper{r.total_papers === 1 ? "" : "s"} · {nf.format(r.total_citations)} citation{r.total_citations === 1 ? "" : "s"}{r.h_index ? ` · h-index ${r.h_index}` : ""}
                  </div>
                </span>
              </Link>
            ))}
          </section>

          {d.institutions.length > 0 && (
            <section className={styles.panel}>
              <h2 className={styles.panelTitle}><Building2 size={15} style={{ verticalAlign: -2, marginRight: 6 }} />Institutions</h2>
              <p className={styles.panelSub}>Where the underlying research was done.</p>
              {d.institutions.map((inst) => (
                <Link key={inst.slug} href={`/institutions/${inst.slug}`} className={styles.personRow}>
                  <span className={styles.avatar} style={{ background: "linear-gradient(135deg,#10b981,#065f46)" }}>{initials(inst.name)}</span>
                  <span>
                    <div className={styles.personName}>{inst.name}</div>
                    <div className={styles.personMeta}>{inst.papers} supporting paper{inst.papers === 1 ? "" : "s"}</div>
                  </span>
                </Link>
              ))}
            </section>
          )}

          {d.similar.length > 0 && (
            <section className={styles.panel}>
              <h2 className={styles.panelTitle}><Sparkles size={15} style={{ verticalAlign: -2, marginRight: 6 }} />Similar ideas</h2>
              <p className={styles.panelSub}>Overlapping product, customers or technology.</p>
              <div className={styles.similarList}>
                {d.similar.map((s) => {
                  const sp = PILLAR_FALLBACK[s.pillar] || pillar;
                  return (
                    <Link key={s.id} href={`/agrotech/${s.id}`} className={styles.similarItem} style={accent(sp.color)}>
                      <span style={{ minWidth: 0, flex: 1 }}>
                        <div className={styles.similarTitle}>{ideaTitle(s.idea)}</div>
                        <div className={styles.similarMeta}>{sp.short} · score {s.score_pct} · {s.feasibility} feas.</div>
                      </span>
                      {typeof s.similarity === "number" && <span className={styles.simPct} title="Text similarity">{Math.round(s.similarity)}% match</span>}
                    </Link>
                  );
                })}
              </div>
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
