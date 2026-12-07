"use client";
import SafeImg from "@/components/SafeImg";
import { useEffect, useState, useRef, useCallback } from "react";
import { api, apiFetch } from "../../../lib/api";
import { useParams, useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowLeft, BookOpen, Quote, FileText, Users, Building, Activity, AlertTriangle, BarChart3, Cpu, Award, ShieldCheck, ChevronDown, ChevronRight, X, Filter, Brain, Sparkles, RefreshCw, Compass, Lightbulb, Target } from "lucide-react";
import DataTable, { Column } from "../../../components/DataTable";
import { INSTITUTE_LOGOS } from "../../../lib/logos";
import { ResponsiveContainer, BarChart, Bar, XAxis, Tooltip, Cell } from "recharts";

const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div style={{
        background: "rgba(255, 255, 255, 0.9)",
        backdropFilter: "blur(10px)",
        border: "1px solid rgba(76, 175, 109, 0.3)",
        borderRadius: "12px",
        padding: "12px 16px",
        boxShadow: "0 8px 32px rgba(0,0,0,0.08)",
        color: "var(--ink)",
      }}>
        <p style={{ margin: 0, fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.5px" }}>Year {label}</p>
        <p style={{ margin: "4px 0 0", fontSize: "1.2rem", fontWeight: 800, color: "var(--green-dark)" }}>
          {payload[0].value} Papers
        </p>
      </div>
    );
  }
  return null;
};

export default function TopicDetailPage() {
  const { slug } = useParams();
  const router = useRouter();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [gapsShown, setGapsShown] = useState(9);

  // Brain Evolutionary Dossier State
  const [synthesis, setSynthesis] = useState<any>(null);
  const [synthesisLoading, setSynthesisLoading] = useState(false);
  const [synthesisError, setSynthesisError] = useState<string | null>(null);

  // Filters State
  const [selectedYear, setSelectedYear] = useState<number | null>(null);
  const [selectedTech, setSelectedTech] = useState<string | null>(null);
  const [selectedQuality, setSelectedQuality] = useState<string | null>(null);

  // UI State
  const [activeDropdown, setActiveDropdown] = useState<"methodology" | "quality" | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  const loadSynthesis = useCallback((force = false) => {
    if (!slug) return;
    setSynthesisLoading(true);
    setSynthesisError(null);
    api.getTopicSynthesis(slug as string, force)
      .then((res) => setSynthesis(res))
      .catch((err) => {
        console.error("Synthesis error:", err);
        setSynthesisError(err?.message || "Failed to load synthesis");
      })
      .finally(() => setSynthesisLoading(false));
  }, [slug]);

  useEffect(() => {
    if (slug) {
      loadSynthesis(false);
    }
  }, [slug, loadSynthesis]);

  useEffect(() => {
    if (slug) {
      apiFetch(`/api/topics/${slug}`).then(res => {
        setData(res);
        setLoading(false);
      }).catch(err => {
        console.error(err);
        setLoading(false);
      });
    }
  }, [slug]);

  // Click outside to close dropdowns
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setActiveDropdown(null);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  // Escape key: close drawer and dropdowns
  useEffect(() => {
    function handleKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape") {
        setIsDrawerOpen(false);
        setActiveDropdown(null);
      }
    }
    document.addEventListener("keydown", handleKeyDown);
    return () => document.removeEventListener("keydown", handleKeyDown);
  }, []);

  if (loading) return (
    <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "50vh" }}>
      <Activity size={32} color="var(--green-mid)" className="animate-spin" />
    </div>
  );

  if (!data) return <div style={{ padding: "4rem", textAlign: "center", color: "var(--gray)" }}>Topic Not Found</div>;

  const paperColumns: Column<any>[] = [
    { 
      key: "title", 
      label: "Paper",
      render: (row) => (
        <div>
          <h4 style={{ fontSize: "0.95rem", fontWeight: 700, color: "var(--green-dark)", marginBottom: 4 }}>{row.title}</h4>
          <p style={{ fontSize: "0.8rem", color: "var(--gray)", display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical" as const, overflow: "hidden" }}>
            {row.summary || row.authors}
          </p>
          {row.methods && (
            <div style={{ display: "flex", flexWrap: "wrap", gap: 4, marginTop: 8 }}>
              {row.methods.split("||").filter(Boolean).slice(0, 3).map((m: string, i: number) => (
                <span key={i} style={{ fontSize: "0.65rem", padding: "2px 6px", background: "rgba(0,0,0,0.04)", borderRadius: 4, color: "var(--slate)", fontWeight: 600 }}>{m}</span>
              ))}
              {(row.methods.split("||").filter(Boolean).length > 3) && <span style={{ fontSize: "0.65rem", padding: "2px 6px", color: "var(--gray)" }}>+{row.methods.split("||").filter(Boolean).length - 3}</span>}
            </div>
          )}
        </div>
      )
    },
    { key: "year", label: "Year", width: "80px" },
    { key: "citations", label: "Citations", width: "100px" },
    {
      key: "actions",
      label: "Action",
      sortable: false,
      width: "100px",
      render: (row) => (
        <button 
          className="btn btn-green" 
          style={{ width: "100%", padding: "6px 0", display: "flex", justifyContent: "center", fontSize: "0.8rem" }}
          onClick={(e) => { e.stopPropagation(); router.push(`/papers/${encodeURIComponent(row.id)}`); }}
        >
          View
        </button>
      )
    }
  ];

  const techByCategory: Record<string, any[]> = {};
  if (data?.tech_used) {
    data.tech_used.forEach((item: any) => {
      const cat = item.category || "other";
      if (!techByCategory[cat]) {
        techByCategory[cat] = [];
      }
      techByCategory[cat].push(item);
    });
  }
  
  const categoryLabels: Record<string, string> = {
    method: "Statistical Methods",
    software: "Software & Tools",
    r_package: "R Packages",
    python_lib: "Python Libraries",
    ai_ml: "AI / Machine Learning",
    gis: "GIS & Remote Sensing",
    other: "Other Tech"
  };

  const peerCount = data?.quality_metrics?.peer_reviewed_count || 0;
  const nonPeerCount = data?.quality_metrics?.non_peer_reviewed_count || 0;
  const totalQuality = peerCount + nonPeerCount;
  const peerPct = totalQuality > 0 ? (peerCount / totalQuality) * 100 : 0;

  // Filter Computation
  const filteredPapers = (data?.papers || []).filter((paper: any) => {
    if (selectedYear !== null && Number(paper.year) !== selectedYear) return false;
    if (selectedTech !== null) {
      if (!paper.methods) return false;
      const methodsArray = paper.methods.split("||");
      if (!methodsArray.includes(selectedTech)) return false;
    }
    if (selectedQuality !== null) {
      if (selectedQuality === "peer-reviewed" && paper.is_peer_reviewed !== 1) return false;
      if (selectedQuality === "non-peer-reviewed" && paper.is_peer_reviewed === 1) return false;
      if (["gold", "green", "hybrid", "bronze"].includes(selectedQuality) && paper.open_access_status !== selectedQuality) return false;
    }
    return true;
  });

  const clearAllFilters = () => {
    setSelectedYear(null);
    setSelectedTech(null);
    setSelectedQuality(null);
  };

  return (
    <motion.div className="fade-in" initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} style={{ paddingBottom: "4rem" }}>
      <button 
        onClick={() => router.back()} 
        className="btn btn-slate"
        style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: "2rem" }}
      >
        <ArrowLeft size={16} /> Back
      </button>

      <header style={{ marginBottom: "2rem" }}>
        <h1 style={{ fontSize: "2.5rem", fontWeight: 800, color: "var(--ink)", marginBottom: "1rem" }}>{data.name || slug}</h1>
        
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: "1.5rem" }}>
          <div className="glass" style={{ padding: "1.5rem", borderLeft: "4px solid var(--green-mid)" }}>
            <div style={{ color: "var(--gray)", fontSize: "0.9rem", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
              <FileText size={16} color="var(--green-mid)" /> Total Papers
            </div>
            <div style={{ fontSize: "2rem", fontWeight: 800, color: "var(--ink)" }}>{(data.total_papers || 0).toLocaleString()}</div>
          </div>
          <div className="glass" style={{ padding: "1.5rem", borderLeft: "4px solid var(--green-glow)" }}>
            <div style={{ color: "var(--gray)", fontSize: "0.9rem", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
              <Quote size={16} color="var(--green-glow)" /> Total Citations
            </div>
            <div style={{ fontSize: "2rem", fontWeight: 800, color: "var(--ink)" }}>{(data.total_citations || 0).toLocaleString()}</div>
          </div>
          <div className="glass" style={{ padding: "1.5rem", borderLeft: "4px solid var(--slate)" }}>
            <div style={{ color: "var(--gray)", fontSize: "0.9rem", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
              <BookOpen size={16} color="var(--slate)" /> Avg Citations
            </div>
            <div style={{ fontSize: "2rem", fontWeight: 800, color: "var(--ink)" }}>{data.avg_citations?.toFixed(1) || 0}</div>
          </div>
        </div>
      </header>

      {/* 🧠 Evolutionary Intelligence Dossier (DeepSeek v4 Flash) */}
      <section style={{ marginBottom: "2.5rem" }}>
        <div style={{
          background: "linear-gradient(135deg, rgba(16, 185, 129, 0.05) 0%, rgba(20, 184, 166, 0.03) 100%)",
          borderRadius: "20px",
          border: "1px solid rgba(16, 185, 129, 0.2)",
          padding: "2rem",
          boxShadow: "0 10px 30px rgba(0,0,0,0.03)",
          position: "relative"
        }}>
          {/* Header Row */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: "1rem", marginBottom: "1.5rem" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <div style={{
                width: 44, height: 44, borderRadius: "12px",
                background: "linear-gradient(135deg, #059669, #10b981)",
                display: "flex", alignItems: "center", justifyContent: "center",
                color: "#fff", boxShadow: "0 4px 12px rgba(16, 185, 129, 0.3)"
              }}>
                <Brain size={24} />
              </div>
              <div>
                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <h2 style={{ fontSize: "1.35rem", fontWeight: 800, color: "var(--ink)", margin: 0 }}>
                    Evolutionary Intelligence Dossier
                  </h2>
                  <span style={{
                    fontSize: "0.68rem", fontWeight: 800, textTransform: "uppercase",
                    letterSpacing: "0.5px", padding: "2px 8px", borderRadius: "12px",
                    background: "rgba(16, 185, 129, 0.15)", color: "#065f46"
                  }}>
                    DeepSeek v4 Flash • Max Thinking
                  </span>
                </div>
                <p style={{ fontSize: "0.82rem", color: "var(--slate)", margin: "2px 0 0" }}>
                  Multi-decadal historical synthesis, methodological shifts, and national strategic diagnostic
                </p>
              </div>
            </div>

            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              {synthesis?.strategic_grade && (
                <div style={{
                  padding: "6px 14px", borderRadius: "10px",
                  background: synthesis.strategic_grade.startsWith("A") ? "rgba(16, 185, 129, 0.15)" : synthesis.strategic_grade.startsWith("B") ? "rgba(59, 130, 246, 0.15)" : "rgba(245, 158, 11, 0.15)",
                  color: synthesis.strategic_grade.startsWith("A") ? "#065f46" : synthesis.strategic_grade.startsWith("B") ? "#1e40af" : "#92400e",
                  fontWeight: 800, fontSize: "0.85rem", display: "flex", alignItems: "center", gap: 6,
                  border: "1px solid rgba(0,0,0,0.06)"
                }}>
                  <Award size={16} /> Strategic Health: Grade {synthesis.strategic_grade}
                </div>
              )}
              <button
                onClick={() => loadSynthesis(true)}
                disabled={synthesisLoading}
                className="btn btn-ghost"
                style={{
                  fontSize: "0.8rem", padding: "6px 12px",
                  borderRadius: "10px", border: "1px solid rgba(0,0,0,0.1)",
                  display: "flex", alignItems: "center", gap: 6,
                  background: "#fff", cursor: synthesisLoading ? "not-allowed" : "pointer"
                }}
              >
                <RefreshCw size={14} className={synthesisLoading ? "animate-spin" : ""} />
                {synthesisLoading ? "Synthesizing..." : "Recompute Brain"}
              </button>
            </div>
          </div>

          {/* Body Content */}
          {synthesisLoading && !synthesis ? (
            <div style={{ padding: "3rem 1rem", textAlign: "center" }}>
              <div style={{ display: "inline-flex", alignItems: "center", gap: 12, padding: "12px 24px", borderRadius: "30px", background: "rgba(255,255,255,0.9)", boxShadow: "0 4px 20px rgba(0,0,0,0.05)" }}>
                <Activity size={20} className="animate-spin" color="#059669" />
                <span style={{ fontSize: "0.9rem", fontWeight: 600, color: "var(--ink)" }}>
                  DeepSeek v4 Flash is synthesizing multi-decadal corpus intelligence with maximum thinking...
                </span>
              </div>
            </div>
          ) : synthesis ? (
            <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
              {/* Strategic Verdict Banner */}
              {synthesis.strategic_verdict && (
                <div style={{
                  padding: "1rem 1.25rem", borderRadius: "12px",
                  background: "#fff", borderLeft: "4px solid #059669",
                  boxShadow: "0 2px 8px rgba(0,0,0,0.04)"
                }}>
                  <div style={{ fontSize: "0.75rem", fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.5px", color: "#059669", marginBottom: 4 }}>
                    Executive Strategic Verdict
                  </div>
                  <div style={{ fontSize: "0.95rem", fontWeight: 600, color: "var(--ink)", lineHeight: 1.5 }}>
                    {synthesis.strategic_verdict}
                  </div>
                </div>
              )}

              {/* 1. Evolutionary Journey */}
              {synthesis.evolutionary_journey && (
                <div className="glass" style={{ padding: "1.5rem", borderRadius: "14px", background: "rgba(255,255,255,0.85)" }}>
                  <h3 style={{ fontSize: "1.05rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.75rem", display: "flex", alignItems: "center", gap: 8 }}>
                    <Compass size={18} color="#059669" /> Decadal Evolutionary Arc in Bangladesh
                  </h3>
                  <div style={{ fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.7, whiteSpace: "pre-line" }}>
                    {synthesis.evolutionary_journey}
                  </div>
                </div>
              )}

              {/* 2. Paradigm Shifts */}
              {synthesis.paradigm_shifts && (
                <div className="glass" style={{ padding: "1.5rem", borderRadius: "14px", background: "rgba(255,255,255,0.85)" }}>
                  <h3 style={{ fontSize: "1.05rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.75rem", display: "flex", alignItems: "center", gap: 8 }}>
                    <Cpu size={18} color="#2563eb" /> Methodological & Technological Paradigm Shifts
                  </h3>
                  <div style={{ fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.7 }}>
                    {synthesis.paradigm_shifts}
                  </div>
                </div>
              )}

              {/* Two Column Grid: National Significance & Critical Blindspots */}
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: "1.25rem" }}>
                {/* National Significance */}
                {synthesis.national_significance && (
                  <div className="glass" style={{ padding: "1.5rem", borderRadius: "14px", background: "rgba(255,255,255,0.85)", borderLeft: "4px solid #10b981" }}>
                    <h3 style={{ fontSize: "1.05rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.75rem", display: "flex", alignItems: "center", gap: 8 }}>
                      <Target size={18} color="#10b981" /> Sovereign National Significance (Delta Plan 2100)
                    </h3>
                    <div style={{ fontSize: "0.9rem", color: "var(--slate)", lineHeight: 1.6 }}>
                      {synthesis.national_significance}
                    </div>
                  </div>
                )}

                {/* Critical Blindspots */}
                {synthesis.critical_blindspots && (
                  <div className="glass" style={{ padding: "1.5rem", borderRadius: "14px", background: "rgba(255,255,255,0.85)", borderLeft: "4px solid #f59e0b" }}>
                    <h3 style={{ fontSize: "1.05rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.75rem", display: "flex", alignItems: "center", gap: 8 }}>
                      <AlertTriangle size={18} color="#f59e0b" /> Critical Blindspots & Repetition Traps
                    </h3>
                    <div style={{ fontSize: "0.9rem", color: "var(--slate)", lineHeight: 1.6 }}>
                      {synthesis.critical_blindspots}
                    </div>
                  </div>
                )}
              </div>

              {/* Commercial Frontier */}
              {synthesis.commercial_frontier && (
                <div className="glass" style={{ padding: "1.5rem", borderRadius: "14px", background: "rgba(255,255,255,0.85)", borderLeft: "4px solid #8b5cf6" }}>
                  <h3 style={{ fontSize: "1.05rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.75rem", display: "flex", alignItems: "center", gap: 8 }}>
                    <Lightbulb size={18} color="#8b5cf6" /> Commercial & Translation Frontier
                  </h3>
                  <div style={{ fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.7 }}>
                    {synthesis.commercial_frontier}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div style={{ padding: "2rem", textAlign: "center", background: "#fff", borderRadius: "12px" }}>
              <p style={{ fontSize: "0.95rem", color: "var(--slate)", marginBottom: "1rem" }}>
                No multi-decadal evolutionary dossier generated yet for this scientific domain.
              </p>
              <button
                onClick={() => loadSynthesis(true)}
                className="btn btn-primary"
                style={{ display: "inline-flex", alignItems: "center", gap: 8, padding: "10px 20px" }}
              >
                <Sparkles size={16} /> Synthesize Domain with DeepSeek v4 Flash
              </button>
            </div>
          )}
        </div>
      </section>

      {/* Floating Drawer Sidebar (Social Media Tag Style) */}
      <div style={{
        position: "fixed", top: "20%", right: isDrawerOpen ? 0 : "-380px", width: "380px",
        height: "auto", maxHeight: "75vh", overflowY: "auto",
        background: "rgba(255, 255, 255, 0.98)", backdropFilter: "blur(20px)",
        borderLeft: "1px solid rgba(76, 175, 109, 0.3)", borderTop: "1px solid rgba(76, 175, 109, 0.3)", borderBottom: "1px solid rgba(76, 175, 109, 0.3)",
        borderTopLeftRadius: "24px", borderBottomLeftRadius: "24px",
        boxShadow: "-12px 0 50px rgba(0,0,0,0.1)", zIndex: 100,
        transition: "right 0.4s cubic-bezier(0.16, 1, 0.3, 1)",
        padding: "2rem 1.5rem"
      }}>
        {/* Top Researchers */}
        <div style={{ marginBottom: "2rem" }}>
          <h3 style={{ fontSize: "1.1rem", fontWeight: 800, color: "var(--ink)", marginBottom: "1.25rem", display: "flex", alignItems: "center", gap: 8 }}>
            <Users size={18} color="var(--green-mid)" /> Top Researchers
          </h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
            {data.top_authors?.map((author: any, idx: number) => (
              <div 
                key={author.id} 
                style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0.75rem", borderRadius: "10px", backgroundColor: "var(--bg)", border: "1px solid rgba(0,0,0,0.05)", cursor: "pointer", transition: "all 0.2s ease" }}
                onMouseEnter={(e) => e.currentTarget.style.borderColor = "var(--green-mid)"}
                onMouseLeave={(e) => e.currentTarget.style.borderColor = "rgba(0,0,0,0.05)"}
                onClick={() => router.push(`/scholars/${author.id}`)}
              >
                <div style={{ display: "flex", alignItems: "center", gap: "10px", overflow: "hidden" }}>
                  <div style={{ width: 22, height: 22, borderRadius: "50%", backgroundColor: "var(--green-mid)", color: "white", display: "flex", alignItems: "center", justifyContent: "center", fontSize: "0.65rem", fontWeight: 800, flexShrink: 0 }}>
                    {idx + 1}
                  </div>
                  <span style={{ fontWeight: 700, color: "var(--ink)", fontSize: "0.85rem", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{author.name}</span>
                </div>
                <div style={{ fontSize: "0.75rem", color: "var(--gray)", textAlign: "right", flexShrink: 0, paddingLeft: 8 }}>
                  <strong style={{ color: "var(--green-dark)" }}>{author.paper_count}</strong> p <br />
                  <strong style={{ color: "var(--green-dark)" }}>{author.total_citations}</strong> c
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Top Universities */}
        <div>
          <h3 style={{ fontSize: "1.1rem", fontWeight: 800, color: "var(--ink)", marginBottom: "1.25rem", display: "flex", alignItems: "center", gap: 8 }}>
            <Building size={18} color="#3b82f6" /> Top Universities
          </h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
            {data.top_institutions?.map((inst: any, idx: number) => {
              const logo = INSTITUTE_LOGOS[inst.slug] || `https://ui-avatars.com/api/?name=${encodeURIComponent(inst.name)}&background=0D8B66&color=fff`;
              return (
                <div 
                  key={inst.slug} 
                  style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0.6rem 0.75rem", borderRadius: "10px", backgroundColor: "var(--bg)", border: "1px solid rgba(0,0,0,0.05)" }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: "10px", overflow: "hidden" }}>
                    <SafeImg src={logo} alt={inst.name} style={{ width: 28, height: 28, borderRadius: "50%", objectFit: "cover", border: "1px solid rgba(0,0,0,0.1)", flexShrink: 0 }} />
                    <span style={{ fontWeight: 600, color: "var(--ink)", fontSize: "0.8rem", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{inst.name}</span>
                  </div>
                  <div style={{ fontSize: "0.75rem", color: "var(--gray)", textAlign: "right", flexShrink: 0, paddingLeft: 8 }}>
                    <strong style={{ color: "var(--green-dark)" }}>{inst.paper_count}</strong> p
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
      
      {/* Floating Tab */}
      <div 
        onClick={() => setIsDrawerOpen(!isDrawerOpen)}
        style={{
          position: "fixed", top: "25%", right: isDrawerOpen ? "380px" : 0,
          background: "linear-gradient(135deg, var(--green-mid), var(--green-dark))", color: "white",
          padding: "16px 12px", borderTopLeftRadius: "14px", borderBottomLeftRadius: "14px",
          cursor: "pointer", zIndex: 101, display: "flex", flexDirection: "column", alignItems: "center", gap: 12,
          boxShadow: "-4px 0 20px rgba(76,175,109,0.3)", transition: "right 0.4s cubic-bezier(0.16, 1, 0.3, 1)",
        }}>
        {isDrawerOpen ? <ChevronRight size={20} /> : (
          <>
            <Users size={20} />
            <div style={{ width: "100%", height: 1, background: "rgba(255,255,255,0.3)" }}></div>
            <Building size={20} />
          </>
        )}
      </div>

      {/* FULL WIDTH Main Content */}
      <div style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
        
        {/* Yearly Trends Sparkline */}
        {data.yearly && data.yearly.length > 0 && (
          <div className="glass" style={{ padding: "1.5rem" }}>
            <h3 style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--ink)", marginBottom: "0.5rem", display: "flex", alignItems: "center", gap: 8 }}>
              <BarChart3 size={20} color="var(--green-mid)" /> Publication Trends
            </h3>
            <div style={{ fontSize: "0.85rem", color: "var(--slate)", marginBottom: "1rem" }}>
              Click a bar to instantly filter the papers table below by year.
            </div>
            <div style={{ width: "100%", height: "150px" }}>
              <ResponsiveContainer width="100%" height="100%" initialDimension={{ width: 600, height: 260 }}>
                <BarChart data={data.yearly}>
                  <XAxis dataKey="year" tick={{ fontSize: 10, fill: "var(--slate)" }} tickLine={false} axisLine={false} />
                  <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(0,0,0,0.04)" }} />
                  <Bar dataKey="count" radius={[4, 4, 0, 0]} onClick={(e: any) => {
                      const y = Number(e.year || e.payload?.year);
                      if(!isNaN(y)) setSelectedYear(prev => prev === y ? null : y);
                  }}>
                    {data.yearly.map((entry: any) => <Cell key={entry.year} fill={selectedYear === Number(entry.year) ? "var(--green-glow)" : "var(--green-mid)"} cursor="pointer" style={{ transition: "all 0.3s" }} />)}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Active Filters Display & Topic Papers Table */}
        <div className="glass" style={{ padding: "2rem" }}>
          
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", marginBottom: "1.5rem", flexWrap: "wrap", gap: 16 }}>
            <div>
              <h3 style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)", marginBottom: 12 }}>
                Topic Papers
                <span style={{ fontSize: "0.9rem", fontWeight: 500, color: "var(--slate)", marginLeft: 10 }}>
                  ({filteredPapers.length.toLocaleString()} {filteredPapers.length !== (data?.papers?.length || 0) ? `of ${(data?.papers?.length || 0).toLocaleString()} filtered` : "total"})
                </span>
              </h3>
              
              {/* Dropdown Filter Toggles */}
              <div style={{ display: "flex", gap: 12, marginBottom: 16, position: "relative" }} ref={dropdownRef}>
                <button 
                  onClick={() => setActiveDropdown(p => p === 'methodology' ? null : 'methodology')}
                  className="btn btn-ghost"
                  style={{ 
                    border: activeDropdown === 'methodology' ? "1px solid var(--green-mid)" : "1px solid var(--glass-border)", 
                    background: activeDropdown === 'methodology' ? "rgba(76,175,109,0.05)" : "var(--bg)",
                    display: "flex", alignItems: "center", gap: 8, padding: "8px 14px", borderRadius: "8px", fontWeight: 600
                  }}>
                  <Filter size={16} color="var(--green-mid)" /> Methodology & Tech <ChevronDown size={14} />
                </button>
                
                <button 
                  onClick={() => setActiveDropdown(p => p === 'quality' ? null : 'quality')}
                  className="btn btn-ghost"
                  style={{ 
                    border: activeDropdown === 'quality' ? "1px solid var(--green-mid)" : "1px solid var(--glass-border)", 
                    background: activeDropdown === 'quality' ? "rgba(76,175,109,0.05)" : "var(--bg)",
                    display: "flex", alignItems: "center", gap: 8, padding: "8px 14px", borderRadius: "8px", fontWeight: 600
                  }}>
                  <ShieldCheck size={16} color="var(--green-glow)" /> Quality & Access <ChevronDown size={14} />
                </button>

                {/* Popovers */}
                <AnimatePresence>
                  {activeDropdown === 'methodology' && (
                    <motion.div 
                      initial={{ opacity: 0, y: 10, scale: 0.98 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: 10, scale: 0.98 }} transition={{ duration: 0.2 }}
                      style={{ 
                        position: "absolute", top: "calc(100% + 8px)", left: 0, width: "600px", maxWidth: "90vw", zIndex: 50,
                        background: "rgba(255, 255, 255, 0.98)", backdropFilter: "blur(20px)",
                        border: "1px solid rgba(76, 175, 109, 0.3)", borderRadius: "16px",
                        boxShadow: "0 20px 50px rgba(0,0,0,0.15)", padding: "1.5rem", maxHeight: "60vh", overflowY: "auto"
                      }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
                        <h4 style={{ fontWeight: 800, fontSize: "1.1rem", color: "var(--ink)" }}>Filter by Methodology & Tech Stack</h4>
                        <button onClick={() => setActiveDropdown(null)} style={{ background: "none", border: "none", cursor: "pointer", color: "var(--gray)" }}><X size={20} /></button>
                      </div>
                      
                      {Object.keys(techByCategory).length > 0 ? (
                        <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
                          {Object.entries(techByCategory).map(([cat, items]) => {
                            const theme = {
                              ai_ml: { bg: "rgba(139, 92, 246, 0.08)", text: "#8b5cf6", border: "1px solid rgba(139, 92, 246, 0.2)", activeBg: "#8b5cf6" },
                              python_lib: { bg: "rgba(59, 130, 246, 0.08)", text: "#3b82f6", border: "1px solid rgba(59, 130, 246, 0.2)", activeBg: "#3b82f6" },
                              r_package: { bg: "rgba(99, 102, 241, 0.08)", text: "#6366f1", border: "1px solid rgba(99, 102, 241, 0.2)", activeBg: "#6366f1" },
                              gis: { bg: "rgba(20, 184, 166, 0.08)", text: "#14b8a6", border: "1px solid rgba(20, 184, 166, 0.2)", activeBg: "#14b8a6" },
                              software: { bg: "rgba(245, 158, 11, 0.08)", text: "#f59e0b", border: "1px solid rgba(245, 158, 11, 0.2)", activeBg: "#f59e0b" },
                              method: { bg: "rgba(16, 185, 129, 0.08)", text: "#10b981", border: "1px solid rgba(16, 185, 129, 0.2)", activeBg: "#10b981" },
                              other: { bg: "rgba(100, 116, 139, 0.08)", text: "#64748b", border: "1px solid rgba(100, 116, 139, 0.2)", activeBg: "#64748b" }
                            }[cat] || { bg: "rgba(100, 116, 139, 0.08)", text: "#64748b", border: "1px solid rgba(100, 116, 139, 0.2)", activeBg: "#64748b" };

                            return (
                              <div key={cat} style={{ borderBottom: "1px solid var(--glass-border)", paddingBottom: "1rem" }}>
                                <h4 style={{ fontSize: "0.8rem", fontWeight: 700, color: "var(--slate)", marginBottom: "0.75rem", textTransform: "uppercase", letterSpacing: "0.5px" }}>
                                  {categoryLabels[cat] || cat}
                                </h4>
                                <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
                                  {items.map((item: any, idx: number) => {
                                    const isActive = selectedTech === item.method_name;
                                    return (
                                      <button 
                                        key={idx} 
                                        onClick={() => { setSelectedTech(isActive ? null : item.method_name); setActiveDropdown(null); }}
                                        style={{ 
                                          fontSize: "0.8rem", padding: "5px 10px", borderRadius: "8px",
                                          backgroundColor: isActive ? theme.activeBg : theme.bg, color: isActive ? "#fff" : theme.text,
                                          border: isActive ? `1px solid ${theme.activeBg}` : theme.border,
                                          fontWeight: 700, display: "inline-flex", alignItems: "center", gap: 6,
                                          cursor: "pointer", transition: "all 0.2s",
                                          boxShadow: isActive ? `0 4px 12px ${theme.activeBg}40` : "none"
                                        }}
                                      >
                                        {item.method_name}
                                        <span style={{ opacity: isActive ? 0.9 : 0.6, fontSize: "0.75rem", fontWeight: 400 }}>({item.count})</span>
                                      </button>
                                    );
                                  })}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      ) : (
                        <div style={{ color: "var(--gray)", fontSize: "0.9rem", textAlign: "center" }}>No specialized software extracted.</div>
                      )}
                    </motion.div>
                  )}

                  {activeDropdown === 'quality' && (
                    <motion.div 
                      initial={{ opacity: 0, y: 10, scale: 0.98 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: 10, scale: 0.98 }} transition={{ duration: 0.2 }}
                      style={{ 
                        position: "absolute", top: "calc(100% + 8px)", left: "200px", width: "450px", maxWidth: "90vw", zIndex: 50,
                        background: "rgba(255, 255, 255, 0.98)", backdropFilter: "blur(20px)",
                        border: "1px solid rgba(76, 175, 109, 0.3)", borderRadius: "16px",
                        boxShadow: "0 20px 50px rgba(0,0,0,0.15)", padding: "1.5rem"
                      }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
                        <h4 style={{ fontWeight: 800, fontSize: "1.1rem", color: "var(--ink)" }}>Quality & Access</h4>
                        <button onClick={() => setActiveDropdown(null)} style={{ background: "none", border: "none", cursor: "pointer", color: "var(--gray)" }}><X size={20} /></button>
                      </div>

                      {/* H-Index and Max Citations mini stats */}
                      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem", marginBottom: "1.5rem" }}>
                        <div style={{ padding: "0.8rem", borderRadius: "10px", backgroundColor: "rgba(245, 158, 11, 0.04)", border: "1px solid rgba(245, 158, 11, 0.15)", display: "flex", alignItems: "center", gap: 12 }}>
                          <Award size={18} color="#f59e0b" />
                          <div>
                            <div style={{ fontSize: "0.72rem", color: "var(--slate)", fontWeight: 700, textTransform: "uppercase" }}>Topic H-Index</div>
                            <div style={{ fontSize: "1.2rem", fontWeight: 800, color: "var(--ink)" }}>{data.quality_metrics?.h_index || 0}</div>
                          </div>
                        </div>
                        <div style={{ padding: "0.8rem", borderRadius: "10px", backgroundColor: "rgba(239, 68, 68, 0.04)", border: "1px solid rgba(239, 68, 68, 0.15)", display: "flex", alignItems: "center", gap: 12 }}>
                          <Activity size={18} color="#ef4444" />
                          <div>
                            <div style={{ fontSize: "0.72rem", color: "var(--slate)", fontWeight: 700, textTransform: "uppercase" }}>Max Citations</div>
                            <div style={{ fontSize: "1.2rem", fontWeight: 800, color: "var(--ink)" }}>{data.quality_metrics?.max_citations || 0}</div>
                          </div>
                        </div>
                      </div>

                      {/* Peer Reviewed Filter */}
                      <div style={{ marginBottom: "1.5rem" }}>
                        <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.85rem", fontWeight: 700, marginBottom: 8 }}>
                          <span style={{ color: "var(--slate)" }}>Peer-Reviewed Ratio</span>
                          <span style={{ color: "var(--green-mid)" }}>{peerPct.toFixed(0)}%</span>
                        </div>
                        <div style={{ width: "100%", height: 8, backgroundColor: "var(--surface)", borderRadius: 4, overflow: "hidden", border: "1px solid var(--glass-border)", marginBottom: 12 }}>
                          <div style={{ width: `${peerPct}%`, height: "100%", backgroundColor: "var(--green-mid)" }} />
                        </div>
                        <div style={{ display: "flex", gap: "0.5rem" }}>
                          <button 
                            onClick={() => { setSelectedQuality(selectedQuality === "peer-reviewed" ? null : "peer-reviewed"); setActiveDropdown(null); }}
                            style={{ flex: 1, padding: "8px", borderRadius: "8px", border: selectedQuality === "peer-reviewed" ? "2px solid var(--green-mid)" : "1px solid var(--glass-border)", background: selectedQuality === "peer-reviewed" ? "rgba(76,175,109,0.1)" : "var(--bg)", cursor: "pointer", transition: "all 0.2s" }}
                          >
                            <div style={{ fontWeight: 700, color: "var(--ink)", fontSize: "0.9rem" }}>{peerCount}</div>
                            <div style={{ fontSize: "0.75rem", color: "var(--gray)" }}>Peer-Reviewed</div>
                          </button>
                          <button 
                            onClick={() => { setSelectedQuality(selectedQuality === "non-peer-reviewed" ? null : "non-peer-reviewed"); setActiveDropdown(null); }}
                            style={{ flex: 1, padding: "8px", borderRadius: "8px", border: selectedQuality === "non-peer-reviewed" ? "2px solid var(--slate)" : "1px solid var(--glass-border)", background: selectedQuality === "non-peer-reviewed" ? "rgba(100,116,139,0.1)" : "var(--bg)", cursor: "pointer", transition: "all 0.2s" }}
                          >
                            <div style={{ fontWeight: 700, color: "var(--ink)", fontSize: "0.9rem" }}>{nonPeerCount}</div>
                            <div style={{ fontSize: "0.75rem", color: "var(--gray)" }}>Preprints/Other</div>
                          </button>
                        </div>
                      </div>

                      {/* Open Access Breakdown Filter */}
                      {data.quality_metrics?.open_access_distribution && data.quality_metrics.open_access_distribution.length > 0 && (
                        <div>
                          <h4 style={{ fontSize: "0.8rem", fontWeight: 700, color: "var(--slate)", marginBottom: "0.75rem", textTransform: "uppercase" }}>
                            Filter by Open Access Status
                          </h4>
                          <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
                            {data.quality_metrics.open_access_distribution.map((oa: any) => {
                              const isActive = selectedQuality === oa.open_access_status;
                              return (
                                <button 
                                  key={oa.open_access_status}
                                  onClick={() => { setSelectedQuality(isActive ? null : oa.open_access_status); setActiveDropdown(null); }}
                                  style={{ 
                                    fontSize: "0.85rem", padding: "6px 12px", borderRadius: "20px", display: "inline-flex", gap: 6, fontWeight: 700, cursor: "pointer", transition: "all 0.2s",
                                    backgroundColor: isActive ? "var(--green-mid)" : "rgba(76,175,109,0.1)", color: isActive ? "#fff" : "var(--green-dark)",
                                    border: "none", boxShadow: isActive ? "0 4px 12px rgba(76,175,109,0.3)" : "none"
                                  }}
                                >
                                  <span style={{ textTransform: "capitalize" }}>{oa.open_access_status}</span>
                                  <span style={{ opacity: isActive ? 0.9 : 0.6, fontWeight: 500 }}>({oa.count})</span>
                                </button>
                              );
                            })}
                          </div>
                        </div>
                      )}
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>

              {/* Filter Pills */}
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap", minHeight: 28 }}>
                {(selectedYear || selectedTech || selectedQuality) ? (
                  <>
                    <span style={{ fontSize: "0.8rem", color: "var(--slate)", alignSelf: "center", marginRight: 4, fontWeight: 600 }}>Active Filters:</span>
                    {selectedYear && (
                      <button onClick={() => setSelectedYear(null)} style={{ display: "inline-flex", alignItems: "center", gap: 4, background: "var(--green-mid)", color: "white", border: "none", padding: "4px 10px", borderRadius: 20, fontSize: "0.75rem", fontWeight: 700, cursor: "pointer" }}>
                        Year: {selectedYear} <X size={12} />
                      </button>
                    )}
                    {selectedTech && (
                      <button onClick={() => setSelectedTech(null)} style={{ display: "inline-flex", alignItems: "center", gap: 4, background: "#3b82f6", color: "white", border: "none", padding: "4px 10px", borderRadius: 20, fontSize: "0.75rem", fontWeight: 700, cursor: "pointer" }}>
                        Tech: {selectedTech} <X size={12} />
                      </button>
                    )}
                    {selectedQuality && (
                      <button onClick={() => setSelectedQuality(null)} style={{ display: "inline-flex", alignItems: "center", gap: 4, background: "#8b5cf6", color: "white", border: "none", padding: "4px 10px", borderRadius: 20, fontSize: "0.75rem", fontWeight: 700, cursor: "pointer" }}>
                        Type: {selectedQuality.replace("-", " ")} <X size={12} />
                      </button>
                    )}
                    <button onClick={clearAllFilters} style={{ background: "transparent", border: "none", color: "var(--slate)", fontSize: "0.75rem", textDecoration: "underline", cursor: "pointer", marginLeft: 4 }}>Clear All</button>
                  </>
                ) : (
                  <span style={{ fontSize: "0.8rem", color: "var(--slate)" }}>Showing all {filteredPapers.length} matching papers.</span>
                )}
              </div>
            </div>
          </div>
          
          <DataTable
            key={`${selectedYear}-${selectedTech}-${selectedQuality}`}
            data={filteredPapers}
            columns={paperColumns}
            pageSize={10}
            defaultSortKey="citations"
            defaultSortDir="desc"
            onRowClick={(row) => router.push(`/papers/${encodeURIComponent(row.id)}`)}
          />
        </div>

        {/* Identified Research Gaps (Moved to bottom of main column) */}
        {data.top_gaps && data.top_gaps.length > 0 && (
          <div className="glass" style={{ padding: "2rem", marginBottom: "2rem" }}>
            <h3 style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)", marginBottom: "2rem", display: "flex", alignItems: "center", gap: 10 }}>
              <AlertTriangle size={26} color="#f43f5e" /> Identified Research Gaps & Critical Challenges
              <span style={{ fontSize: "0.9rem", fontWeight: 500, color: "var(--slate)", marginLeft: "auto", background: "rgba(244, 63, 94, 0.1)", padding: "4px 12px", borderRadius: 20 }}>
                {(data.gaps_total ?? data.top_gaps.length).toLocaleString()} gaps identified
              </span>
            </h3>
            
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(320px, 1fr))", gap: "1.25rem" }}>
              {data.top_gaps.slice(0, gapsShown).map((gap: any, idx: number) => (
                <div key={idx} style={{ padding: "1.25rem", borderRadius: "12px", backgroundColor: "rgba(244, 63, 94, 0.03)", border: "1px solid rgba(244, 63, 94, 0.14)", borderTop: "4px solid #f43f5e", display: "flex", flexDirection: "column", gap: 10, transition: "all 0.2s", cursor: "default" }} onMouseEnter={(e) => e.currentTarget.style.transform = "translateY(-2px)"} onMouseLeave={(e) => e.currentTarget.style.transform = "translateY(0)"}>
                  <p style={{ fontSize: "0.95rem", color: "var(--ink)", lineHeight: 1.6, fontWeight: 500 }}>{gap.gap_description}</p>
                  <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.78rem", color: "var(--slate)", marginTop: "auto", paddingTop: 8, borderTop: "1px solid rgba(0,0,0,0.05)" }}>
                    <FileText size={14} color="var(--slate)" />
                    <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", fontStyle: "italic" }} title={gap.paper_title}>Source: {gap.paper_title}</span>
                  </div>
                </div>
              ))}
            </div>
            {data.top_gaps.length > gapsShown && (
              <div style={{ display: "flex", justifyContent: "center", marginTop: "1.5rem" }}>
                <button className="btn btn-ghost" onClick={() => setGapsShown((n) => n + 9)}>
                  Show more gaps ({data.top_gaps.length - gapsShown} remaining)
                </button>
              </div>
            )}
            {(data.gaps_total ?? 0) > data.top_gaps.length && gapsShown >= data.top_gaps.length && (
              <p style={{ textAlign: "center", marginTop: "1rem", fontSize: "0.82rem", color: "var(--slate)" }}>
                Showing the {data.top_gaps.length} most-cited gaps of {data.gaps_total.toLocaleString()}.
              </p>
            )}
          </div>
        )}

      </div>
    </motion.div>
  );
}
