"use client";
import SafeImg from "@/components/SafeImg";

import { useEffect, useState, useMemo } from "react";
import { apiFetch } from "../../lib/api";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Search, Activity, GraduationCap, BookOpen, Award, TrendingUp, Filter, Users, Zap, ArrowRight, Layers } from "lucide-react";
import DataTable, { Column } from "../../components/DataTable";
import { INSTITUTE_LOGOS } from "../../lib/logos";

export default function ScholarsPage() {
  const [scholars, setScholars] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [globalStats, setGlobalStats] = useState<any>({});
  const [selectedInstitution, setSelectedInstitution] = useState<string>("");
  const [selectedTopic, setSelectedTopic] = useState("");
  const [institutions, setInstitutions] = useState<{slug: string, name: string}[]>([]);
  const [topics, setTopics] = useState<{slug: string, name: string}[]>([]);
  const [totalCountFromServer, setTotalCountFromServer] = useState(0);
  const [sortKey, setSortKey] = useState("total_citations");
  const [sortDir, setSortDir] = useState("desc");
  const router = useRouter();

  useEffect(() => {
    apiFetch("/api/stats/global").then(setGlobalStats).catch(console.error);
  }, []);

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedQuery(query);
    }, 400);
    return () => clearTimeout(handler);
  }, [query]);

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      try {
        const [{ total, scholars }, instRes, topicsRes] = await Promise.all([
          apiFetch(`/api/scholars?search=${encodeURIComponent(debouncedQuery)}&institution=${encodeURIComponent(selectedInstitution)}&topic=${encodeURIComponent(selectedTopic)}&sort=${sortKey}&dir=${sortDir}&limit=1000`),
          apiFetch("/api/institutions"),
          apiFetch("/api/topics")
        ]);
        setScholars(scholars || []);
        setTotalCountFromServer(total || 0);
        setInstitutions(instRes || []);
        setTopics(topicsRes || []);
      } catch (err) {
        console.error("Failed to load scholars:", err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [debouncedQuery, selectedInstitution, selectedTopic, sortKey, sortDir]);

  const displayedCount = totalCountFromServer;

  const stats = useMemo(() => {
    if (!scholars.length) return { topHIndex: 0 };
    return {
      topHIndex: Math.max(...scholars.map(s => s.h_index || 0)),
    };
  }, [scholars]);

  const getInstitutionDetails = (row: any) => {
    const affil = row.affiliation || "";
    let logoUrl: string | null = null;
    let instName = affil;
    
    const isBauFaculty = row.is_bau_faculty === 1;
    const slug = row.institution_slug as string | null;

    if (isBauFaculty) {
      logoUrl = INSTITUTE_LOGOS["bau"];
      instName = affil || "Bangladesh Agricultural University";
    } else {
      if (slug && slug !== "bau" && INSTITUTE_LOGOS[slug]) {
        logoUrl = INSTITUTE_LOGOS[slug];
      }
      instName = instName || "Unknown Affiliation";
    }
    return { logoUrl, instName, isBau: isBauFaculty };
  };

  const getRankBadge = (visualRank: number) => {
    if (visualRank === 1) return (
      <div style={{
        display: "flex", alignItems: "center", justifyContent: "center",
        width: 40, height: 40, borderRadius: "50%",
        background: "linear-gradient(135deg, #fef08a 0%, #f59e0b 100%)",
        color: "#78350f", fontWeight: 900, fontSize: "1.1rem",
        boxShadow: "0 4px 14px rgba(245,158,11,0.5), inset 0 2px 4px rgba(255,255,255,0.8)",
        border: "2px solid rgba(255,255,255,1)",
        position: "relative",
        textShadow: "0 1px 1px rgba(255,255,255,0.5)"
      }}>1</div>
    );
    if (visualRank === 2) return (
      <div style={{
        display: "flex", alignItems: "center", justifyContent: "center",
        width: 38, height: 38, borderRadius: "50%",
        background: "linear-gradient(135deg, #f1f5f9 0%, #cbd5e1 100%)",
        color: "#334155", fontWeight: 900, fontSize: "1rem",
        boxShadow: "0 4px 12px rgba(148,163,184,0.4), inset 0 2px 4px rgba(255,255,255,0.8)",
        border: "2px solid rgba(255,255,255,1)",
      }}>2</div>
    );
    if (visualRank === 3) return (
      <div style={{
        display: "flex", alignItems: "center", justifyContent: "center",
        width: 38, height: 38, borderRadius: "50%",
        background: "linear-gradient(135deg, #fcd34d 0%, #d97706 100%)",
        color: "#78350f", fontWeight: 900, fontSize: "1rem",
        boxShadow: "0 4px 12px rgba(217,119,6,0.4), inset 0 2px 4px rgba(255,255,255,0.8)",
        border: "2px solid rgba(255,255,255,1)",
      }}>3</div>
    );
    return (
      <div style={{
        display: "flex", alignItems: "center", justifyContent: "center",
        width: 34, height: 34, borderRadius: "10px",
        background: "var(--slate-light)", color: "var(--slate-dark)",
        fontWeight: 800, fontSize: "0.9rem",
        fontFamily: "'Inter', sans-serif",
        border: "1px solid var(--glass-border)",
        boxShadow: "inset 0 1px 0 rgba(255,255,255,0.6)"
      }}>
        {visualRank}
      </div>
    );
  };

  const columns: Column<any>[] = [
    {
      key: "rank",
      label: "Rank",
      width: "80px",
      sortable: false,
      render: (_row: any, index: number) => getRankBadge(index + 1),
    },
    {
      key: "name",
      label: "Scholar",
      render: (row) => {
        const { logoUrl, instName } = getInstitutionDetails(row);
        return (
          <div style={{ display: "flex", alignItems: "center", gap: "16px", padding: "8px 0" }}>
            <div style={{
              width: 48, height: 48, borderRadius: "50%",
              background: "linear-gradient(135deg, #f1f5f9, #e2e8f0)",
              display: "flex", alignItems: "center", justifyContent: "center",
              color: "var(--slate-dark)", fontWeight: 800, fontSize: "1.2rem",
              overflow: "hidden", border: "3px solid white",
              boxShadow: "0 4px 10px rgba(0,0,0,0.06)", flexShrink: 0,
            }}>
              {row.photo_url ? (
                <SafeImg src={row.photo_url} alt={row.name} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
              ) : (
                row.name.charAt(0).toUpperCase()
              )}
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: "6px", minWidth: 0 }}>
              <span style={{ fontWeight: 800, color: "var(--ink)", fontSize: "1.05rem", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", letterSpacing: "-0.01em" }}>{row.name}</span>
              {logoUrl ? (
                <div style={{ display: "flex", alignItems: "center", gap: "6px", fontSize: "0.75rem", color: "var(--slate-dark)", fontWeight: 700, background: "rgba(241,245,249,0.8)", padding: "3px 10px 3px 6px", borderRadius: "20px", width: "fit-content", border: "1px solid rgba(226,232,240,0.8)", backdropFilter: "blur(4px)" }}>
                  <SafeImg src={logoUrl} alt={instName} style={{ width: 14, height: 14, objectFit: "contain", mixBlendMode: "multiply" }} />
                  <span style={{ whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", maxWidth: "220px" }}>{instName}</span>
                </div>
              ) : (
                <span style={{ fontSize: "0.75rem", color: "var(--slate)", maxWidth: "250px", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", fontWeight: 600 }}>
                  {instName || "Unknown Affiliation"}
                </span>
              )}
            </div>
          </div>
        );
      }
    },
    {
      key: "total_papers",
      label: "Papers",
      width: "120px",
      render: (row) => (
        <div style={{ display: "flex", alignItems: "center", gap: "8px", fontWeight: 800, color: "var(--slate-dark)", fontSize: "1rem" }}>
          <div style={{ padding: "6px", background: "var(--slate-light)", borderRadius: "8px", display: "flex", alignItems: "center" }}>
             <BookOpen size={14} style={{ color: "var(--slate)", flexShrink: 0 }} />
          </div>
          <span>{(row.total_papers || 0).toLocaleString()}</span>
        </div>
      )
    },
    {
      key: "total_citations",
      label: "Citations",
      width: "130px",
      render: (row) => (
        <div style={{ display: "flex", alignItems: "center", gap: "8px", fontWeight: 800, color: "var(--ink)", fontSize: "1.05rem" }}>
          <div style={{ padding: "6px", background: "var(--green-light)", borderRadius: "8px", display: "flex", alignItems: "center" }}>
             <Award size={14} style={{ color: "var(--green-mid)", flexShrink: 0 }} />
          </div>
          <span>{(row.total_citations || 0).toLocaleString()}</span>
        </div>
      )
    },
    {
      key: "h_index",
      label: "H-Index",
      width: "100px",
      render: (row) => (
        <div style={{
          display: "inline-flex", alignItems: "center", justifyContent: "center",
          minWidth: 42, height: 32, padding: "0 12px",
          background: row.h_index >= 20 ? "linear-gradient(135deg, #059669, #10b981)" : row.h_index >= 10 ? "linear-gradient(135deg, #0284c7, #38bdf8)" : "var(--slate-light)",
          color: row.h_index >= 10 ? "white" : "var(--slate-dark)",
          borderRadius: "10px", fontWeight: 900, fontSize: "1.05rem",
          boxShadow: row.h_index >= 10 ? "0 4px 12px rgba(0,0,0,0.15)" : "inset 0 1px 0 rgba(255,255,255,0.6)",
          border: row.h_index >= 10 ? "1px solid rgba(255,255,255,0.2)" : "1px solid var(--glass-border)",
          textShadow: row.h_index >= 10 ? "0 1px 2px rgba(0,0,0,0.2)" : "none"
        }}>
          {row.h_index || "–"}
        </div>
      )
    },
    {
      key: "topic_count",
      label: "Topics",
      width: "100px",
      render: (row) => (
        <div style={{ display: "flex", alignItems: "center", gap: "8px", fontWeight: 800, color: "var(--slate-dark)", fontSize: "1.05rem" }}>
          <div style={{ padding: "6px", background: "rgba(147, 51, 234, 0.1)", borderRadius: "8px", display: "flex", alignItems: "center" }}>
             <Layers size={14} style={{ color: "#9333ea", flexShrink: 0 }} />
          </div>
          <span>{(row.topic_count || 0)}</span>
        </div>
      )
    },
    {
      key: "velocity_score",
      label: "Velocity",
      width: "180px",
      render: (row) => {
        const vel = row.velocity_score || 0;
        const pct = Math.min(100, Math.max(3, vel * 3));
        const isHot = vel > 10;
        const isWarm = vel > 0;
        return (
          <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
            <div style={{
              display: "flex", alignItems: "center", justifyContent: "center",
              width: 28, height: 28, borderRadius: "50%",
              background: isHot ? "rgba(5,150,105,0.1)" : isWarm ? "rgba(59,130,246,0.1)" : "var(--slate-light)",
            }}>
              <Zap size={14} style={{ color: isHot ? "#059669" : isWarm ? "#3b82f6" : "var(--slate)", flexShrink: 0 }} />
            </div>
            <span style={{
              color: isHot ? "#059669" : isWarm ? "#2563eb" : "var(--slate)",
              fontWeight: 800, fontSize: "0.95rem", width: "36px", flexShrink: 0,
            }}>
              {vel.toFixed(1)}
            </span>
            <div style={{ flex: 1, height: "8px", background: "var(--slate-light)", borderRadius: "99px", overflow: "hidden", minWidth: "50px", boxShadow: "inset 0 1px 2px rgba(0,0,0,0.05)" }}>
              <div style={{
                height: "100%", width: `${pct}%`,
                background: isHot
                  ? "linear-gradient(90deg, #10b981 0%, #059669 100%)"
                  : isWarm
                    ? "linear-gradient(90deg, #60a5fa 0%, #3b82f6 100%)"
                    : "var(--slate)",
                borderRadius: "99px",
                boxShadow: isHot ? "0 0 8px rgba(16,185,129,0.6)" : "none",
              }} />
            </div>
          </div>
        );
      }
    },
    {
      key: "actions",
      label: "Profile",
      sortable: false,
      width: "130px",
      render: (row) => (
        <button
          aria-label={`View profile of ${row.name}`}
          onClick={(e) => { e.stopPropagation(); router.push(`/scholars/${row.id}`); }}
          style={{
            display: "inline-flex", alignItems: "center", gap: "6px",
            padding: "8px 16px", borderRadius: "24px",
            background: "linear-gradient(135deg, var(--green-light), rgba(16,185,129,0.15))", 
            color: "var(--green-dark)",
            border: "1px solid rgba(16,185,129,0.3)",
            fontSize: "0.85rem", fontWeight: 800, cursor: "pointer",
            transition: "all 0.25s ease",
            whiteSpace: "nowrap",
            boxShadow: "0 2px 6px rgba(16,185,129,0.1)"
          }}
          onMouseEnter={e => { (e.currentTarget as HTMLButtonElement).style.background = "linear-gradient(135deg, var(--green-mid), var(--green-dark))"; (e.currentTarget as HTMLButtonElement).style.color = "white"; (e.currentTarget as HTMLButtonElement).style.transform = "translateY(-1px)"; (e.currentTarget as HTMLButtonElement).style.boxShadow = "0 4px 12px rgba(16,185,129,0.3)"; }}
          onMouseLeave={e => { (e.currentTarget as HTMLButtonElement).style.background = "linear-gradient(135deg, var(--green-light), rgba(16,185,129,0.15))"; (e.currentTarget as HTMLButtonElement).style.color = "var(--green-dark)"; (e.currentTarget as HTMLButtonElement).style.transform = "none"; (e.currentTarget as HTMLButtonElement).style.boxShadow = "0 2px 6px rgba(16,185,129,0.1)"; }}
        >
          View Profile <ArrowRight size={14} />
        </button>
      )
    }
  ];

  return (
    <motion.div className="fade-in" initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ display: "flex", flexDirection: "column", gap: "2rem", paddingBottom: "2rem" }}>

      <header style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div style={{ display: "inline-flex", alignItems: "center", gap: "8px", background: "var(--green-light)", color: "var(--green-dark)", padding: "6px 14px", borderRadius: "20px", fontSize: "0.82rem", fontWeight: 700, width: "fit-content", boxShadow: "var(--shadow-xs)", border: "1px solid rgba(5,150,105,0.15)" }}>
          <GraduationCap size={13} /> Academic Personnel
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", flexWrap: "wrap", gap: "2rem" }}>
          <div>
            <h1 style={{ fontSize: "clamp(2rem, 4vw, 3rem)", fontWeight: 900, color: "var(--ink)", letterSpacing: "-0.04em", lineHeight: 1.1, marginBottom: "0.5rem" }}>
              Scholars Directory
            </h1>
            <p style={{ color: "var(--slate)", fontSize: "1.05rem", maxWidth: "650px", lineHeight: 1.6 }}>
              Comprehensive index of academic researchers, professors, and personnel driving innovation. Browse profiles, impact metrics, and citation velocities.
            </p>
          </div>

          <div style={{ display: "flex", gap: "0.875rem" }}>
            <div style={{
              padding: "0.875rem 1.25rem", background: "var(--surface)",
              border: "1px solid var(--glass-border)", borderRadius: "14px",
              boxShadow: "var(--shadow-sm)", minWidth: "130px",
            }}>
              <div style={{ fontSize: "0.7rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.06em", display: "flex", alignItems: "center", gap: "5px" }}>
                <Users size={10} /> Total Scholars
              </div>
              <div style={{ fontSize: "1.75rem", fontWeight: 900, color: "var(--ink)", lineHeight: 1.1, marginTop: "4px", fontVariantNumeric: "tabular-nums" }}>
                {loading ? (
                  <span style={{ display: "inline-block", width: 60, height: 28, background: "var(--slate-light)", borderRadius: 6, animation: "skeleton-wave 1.6s ease-in-out infinite" }} />
                ) : (
                  displayedCount.toLocaleString()
                )}
              </div>
            </div>
            <div style={{
              padding: "0.875rem 1.25rem", background: "var(--surface)",
              border: "1px solid var(--glass-border)", borderRadius: "14px",
              boxShadow: "var(--shadow-sm)", minWidth: "110px",
            }}>
              <div style={{ fontSize: "0.7rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.06em", display: "flex", alignItems: "center", gap: "5px" }}>
                <Award size={10} /> Top H-Index
              </div>
              <div style={{ fontSize: "1.75rem", fontWeight: 900, color: "var(--green-mid)", lineHeight: 1.1, marginTop: "4px", fontVariantNumeric: "tabular-nums" }}>
                {loading ? (
                  <span style={{ display: "inline-block", width: 40, height: 28, background: "var(--slate-light)", borderRadius: 6, animation: "skeleton-wave 1.6s ease-in-out infinite" }} />
                ) : (
                  stats.topHIndex
                )}
              </div>
            </div>
          </div>
        </div>
      </header>

      <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem", marginTop: "1rem" }}>

        <div className="glass" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "1rem", padding: "0.875rem 1.5rem", borderRadius: "14px" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "1rem", flexWrap: "wrap" }}>
            <h2 style={{ fontSize: "1.2rem", fontWeight: 800, color: "var(--ink)", display: "flex", alignItems: "center", gap: "8px" }}>
              <Users size={18} color="var(--green-mid)" /> Global Directory
            </h2>
            <div style={{ width: 1, height: 20, background: "var(--glass-border)" }} />

            <label htmlFor="institution-filter" style={{ display: "none" }}>Filter by institution</label>
            <select
              id="institution-filter"
              value={selectedInstitution}
              onChange={(e) => setSelectedInstitution(e.target.value)}
              style={{
                padding: "8px 12px", borderRadius: "20px", fontSize: "0.8rem", fontWeight: 700, 
                border: "1px solid", cursor: "pointer", outline: "none",
                background: selectedInstitution ? "var(--green-light)" : "var(--surface)",
                borderColor: selectedInstitution ? "var(--green-mid)" : "var(--glass-border)",
                color: selectedInstitution ? "var(--green-dark)" : "var(--slate-dark)",
              }}
            >
              <option value="">🌍 All Institutions</option>
              {/* L2: key added to separator option */}
              <option key="sep" disabled>──────────</option>
              {[
                ...institutions.filter(i => i.slug === "bau" || i.slug === "brri"),
                ...institutions.filter(i => i.slug !== "bau" && i.slug !== "brri"),
              ].map(i => (
                <option key={i.slug} value={i.slug}>{i.name}</option>
              ))}
            </select>

            <label htmlFor="topic-filter" style={{ display: "none" }}>Filter by topic</label>
            <select
              id="topic-filter"
              value={selectedTopic}
              onChange={(e) => setSelectedTopic(e.target.value)}
              style={{
                padding: "8px 12px", borderRadius: "20px", fontSize: "0.8rem", fontWeight: 700,
                border: "1px solid", cursor: "pointer", outline: "none",
                background: selectedTopic ? "rgba(147, 51, 234, 0.1)" : "var(--surface)",
                borderColor: selectedTopic ? "#9333ea" : "var(--glass-border)",
                color: selectedTopic ? "#7e22ce" : "var(--slate-dark)",
              }}
            >
              <option value="">All Topics</option>
              {topics.map(t => (
                <option key={t.slug} value={t.slug}>{t.name}</option>
              ))}
            </select>

            {/* Live row count badge */}
            {!loading && (
              <span style={{ fontSize: "0.75rem", color: "var(--slate)", fontWeight: 600 }}>
                {displayedCount.toLocaleString()} scholars
              </span>
            )}
          </div>

          {/* Search — L1: label associated via htmlFor */}
          <label htmlFor="scholar-search" style={{ display: "none" }}>Search scholars</label>
          <div className="search-bar" style={{ width: "100%", maxWidth: "340px", background: "white" }}>
            <Search size={16} style={{ color: "var(--slate)", flexShrink: 0 }} aria-hidden="true" />
            <input
              id="scholar-search"
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search by name or affiliation..."
              style={{ width: "100%" }}
            />
          </div>
        </div>

        {/* Data Table */}
        <div className="glass" style={{ overflow: "hidden", borderRadius: "14px" }}>
          {loading ? (
            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "8rem 0", gap: "1rem" }}>
              {/* L5: replaced animate-spin (Tailwind class) with inline CSS animation */}
              <Activity size={32} color="var(--green-mid)" style={{ animation: "spin 1s linear infinite" }} />
              <span style={{ fontSize: "0.85rem", color: "var(--slate)", fontWeight: 600 }}>Loading scholars…</span>
            </div>
          ) : (
            <DataTable
              data={scholars}
              columns={columns}
              pageSize={15}
              defaultSortKey="total_citations"
              defaultSortDir="desc"
              onRowClick={(row) => router.push(`/scholars/${row.id}`)}
            />
          )}
        </div>
      </div>
    </motion.div>
  );
}
