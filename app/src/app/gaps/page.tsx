"use client";

import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { BookOpen, Award, Sparkles, Target, ArrowRight, Activity, Zap, Filter, X } from "lucide-react";
import { api } from "@/lib/api";
import { useRouter } from "next/navigation";

const GROUP_COLORS: Record<string, string> = {
  aqua: "#00d4ff", A: "#4caf6d", B: "#f59e0b", C: "#ec4899",
  D: "#8b5cf6", E: "#14b8a6", F: "#f43f5e", G: "#3b82f6",
  H: "#84cc16", I: "#eab308",
};
const GROUP_LABELS: Record<string, string> = {
  aqua: "Aquaculture & Fisheries",
  A: "Economics & Social Sciences",
  B: "Agri-Engineering & Environment",
  C: "Livestock (Core)",
  D: "Livestock (General)",
  E: "Food Engineering",
  F: "Food Safety Management",
  G: "Bioinformatics Engineering",
  H: "Veterinary & Microbiology",
  I: "Plant & Environmental Sciences",
};


export default function GapsPage() {
  const router = useRouter();
  const closeButtonRef = useRef<HTMLButtonElement | null>(null);
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [activeGroup, setActiveGroup] = useState("");
  const [gapSort, setGapSort] = useState("citations");
  const [gapDir, setGapDir] = useState("desc");
  const [gapTopic, setGapTopic] = useState("");
  const [selectedPaper, setSelectedPaper] = useState<any>(null);

  useEffect(() => {
    setLoading(true);
    api.gaps({
      group: activeGroup,
      topic: gapTopic,
      sort: gapSort,
      dir: gapDir,
      limit: 24,
      offset: 0,
    }).then(setData).finally(() => setLoading(false));
  }, [activeGroup, gapSort, gapDir, gapTopic]);

  useEffect(() => {
    if (!selectedPaper) return;
    closeButtonRef.current?.focus();
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") setSelectedPaper(null);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [selectedPaper]);

  const groups = (data?.filters?.groups || []).map((groupRow: any) => groupRow.group_code).filter(Boolean);
  const topics = data?.filters?.topics || [];
  const totalGapsMetric = data?.summary?.total_gaps_on_page || 0;
  const highImpactGapsCount = data?.summary?.high_impact_papers || 0;
  const topDomain = GROUP_LABELS[data?.summary?.top_domain] || "None";

  // Stagger animation container
  const containerVariants = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  };

  const itemVariants = {
    hidden: { y: 20, opacity: 0 },
    show: { y: 0, opacity: 1, transition: { type: "spring" as const, stiffness: 100 } }
  };

  return (
    <motion.div 
      className="fade-in" 
      initial="hidden" 
      animate="show" 
      variants={containerVariants}
      style={{ display: "flex", flexDirection: "column", gap: "2rem" }}
    >
      {/* Header */}
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "1.5rem" }}>
        <div>
          <h1 style={{ fontSize: "2.5rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem", display: "flex", alignItems: "center", gap: "10px" }}>
            Research Gaps Hub <Sparkles color="var(--green-mid)" size={28} />
          </h1>
          <p style={{ color: "var(--slate)", fontSize: "1.1rem", maxWidth: "760px" }}>
            Browse paper-level research gaps, open a detailed modal for the full gap list, and jump directly to the related paper record.
          </p>
        </div>

        {/* Custom Dropdown Filter */}
        <div style={{ 
          display: "flex", 
          alignItems: "center", 
          gap: "12px", 
          background: "var(--surface)", 
          border: "1px solid var(--glass-border)", 
          borderRadius: "var(--radius-sm)", 
          padding: "8px 16px", 
          boxShadow: "var(--shadow-sm)" 
        }}>
          <Filter size={18} color="var(--slate)" />
          <select 
            value={activeGroup} 
            onChange={(e) => { setActiveGroup(e.target.value); setGapTopic(""); }}
            style={{
              border: "none",
              background: "transparent",
              outline: "none",
              fontSize: "0.95rem",
              fontWeight: 600,
              color: "var(--ink)",
              cursor: "pointer",
              fontFamily: "inherit"
            }}
          >
            <option value="">All Domains (Consolidated)</option>
            {groups.map((g: any) => (
              <option key={g} value={g}>
                {GROUP_LABELS[g] || g}
              </option>
            ))}
          </select>
        </div>
      </header>

      {/* Top Metrics Dashboard */}
      <motion.div className="grid-3" variants={containerVariants}>
        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "rgba(16, 185, 129, 0.08)", color: "var(--green-mid)" }}><Target size={20} /></div>
          <div className="stat-label">Visible Research Gaps</div>
          <div className="stat-value count-up">{loading ? "..." : totalGapsMetric.toLocaleString()}</div>
          <div style={{ fontSize: "0.75rem", color: "var(--slate)", display: "flex", alignItems: "center", gap: "4px" }}>
            Gap excerpts in the current card set <Activity size={12} color="var(--green-mid)" />
          </div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "#fffbeb", color: "#d97706" }}><Award size={20} /></div>
          <div className="stat-label">High-Impact Gaps</div>
          <div className="stat-value count-up">{loading ? "..." : highImpactGapsCount}</div>
          <div style={{ fontSize: "0.75rem", color: "var(--slate)" }}>
            Gaps cited in over 20 papers
          </div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "#eff6ff", color: "#3b82f6" }}><Zap size={20} /></div>
          <div className="stat-label">Top Domain Opportunity</div>
          <div className="stat-value count-up" style={{ fontSize: "1.15rem", fontWeight: 700, margin: "8px 0", color: "var(--ink)" }}>
            {loading ? "..." : topDomain}
          </div>
          <div style={{ fontSize: "0.75rem", color: "var(--slate)" }}>
            Field with highest unmet needs
          </div>
        </motion.div>
      </motion.div>

      <motion.div className="glass" style={{ padding: "1.5rem", display: "flex", flexDirection: "column", gap: "0.5rem" }} variants={itemVariants}>
        <h3 style={{ fontSize: "1.1rem", fontWeight: 700, color: "var(--ink)" }}>Research Gap Papers</h3>
        <p style={{ fontSize: "0.9rem", color: "var(--slate)" }}>
          Each card now represents one paper. Click a card to inspect every extracted gap in a modal, then open the full paper page from the modal action.
        </p>
      </motion.div>

      {/* Masonry Gap Cards */}
      <motion.div variants={itemVariants} style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h2 style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)" }}>Identified Opportunities</h2>
          <span style={{ color: "var(--slate)", fontSize: "0.9rem" }}>Showing top impactful gaps</span>
        </div>

        {/* Sorting Toolbar */}
        <div style={{
          display: "flex", flexWrap: "wrap", gap: "1rem", alignItems: "center",
          background: "var(--surface)", padding: "12px 16px", borderRadius: "var(--radius)",
          border: "1px solid var(--glass-border)", boxShadow: "var(--shadow-sm)"
        }}>
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <span style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase" }}>Sort by:</span>
            <select value={gapSort} onChange={(e) => setGapSort(e.target.value)} style={{ padding: "6px", borderRadius: "4px", border: "1px solid var(--glass-border)", background: "transparent", fontSize: "0.85rem", fontWeight: 600 }}>
              <option value="citations">Most Cited</option>
              <option value="year">Most Recent</option>
            </select>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <span style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase" }}>Direction:</span>
            <select value={gapDir} onChange={(e) => setGapDir(e.target.value)} style={{ padding: "6px", borderRadius: "4px", border: "1px solid var(--glass-border)", background: "transparent", fontSize: "0.85rem", fontWeight: 600 }}>
              <option value="desc">Descending</option>
              <option value="asc">Ascending</option>
            </select>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <span style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase" }}>Topic:</span>
            <select value={gapTopic} onChange={(e) => setGapTopic(e.target.value)} style={{ padding: "6px", borderRadius: "4px", border: "1px solid var(--glass-border)", background: "transparent", fontSize: "0.85rem", fontWeight: 600, maxWidth: "240px" }}>
              <option value="">All Topics</option>
              {topics.map((t: any) => (
                <option key={t.slug} value={t.slug}>{t.name}</option>
              ))}
            </select>
          </div>
        </div>

        {loading ? (
          <div className="grid-3">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="glass animate-pulse" style={{ height: "220px", padding: "1.5rem" }} />
            ))}
          </div>
        ) : (
          <div className="grid-3">
            <AnimatePresence mode="popLayout">
              {data?.papers?.map((paper: any, index: number) => {
                const color = GROUP_COLORS[paper.group_code] || "var(--green-mid)";
                return (
                  <motion.button
                    key={paper.paper_id}
                    type="button"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, scale: 0.95 }}
                    transition={{ delay: Math.min(index * 0.03, 0.4) }}
                    whileHover={{ y: -4, boxShadow: `0 12px 30px ${color}12` }}
                    onClick={() => setSelectedPaper(paper)}
                    style={{ background: "var(--surface)", border: "1px solid var(--glass-border)", borderTop: `4px solid ${color}`, borderRadius: "var(--radius)", padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1rem", cursor: "pointer", textAlign: "left", position: "relative", overflow: "hidden", boxShadow: "var(--shadow-sm)", transition: "box-shadow 0.2s var(--ease), transform 0.2s var(--ease)" }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", gap: "1rem", alignItems: "flex-start" }}>
                      <div style={{ display: "inline-block", background: `${color}12`, color: color, padding: "4px 10px", borderRadius: "6px", fontSize: "0.75rem", fontWeight: 700 }}>{paper.topic_name}</div>
                      <ArrowRight size={16} color="var(--slate)" />
                    </div>
                    <h3 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--ink)", lineHeight: 1.45 }}>{paper.paper_title}</h3>
                    <p style={{ fontSize: "0.95rem", color: "var(--slate)", lineHeight: 1.6, display: "-webkit-box", WebkitLineClamp: 3, WebkitBoxOrient: "vertical", overflow: "hidden" }}>{paper.gap_excerpt}</p>
                    <div style={{ marginTop: "auto", paddingTop: "1rem", borderTop: "1px solid var(--glass-border)", display: "flex", justifyContent: "space-between", gap: "0.75rem", flexWrap: "wrap" }}>
                      <span className="badge badge-gray" style={{ fontSize: "0.72rem", padding: "2px 8px" }}>{paper.year || "Unknown year"}</span>
                      <span style={{ fontSize: "0.75rem", fontWeight: 700, background: paper.citations > 20 ? "var(--green-light)" : "var(--slate-light)", padding: "2px 8px", borderRadius: "99px", color: paper.citations > 20 ? "var(--green-dark)" : "var(--slate-dark)", display: "flex", alignItems: "center", gap: "4px" }}><Award size={10} /> {paper.citations || 0} citations</span>
                      <span style={{ fontSize: "0.75rem", color: "var(--slate)", fontWeight: 700 }}>{paper.gap_count} gaps</span>
                    </div>
                  </motion.button>
                );
              })}
            </AnimatePresence>
          </div>
        )}

        <AnimatePresence>
          {selectedPaper && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={() => setSelectedPaper(null)} style={{ position: "fixed", inset: 0, background: "rgba(15, 23, 42, 0.55)", display: "flex", justifyContent: "center", alignItems: "center", padding: "1.5rem", zIndex: 1000 }}>
              <motion.div initial={{ opacity: 0, y: 16, scale: 0.98 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: 8 }} onClick={(e) => e.stopPropagation()} role="dialog" aria-modal="true" aria-label={`Research gaps for ${selectedPaper.paper_title}`} style={{ width: "min(880px, 100%)", maxHeight: "85vh", overflow: "auto", background: "var(--surface)", border: "1px solid var(--glass-border)", borderRadius: "16px", boxShadow: "var(--shadow-lg)", padding: "1.75rem" }}>
                <div style={{ display: "flex", justifyContent: "space-between", gap: "1rem", alignItems: "flex-start", marginBottom: "1rem" }}>
                  <div>
                    <p style={{ fontSize: "0.8rem", color: "var(--slate)", marginBottom: "0.5rem" }}>{selectedPaper.topic_name} • {selectedPaper.year || "Unknown year"}</p>
                    <h2 style={{ fontSize: "1.4rem", fontWeight: 800, color: "var(--ink)", lineHeight: 1.35 }}>{selectedPaper.paper_title}</h2>
                  </div>
                  <button ref={closeButtonRef} type="button" onClick={() => setSelectedPaper(null)} aria-label="Close research gap dialog" style={{ border: "1px solid var(--glass-border)", background: "var(--surface)", borderRadius: "999px", width: 36, height: 36, display: "grid", placeItems: "center", cursor: "pointer" }}><X size={16} /></button>
                </div>
                <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", marginBottom: "1.25rem" }}>
                  <span className="badge badge-gray">{selectedPaper.citations || 0} citations</span>
                  <span className="badge badge-green">{selectedPaper.gap_count} extracted gaps</span>
                </div>
                <div style={{ display: "flex", flexDirection: "column", gap: "1rem", marginBottom: "1.5rem" }}>
                  {selectedPaper.gaps.map((gapText: string, gapIndex: number) => <div key={gapIndex} style={{ padding: "1rem 1.1rem", borderRadius: "10px", border: "1px solid var(--glass-border)", background: "rgba(248, 250, 252, 0.8)", lineHeight: 1.65, color: "var(--ink)" }}>{gapText}</div>)}
                </div>
                <div style={{ display: "flex", justifyContent: "flex-end" }}>
                  <button type="button" className="btn btn-green" onClick={() => router.push(`/papers/${encodeURIComponent(selectedPaper.paper_id)}`)} style={{ display: "inline-flex", alignItems: "center", gap: 8 }}><BookOpen size={16} /> Open Paper Details</button>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>
    </motion.div>
  );
}
