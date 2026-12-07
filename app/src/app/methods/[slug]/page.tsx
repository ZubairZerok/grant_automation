"use client";

import { useEffect, useState, type ReactNode } from "react";
import { useParams, useRouter } from "next/navigation";
import { motion } from "framer-motion";
import {
  AreaChart, Area, BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, CartesianGrid, Legend
} from "recharts";
import {
  ArrowLeft, TrendingUp, TrendingDown, BookOpen, Users,
  Cpu, FlaskConical, Calendar, ExternalLink, Layers, Award,
  Code2, Database, Microscope, Activity, Minus, X
} from "lucide-react";
import { apiFetch, api } from "../../../lib/api";

// ─── Category metadata ───────────────────────────────────────────────────────
const CAT_META: Record<string, { label: string; icon: ReactNode; color: string; bg: string }> = {
  python_lib: { label: "Python Library", icon: <Code2 size={14} />, color: "#3b82f6", bg: "rgba(59,130,246,0.1)" },
  r_package:  { label: "R Package",      icon: <FlaskConical size={14} />, color: "#8b5cf6", bg: "rgba(139,92,246,0.1)" },
  software:   { label: "Software",       icon: <Cpu size={14} />, color: "#0891b2", bg: "rgba(8,145,178,0.1)" },
  gis:        { label: "GIS / Remote Sensing", icon: <Database size={14} />, color: "#0d9488", bg: "rgba(13,148,136,0.1)" },
  method:     { label: "Statistical Method", icon: <Microscope size={14} />, color: "#059669", bg: "rgba(5,150,105,0.1)" },
  ai_ml:      { label: "AI / ML",        icon: <Layers size={14} />, color: "#dc2626", bg: "rgba(220,38,38,0.1)" },
  other:      { label: "Other",          icon: <Activity size={14} />, color: "#64748b", bg: "rgba(100,116,139,0.1)" },
};

const TOPIC_COLORS = [
  "#059669","#3b82f6","#8b5cf6","#f59e0b","#dc2626","#0891b2","#0d9488",
  "#6366f1","#ec4899","#16a34a","#ea580c","#7c3aed",
];

// ─── Curated descriptions for common tools ───────────────────────────────────
const DESCRIPTIONS: Record<string, string> = {
  "Descriptive Statistics": "Foundation of quantitative research: summarizing data through measures of central tendency and dispersion (mean, SD, range, frequency).",
  "Randomized Complete Block Design (RCBD)": "An experimental design that reduces variability by grouping experimental units into blocks, widely used in field trials and agricultural experiments.",
  "Completely Randomized Design (CRD)": "The simplest experimental design where treatments are randomly assigned to experimental units, assuming homogeneous conditions.",
  "Principal Component Analysis (PCA)": "A dimensionality reduction technique that transforms correlated variables into uncorrelated principal components, revealing the most important patterns in data.",
  "Analysis of Variance (ANOVA)": "A statistical method to test whether means of three or more groups are significantly different by analyzing variance partitioning.",
  "Correlation Analysis": "Measures the strength and direction of the linear relationship between two variables, ranging from -1 to +1.",
  "Cluster Analysis": "Unsupervised machine learning technique to group similar observations together based on features or distance metrics.",
  "Logistic Regression": "A regression model for predicting binary or categorical outcomes, commonly used in epidemiology and social sciences.",
  "Multiple Linear Regression": "Extends simple linear regression to model the relationship between multiple predictors and a continuous outcome variable.",
  "Split-Plot Design": "An experimental design with two sizes of experimental units, used when some factors are harder to randomize than others.",
  "Path Coefficient Analysis": "A standardized regression technique that partitions correlations into direct and indirect effects to understand causal pathways.",
  "Microsoft Excel": "The world's most widely used spreadsheet application, used for data entry, basic analysis, and visualization.",
  "SPSS": "IBM's Statistical Package for the Social Sciences — a comprehensive statistics platform widely used in social sciences, health research, and academia.",
  "GraphPad Prism": "Scientific graphing and statistics software designed for biomedical and life science researchers.",
  "Stata": "A powerful statistical computing and data management package widely used in economics, epidemiology, and public health.",
  "SAS": "A leading analytics platform for advanced statistical analysis, data management, and business intelligence.",
  "MSTAT-C": "A specialized statistical package for the analysis of agronomic data, including field experiments and response surface designs.",
  "ggplot2": "The most popular R package for data visualization, based on the Grammar of Graphics framework.",
  "dplyr": "Core R package for data manipulation — filtering, selecting, mutating, and summarizing data frames efficiently.",
  "vegan": "R package for community ecology analysis — ordination, diversity analysis, and ecological metrics.",
  "lme4": "R package for fitting linear and generalized linear mixed-effects models.",
  "Matplotlib": "Python's foundational plotting library, providing MATLAB-like plotting functions.",
  "Pandas": "Python's primary data analysis library — DataFrames, data wrangling, and analysis.",
  "NumPy": "Fundamental Python package for numerical computing with N-dimensional arrays.",
  "scikit-learn": "Python's machine learning library — classification, regression, clustering, and model selection.",
  "Machine Learning": "A subset of AI where models learn patterns from data without explicit programming, enabling predictions and decisions.",
  "Deep Learning": "Neural network-based machine learning using multiple layers to learn hierarchical data representations.",
  "Random Forest": "An ensemble learning method that constructs many decision trees and combines their outputs for robust predictions.",
  "QGIS": "A free, open-source Geographic Information System for viewing, editing, and analyzing geospatial data.",
  "ArcGIS": "ESRI's industry-leading GIS platform for spatial data creation, analysis, and mapping.",
  "Google Earth Engine": "A cloud-based geospatial analysis platform with access to petabytes of satellite imagery.",
};

export default function MethodProfilePage() {
  const params = useParams();
  const router = useRouter();
  const slug = params?.slug as string;

  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Progressive Limits
  const [topicLimit, setTopicLimit] = useState(12);
  const [coUsedLimit, setCoUsedLimit] = useState(10);
  const [paperLimit, setPaperLimit] = useState(10);
  const [instLimit, setInstLimit] = useState(8);

  // Modal States
  const [selectedInst, setSelectedInst] = useState<any>(null);
  const [instPapers, setInstPapers] = useState<any[]>([]);
  const [isInstLoading, setIsInstLoading] = useState(false);

  const openInstitutionModal = (inst: any) => {
    setSelectedInst(inst);
    setIsInstLoading(true);
    api.methodInstitutionPapers(slug, inst.slug)
      .then(setInstPapers)
      .catch(console.error)
      .finally(() => setIsInstLoading(false));
  };

  useEffect(() => {
    if (!slug) return;
    apiFetch(`/api/methods/${slug}`)
      .then(setData)
      .catch((e: any) => {
        setError(e?.message || "Not found");
        setLoading(false);
      })
      .finally(() => setLoading(false));
  }, [slug]);

  if (loading) return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", minHeight: "60vh", gap: "1rem" }}>
      <Activity size={36} color="var(--green-mid)" className="animate-spin" />
      <span style={{ color: "var(--slate)", fontWeight: 600 }}>Loading profile…</span>
    </div>
  );

  if (error || !data) return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", minHeight: "60vh", gap: "1rem" }}>
      <span style={{ fontSize: "2rem" }}>🔍</span>
      <h2 style={{ color: "var(--ink)", fontWeight: 800 }}>Profile Not Found</h2>
      <p style={{ color: "var(--slate)" }}>No method found for &quot;<code>{slug}</code>&quot;</p>
      <button className="btn btn-green" onClick={() => router.push("/methods")}>
        <ArrowLeft size={15} /> Back to Methods
      </button>
    </div>
  );

  const cat = CAT_META[data.category] || CAT_META.other;
  const desc = DESCRIPTIONS[data.name] || null;
  const growth = data.growth_pct || 0;

  // Build topic label from slug
  const topicLabel = (slug: string) =>
    slug ? slug.replace(/_/g, " ").replace(/\b\w/g, (c: string) => c.toUpperCase()) : "—";

  return (
    <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }}
      style={{ display: "flex", flexDirection: "column", gap: "2rem", paddingBottom: "4rem" }}>

      {/* Back nav */}
      <button onClick={() => router.push("/methods")}
        style={{ display: "inline-flex", alignItems: "center", gap: "6px", background: "none", border: "none",
          color: "var(--slate)", cursor: "pointer", fontSize: "0.88rem", fontWeight: 600,
          width: "fit-content", padding: "4px 0", transition: "color 0.2s" }}
        onMouseEnter={e => (e.currentTarget.style.color = "var(--green-dark)")}
        onMouseLeave={e => (e.currentTarget.style.color = "var(--slate)")}>
        <ArrowLeft size={15} /> Back to Methods
      </button>

      {/* ── Hero ─────────────────────────────────────────────────── */}
      <motion.div
        initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}
        style={{
          background: "linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f2922 100%)",
          borderRadius: "24px", padding: "2.5rem 2.5rem 2rem",
          position: "relative", overflow: "hidden",
          boxShadow: "0 20px 60px rgba(0,0,0,0.15)",
        }}>
        {/* decorative background blobs */}
        <div style={{ position: "absolute", top: -60, right: -60, width: 250, height: 250,
          background: `radial-gradient(circle, ${cat.color}20, transparent 70%)`, pointerEvents: "none" }} />
        <div style={{ position: "absolute", bottom: -40, left: -40, width: 200, height: 200,
          background: "radial-gradient(circle, rgba(5,150,105,0.12), transparent 70%)", pointerEvents: "none" }} />

        <div style={{ display: "flex", flexDirection: "column", gap: "1.2rem", position: "relative", zIndex: 2 }}>
          {/* Category badge */}
          <div style={{ display: "inline-flex", alignItems: "center", gap: "6px",
            background: cat.bg, color: cat.color,
            border: `1px solid ${cat.color}40`,
            padding: "5px 14px", borderRadius: "20px", fontSize: "0.78rem",
            fontWeight: 700, width: "fit-content", backdropFilter: "blur(4px)" }}>
            {cat.icon} {cat.label}
          </div>

          {/* Title */}
          <h1 style={{ fontSize: "clamp(1.8rem, 4vw, 2.8rem)", fontWeight: 900,
            color: "#f1f5f9", letterSpacing: "-0.03em", lineHeight: 1.1, margin: 0 }}>
            {data.name}
          </h1>

          {/* Description */}
          {desc && (
            <p style={{ color: "#94a3b8", fontSize: "1rem", maxWidth: "700px", lineHeight: 1.65, margin: 0 }}>
              {desc}
            </p>
          )}

          {/* Key metrics row */}
          <div style={{ display: "flex", flexWrap: "wrap", gap: "1.5rem", marginTop: "0.5rem" }}>
            {/* Usage count */}
            <div style={{ display: "flex", flexDirection: "column", gap: "2px" }}>
              <span style={{ fontSize: "2rem", fontWeight: 900, color: "#f8fafc", letterSpacing: "-0.04em" }}>
                {data.usage_count?.toLocaleString()}
              </span>
              <span style={{ fontSize: "0.72rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                Papers Using This
              </span>
            </div>
            {/* Growth */}
            <div style={{ display: "flex", flexDirection: "column", gap: "2px" }}>
              <span style={{ fontSize: "2rem", fontWeight: 900,
                color: growth > 0 ? "#34d399" : growth < 0 ? "#f87171" : "#94a3b8",
                letterSpacing: "-0.04em", display: "flex", alignItems: "center", gap: "4px" }}>
                {growth > 0 ? <TrendingUp size={22} /> : growth < 0 ? <TrendingDown size={22} /> : <Minus size={22} />}
                {growth > 0 ? "+" : ""}{growth}%
              </span>
              <span style={{ fontSize: "0.72rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                3-Year Growth
              </span>
            </div>
            {/* Year range */}
            {data.first_year && (
              <div style={{ display: "flex", flexDirection: "column", gap: "2px" }}>
                <span style={{ fontSize: "2rem", fontWeight: 900, color: "#f8fafc", letterSpacing: "-0.04em" }}>
                  {data.first_year}–{data.last_year}
                </span>
                <span style={{ fontSize: "0.72rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                  Years Active
                </span>
              </div>
            )}
          </div>
        </div>
      </motion.div>

      {/* ── Main Grid ────────────────────────────────────────────── */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1.5rem" }}>

        {/* Usage Trend Chart */}
        <motion.div className="glass" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
          style={{ padding: "1.5rem", gridColumn: "1 / -1" }}>
          <div className="section-header" style={{ marginBottom: "1rem" }}>
            <h3 style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <TrendingUp size={18} color="var(--green-mid)" /> Usage Trend Over Time
            </h3>
            <span className="badge badge-gray">{data.first_year}–{data.last_year}</span>
          </div>
          {data.yearly_usage?.length > 0 ? (
            <ResponsiveContainer width="100%" height={220} initialDimension={{ width: 600, height: 260 }}>
              <AreaChart data={data.yearly_usage} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="methodGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={cat.color} stopOpacity={0.3} />
                    <stop offset="95%" stopColor={cat.color} stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.05)" />
                <XAxis dataKey="year" tick={{ fontSize: 11, fill: "var(--slate)" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "var(--slate)" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ borderRadius: 10, border: "none", boxShadow: "0 8px 24px rgba(0,0,0,0.12)", fontSize: "0.85rem" }}
                  formatter={(val: any) => [val, "Papers"]} />
                <Area type="monotone" dataKey="count" stroke={cat.color} fill="url(#methodGrad)" strokeWidth={2.5} dot={false} />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div className="empty-state" style={{ height: 180 }}><p>No yearly data available</p></div>
          )}
        </motion.div>

        {/* Topic Distribution */}
        <motion.div className="glass" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }}
          style={{ padding: "1.5rem" }}>
          <div className="section-header" style={{ marginBottom: "1rem" }}>
            <h3 style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <BookOpen size={18} color="var(--green-mid)" /> Top Research Topics
            </h3>
          </div>
          {data.top_topics?.length > 0 ? (
            <div style={{ display: "flex", flexDirection: "column", gap: "0" }}>
              {data.top_topics.slice(0, topicLimit).map((t: any, i: number) => {
                const maxCount = data.top_topics[0].count;
                const pct = Math.round((t.count / maxCount) * 100);
                return (
                  <div key={t.topic_slug}
                    onClick={() => router.push(`/topics/${t.topic_slug}`)}
                    onMouseEnter={e => { (e.currentTarget as HTMLElement).style.background = "var(--green-light)"; }}
                    onMouseLeave={e => { (e.currentTarget as HTMLElement).style.background = "transparent"; }}
                    style={{ cursor: "pointer", borderRadius: "8px", padding: "8px 10px",
                      transition: "background 0.15s", borderBottom: "1px solid var(--glass-border)" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "4px" }}>
                      <span style={{ fontSize: "0.82rem", fontWeight: 600, color: "var(--ink)",
                        overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", flex: 1, marginRight: "8px" }}>
                        {topicLabel(t.topic_slug)}
                      </span>
                      <span style={{ fontSize: "0.78rem", fontWeight: 800, color: TOPIC_COLORS[i % TOPIC_COLORS.length], flexShrink: 0 }}>
                        {t.count}
                      </span>
                    </div>
                    <div style={{ height: 4, background: "var(--slate-light)", borderRadius: 2, overflow: "hidden" }}>
                      <div style={{ height: "100%", width: `${pct}%`,
                        background: TOPIC_COLORS[i % TOPIC_COLORS.length], borderRadius: 2,
                        transition: "width 0.6s ease" }} />
                    </div>
                  </div>
                );
              })}
              {data.top_topics.length > topicLimit && (
                <button onClick={() => setTopicLimit(prev => prev + 12)} className="btn btn-ghost" style={{ marginTop: "1rem", fontSize: "0.8rem", padding: "6px" }}>
                  Show More ({data.top_topics.length - topicLimit} left)
                </button>
              )}
            </div>
          ) : (
            <div className="empty-state" style={{ height: 180 }}><p>No topic data available</p></div>
          )}
        </motion.div>

        {/* Co-used methods & tools */}
        <motion.div className="glass" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.18 }}
          style={{ padding: "1.5rem" }}>
          <div className="section-header" style={{ marginBottom: "1rem" }}>
            <h3 style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <Layers size={18} color="var(--green-mid)" /> Used Alongside
            </h3>
          </div>
          {(data.co_tools?.length > 0 || data.co_used?.length > 0) ? (
            <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
              {[...(data.co_tools || []), ...(data.co_used || [])].slice(0, coUsedLimit).map((m: any, i: number) => {
                const mcat = CAT_META[m.category] || CAT_META.other;
                return (
                  <div key={`${m.name}-${i}`}
                    onClick={() => router.push(`/methods/${m.slug}`)}
                    style={{ display: "flex", alignItems: "center", justifyContent: "space-between",
                      padding: "8px 12px", borderRadius: "10px", cursor: "pointer",
                      background: "rgba(241,245,249,0.5)", transition: "all 0.15s",
                      border: "1px solid transparent" }}
                    onMouseEnter={e => { (e.currentTarget as HTMLElement).style.background = mcat.bg;
                      (e.currentTarget as HTMLElement).style.borderColor = `${mcat.color}40`; }}
                    onMouseLeave={e => { (e.currentTarget as HTMLElement).style.background = "rgba(241,245,249,0.5)";
                      (e.currentTarget as HTMLElement).style.borderColor = "transparent"; }}>
                    <div style={{ display: "flex", alignItems: "center", gap: "8px", flex: 1, minWidth: 0 }}>
                      <span style={{ color: mcat.color, flexShrink: 0 }}>{mcat.icon}</span>
                      <span style={{ fontSize: "0.84rem", fontWeight: 600, color: "var(--ink)",
                        overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                        {m.name}
                      </span>
                    </div>
                    <span style={{ fontSize: "0.75rem", fontWeight: 700, color: mcat.color,
                      background: mcat.bg, padding: "2px 8px", borderRadius: "10px", flexShrink: 0 }}>
                      {m.count}×
                    </span>
                  </div>
                );
              })}
              {([...(data.co_tools || []), ...(data.co_used || [])].length > coUsedLimit) && (
                <button onClick={() => setCoUsedLimit(prev => prev + 10)} className="btn btn-ghost" style={{ marginTop: "0.5rem", fontSize: "0.8rem", padding: "6px" }}>
                  Show More
                </button>
              )}
            </div>
          ) : (
            <div className="empty-state" style={{ height: 180 }}><p>No co-usage data</p></div>
          )}
        </motion.div>

      </div>

      {/* ── Top Papers ────────────────────────────────────────────── */}
      <motion.div className="glass" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.22 }}
        style={{ padding: "1.5rem" }}>
        <div className="section-header" style={{ marginBottom: "1rem" }}>
          <h3 style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <Award size={18} color="var(--green-mid)" /> Top Cited Papers Using This Method
          </h3>
          <span className="badge badge-gray">by citations</span>
        </div>
        {data.top_papers?.length > 0 ? (
          <div style={{ display: "flex", flexDirection: "column", gap: "0" }}>
            {data.top_papers.slice(0, paperLimit).map((p: any, i: number) => (
              <motion.div key={p.id || i}
                initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.25 + (i%10) * 0.04 }}
                onClick={() => p.doi && window.open(`https://doi.org/${p.doi}`, "_blank")}
                style={{ display: "flex", alignItems: "flex-start", gap: "14px",
                  padding: "1rem", borderBottom: "1px solid var(--glass-border)",
                  cursor: p.doi ? "pointer" : "default", transition: "background 0.15s", borderRadius: "8px" }}
                onMouseEnter={e => p.doi && ((e.currentTarget as HTMLElement).style.background = "var(--green-light)")}
                onMouseLeave={e => ((e.currentTarget as HTMLElement).style.background = "transparent")}>
                <div style={{ width: 32, height: 32, borderRadius: 8, background: i < 3 ? "var(--ink)" : "var(--slate-light)",
                  color: i < 3 ? "white" : "var(--slate-dark)", display: "flex", alignItems: "center",
                  justifyContent: "center", fontSize: "0.78rem", fontWeight: 800, flexShrink: 0 }}>
                  {i + 1}
                </div>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontSize: "0.88rem", fontWeight: 600, color: "var(--ink)", lineHeight: 1.4,
                    marginBottom: "4px", display: "-webkit-box", WebkitLineClamp: 2,
                    WebkitBoxOrient: "vertical" as const, overflow: "hidden" }}>
                    {p.title}
                  </div>
                  <div style={{ display: "flex", gap: "10px", flexWrap: "wrap", alignItems: "center" }}>
                    <span style={{ fontSize: "0.75rem", color: "var(--slate)" }}>{p.year}</span>
                    {p.journal && (
                      <span style={{ fontSize: "0.75rem", color: "var(--slate)", fontStyle: "italic",
                        overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", maxWidth: "200px" }}>
                        {p.journal}
                      </span>
                    )}
                    <span style={{ fontSize: "0.78rem", fontWeight: 800, color: "var(--green-mid)" }}>
                      {p.citations?.toLocaleString()} citations
                    </span>
                    {p.topic_slug && (
                      <span className="chip" onClick={e => { e.stopPropagation(); router.push(`/topics/${p.topic_slug}`); }}
                        style={{ cursor: "pointer" }}>
                        {p.topic_slug.replace(/_/g, " ")}
                      </span>
                    )}
                    {p.doi && (
                      <span style={{ display: "flex", alignItems: "center", gap: "3px",
                        fontSize: "0.72rem", color: "var(--slate)", marginLeft: "auto" }}>
                        <ExternalLink size={11} /> DOI
                      </span>
                    )}
                  </div>
                </div>
              </motion.div>
            ))}
            {data.top_papers.length > paperLimit && (
              <button onClick={() => setPaperLimit(prev => prev + 10)} className="btn btn-ghost" style={{ marginTop: "1rem", alignSelf: "center", padding: "8px 24px" }}>
                Show More Papers ({data.top_papers.length - paperLimit} left)
              </button>
            )}
          </div>
        ) : (
          <div className="empty-state"><p>No paper data available</p></div>
        )}
      </motion.div>

      {/* ── Institutions ────────────────────────────────────────────── */}
      {data.top_institutions?.length > 0 && (
        <motion.div className="glass" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.28 }}
          style={{ padding: "1.5rem" }}>
          <div className="section-header" style={{ marginBottom: "1rem" }}>
            <h3 style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <Users size={18} color="var(--green-mid)" /> Top Institutions Using This
            </h3>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))", gap: "10px" }}>
            {data.top_institutions.slice(0, instLimit).map((inst: any, i: number) => (
              <div key={inst.slug}
                onClick={() => openInstitutionModal(inst)}
                style={{ padding: "12px 16px", borderRadius: "12px", background: "rgba(241,245,249,0.5)",
                  border: "1px solid var(--glass-border)", cursor: "pointer", transition: "all 0.2s",
                  display: "flex", alignItems: "center", justifyContent: "space-between" }}
                onMouseEnter={e => { (e.currentTarget as HTMLElement).style.background = "var(--green-light)";
                  (e.currentTarget as HTMLElement).style.borderColor = "rgba(5,150,105,0.3)"; }}
                onMouseLeave={e => { (e.currentTarget as HTMLElement).style.background = "rgba(241,245,249,0.5)";
                  (e.currentTarget as HTMLElement).style.borderColor = "var(--glass-border)"; }}>
                <div style={{ fontSize: "0.84rem", fontWeight: 600, color: "var(--ink)",
                  overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", flex: 1, marginRight: "8px" }}>
                  {inst.inst_name}
                </div>
                <span style={{ fontSize: "0.78rem", fontWeight: 800, color: "var(--green-dark)",
                  background: "var(--green-light)", padding: "2px 8px", borderRadius: "10px", flexShrink: 0 }}>
                  {inst.count}×
                </span>
              </div>
            ))}
          </div>
          {data.top_institutions.length > instLimit && (
            <button onClick={() => setInstLimit(prev => prev + 12)} className="btn btn-ghost" style={{ marginTop: "1rem", width: "100%", padding: "8px" }}>
              Show More Institutions ({data.top_institutions.length - instLimit} left)
            </button>
          )}
        </motion.div>
      )}

      {/* ── Institution Papers Modal ────────────────────────────────────────────── */}
      {selectedInst && (
        <div style={{
          position: "fixed", top: 0, left: 0, width: "100vw", height: "100vh",
          background: "rgba(15, 23, 42, 0.4)", backdropFilter: "blur(4px)",
          zIndex: 9999, display: "flex", alignItems: "center", justifyContent: "center",
          padding: "1rem"
        }} onClick={() => setSelectedInst(null)}>
          <motion.div 
            initial={{ opacity: 0, scale: 0.95, y: 20 }} animate={{ opacity: 1, scale: 1, y: 0 }}
            onClick={(e) => e.stopPropagation()}
            style={{
              background: "white", borderRadius: "24px", width: "100%", maxWidth: "800px",
              maxHeight: "90vh", display: "flex", flexDirection: "column",
              boxShadow: "0 25px 50px -12px rgba(0, 0, 0, 0.25)"
            }}
          >
            {/* Modal Header */}
            <div style={{ padding: "1.5rem 2rem", borderBottom: "1px solid var(--glass-border)", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <div>
                <h3 style={{ fontSize: "1.2rem", fontWeight: 800, color: "var(--ink)", marginBottom: "4px" }}>
                  {selectedInst.inst_name}
                </h3>
                <p style={{ fontSize: "0.85rem", color: "var(--slate)", margin: 0 }}>
                  Research showing how they used <strong>{data.name}</strong>
                </p>
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
                <button className="btn btn-green" style={{ display: "flex", alignItems: "center", gap: "6px", padding: "6px 14px", fontSize: "0.85rem" }} onClick={() => router.push(`/institutions/${selectedInst.slug}`)}>
                  View Full Profile <ExternalLink size={14} />
                </button>
                <button onClick={() => setSelectedInst(null)} style={{ background: "transparent", border: "none", cursor: "pointer", color: "var(--slate)" }}>
                  <X size={20} />
                </button>
              </div>
            </div>

            {/* Modal Body */}
            <div className="scroll-y" style={{ padding: "0 2rem 2rem 2rem", flex: 1, overflowY: "auto" }}>
              {isInstLoading ? (
                <div style={{ display: "flex", justifyContent: "center", padding: "3rem 0" }}>
                  <Activity size={24} color="var(--green-mid)" className="animate-spin" />
                </div>
              ) : (
                <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem", marginTop: "1.5rem" }}>
                  {instPapers.map((paper: any) => (
                    <div key={paper.id} style={{ display: "flex", flexDirection: "column", gap: "8px", paddingBottom: "1.5rem", borderBottom: "1px solid var(--glass-border)" }}>
                      <h4 style={{ fontSize: "0.95rem", fontWeight: 700, color: "var(--green-dark)", lineHeight: 1.4, cursor: "pointer" }} onClick={() => router.push(`/papers/${encodeURIComponent(paper.id)}`)}>
                        {paper.title}
                      </h4>
                      <div style={{ display: "flex", alignItems: "center", gap: "12px", fontSize: "0.75rem", color: "var(--slate)" }}>
                        <span><BookOpen size={12} style={{ display: "inline", verticalAlign: "middle", marginRight: 4 }} /> {paper.year}</span>
                        <span><Award size={12} style={{ display: "inline", verticalAlign: "middle", marginRight: 4 }} /> {paper.citations} citations</span>
                        {paper.topic_slug && <span style={{ textTransform: "capitalize" }}><Layers size={12} style={{ display: "inline", verticalAlign: "middle", marginRight: 4 }} /> {paper.topic_slug.replace(/_/g, ' ')}</span>}
                      </div>
                      <p style={{ fontSize: "0.85rem", color: "var(--ink)", lineHeight: 1.6, marginTop: "4px" }}>
                        {paper.summary || "No summary available."}
                      </p>
                    </div>
                  ))}
                  {instPapers.length === 0 && !isInstLoading && (
                    <div style={{ textAlign: "center", color: "var(--slate)", padding: "2rem" }}>No papers found.</div>
                  )}
                </div>
              )}
            </div>
          </motion.div>
        </div>
      )}

    </motion.div>
  );
}
