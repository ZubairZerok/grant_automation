"use client";
import SafeImg from "@/components/SafeImg";

import { useEffect, useState, useMemo } from "react";
import { apiFetch } from "../../lib/api";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Activity, Search, Landmark, Award, BookOpen, TrendingUp, TrendingDown, ChevronRight, Globe, Building2, Users, ArrowRight } from "lucide-react";
import DataTable, { Column } from "../../components/DataTable";
import { INSTITUTE_LOGOS } from "../../lib/logos";

export default function InstitutionsPage() {
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [globalStats, setGlobalStats] = useState<any>({});
  const router = useRouter();

  useEffect(() => {
    apiFetch("/api/stats/global").then(setGlobalStats).catch(console.error);
  }, []);

  useEffect(() => {
    apiFetch("/api/institutions")
      .then((res) => {
        const processed = (res || []).map((row: any) => {
          const recent = Number(row.recent_papers || 0);
          const prior = Number(row.prior_papers || 0);
          const denominator = prior === 0 ? 1 : prior;
          let growth = ((recent - prior) / denominator) * 100;
          if (!isFinite(growth)) growth = 0;
          return { ...row, growth };
        });
        setData(processed);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  // Filter data by search query
  const filteredData = useMemo(() => {
    const q = searchQuery.toLowerCase().trim();
    if (!q) return data;
    return data.filter(
      (item) =>
        item.name?.toLowerCase().includes(q) ||
        item.type?.toLowerCase().includes(q) ||
        item.ror?.toLowerCase().includes(q)
    );
  }, [data, searchQuery]);

  // Correct active count = institutions returned by API (those with papers)
  const activeCount = data.length;

  // Top stats — use globalStats for unique counts to match dashboard
  // (summing per-institution would double-count papers linked to multiple institutions)
  const aggStats = useMemo(() => {
    return {
      totalPapers: globalStats?.total_papers || 0,
      totalCitations: globalStats?.total_citations || 0,
      totalResearchers: globalStats?.total_authors || 0,
    };
  }, [globalStats]);

  const top3Data = useMemo(() => {
    if (data.length === 0) return [];
    return [...data].sort((a, b) => (b.total_papers || 0) - (a.total_papers || 0)).slice(0, 3);
  }, [data]);

  const containerVariants = {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren: 0.08 } },
  };

  const itemVariants = {
    hidden: { y: 20, opacity: 0 },
    show: { y: 0, opacity: 1, transition: { type: "spring" as const, stiffness: 120 } },
  };

  const rankColors = [
    { border: "#f59e0b", gradient: "linear-gradient(90deg, #f59e0b, #fbbf24)", badge: "linear-gradient(135deg, #fbbf24, #f59e0b)", glow: "rgba(245,158,11,0.12)", label: "#78350f" },
    { border: "#94a3b8", gradient: "linear-gradient(90deg, #94a3b8, #e2e8f0)", badge: "linear-gradient(135deg, #e2e8f0, #94a3b8)", glow: "rgba(148,163,184,0.12)", label: "#1e293b" },
    { border: "#d97706", gradient: "linear-gradient(90deg, #d97706, #fcd34d)", badge: "linear-gradient(135deg, #fcd34d, #d97706)", glow: "rgba(217,119,6,0.12)", label: "#78350f" },
  ];
  const rankLabels = ["🥇", "🥈", "🥉"];

  const columns: Column<any>[] = [
    {
      key: "name",
      label: "Institution",
      render: (row) => {
        const logo =
          INSTITUTE_LOGOS[row.slug] ||
          `https://ui-avatars.com/api/?name=${encodeURIComponent(row.name)}&background=059669&color=fff&bold=true`;
        return (
          <div style={{ display: "flex", alignItems: "center", gap: "16px", padding: "8px 0" }}>
            <div style={{ position: "relative", width: 52, height: 52, flexShrink: 0 }}>
              <SafeImg
                src={logo}
                alt={row.name}
                style={{
                  width: "100%", height: "100%", borderRadius: "12px",
                  objectFit: "cover", border: "2px solid white",
                  backgroundColor: "#fff", boxShadow: "0 4px 12px rgba(0,0,0,0.08)",
                  position: "relative", zIndex: 2
                }}
              />
              <div style={{ position: "absolute", inset: 0, borderRadius: "12px", background: "inherit", filter: "blur(8px)", opacity: 0.5, zIndex: 1 }} />
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: "6px", minWidth: 0 }}>
              <span style={{ fontWeight: 800, color: "var(--ink)", fontSize: "1.05rem", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", letterSpacing: "-0.01em" }}>{row.name}</span>
              <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "wrap" }}>
                {row.type && (
                  <span style={{ fontSize: "0.72rem", backgroundColor: "rgba(241,245,249,0.8)", color: "var(--slate-dark)", padding: "3px 10px", borderRadius: "14px", fontWeight: 700, display: "inline-flex", alignItems: "center", gap: "4px", border: "1px solid rgba(226,232,240,0.8)", backdropFilter: "blur(4px)", whiteSpace: "nowrap" }}>
                    <Building2 size={11} style={{ color: "var(--slate)" }} /> {row.type}
                  </span>
                )}
                {row.ror && (
                  <span style={{ fontSize: "0.72rem", color: "var(--slate)", fontFamily: "monospace", display: "inline-flex", alignItems: "center", gap: "4px", fontWeight: 600, backgroundColor: "var(--slate-light)", padding: "3px 10px", borderRadius: "14px" }}>
                    <Globe size={11} /> {row.ror}
                  </span>
                )}
              </div>
            </div>
          </div>
        );
      },
    },
    {
      key: "total_papers",
      label: "Joint Papers",
      width: "140px",
      render: (row) => (
        <div style={{ display: "flex", alignItems: "center", gap: "8px", fontWeight: 800, color: "var(--slate-dark)", fontSize: "1.05rem" }}>
          <div style={{ padding: "6px", background: "var(--slate-light)", borderRadius: "8px", display: "flex", alignItems: "center" }}>
            <BookOpen size={14} style={{ color: "var(--slate)", flexShrink: 0 }} />
          </div>
          {(row.total_papers || 0).toLocaleString()}
        </div>
      ),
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
          {(row.total_citations || 0).toLocaleString()}
        </div>
      ),
    },
    {
      key: "researcher_count",
      label: "Researchers",
      width: "140px",
      render: (row) => (
        <div style={{ display: "flex", alignItems: "center", gap: "8px", fontWeight: 800, color: "var(--slate-dark)", fontSize: "1.05rem" }}>
          <div style={{ padding: "6px", background: "rgba(59,130,246,0.1)", borderRadius: "8px", display: "flex", alignItems: "center" }}>
            <Users size={14} style={{ color: "#3b82f6", flexShrink: 0 }} />
          </div>
          {(row.researcher_count || 0).toLocaleString()}
        </div>
      ),
    },
    { key: "topic_count", label: "Topics", width: "90px" },
    {
      key: "growth",
      label: "Growth (5yr)",
      width: "140px",
      render: (row) => {
        const growth = Number(row.growth) || 0;
        if (growth > 0) {
          return (
            <span style={{ color: "#059669", backgroundColor: "#ecfdf5", fontWeight: 800, padding: "5px 12px", borderRadius: "14px", fontSize: "0.8rem", display: "inline-flex", alignItems: "center", gap: 5, border: "1px solid rgba(5,150,105,0.2)", boxShadow: "0 2px 6px rgba(5,150,105,0.1)" }}>
              <TrendingUp size={14} /> +{growth.toFixed(0)}%
            </span>
          );
        } else if (growth < 0) {
          return (
            <span style={{ color: "#e11d48", backgroundColor: "#fff1f2", fontWeight: 800, padding: "5px 12px", borderRadius: "14px", fontSize: "0.8rem", display: "inline-flex", alignItems: "center", gap: 5, border: "1px solid rgba(225,29,72,0.2)", boxShadow: "0 2px 6px rgba(225,29,72,0.1)" }}>
              <TrendingDown size={14} /> {growth.toFixed(0)}%
            </span>
          );
        } else {
          return (
            <span style={{ color: "var(--slate-dark)", backgroundColor: "var(--slate-light)", fontWeight: 800, padding: "5px 12px", borderRadius: "14px", fontSize: "0.8rem", display: "inline-flex", alignItems: "center", gap: 5, border: "1px solid rgba(148,163,184,0.2)" }}>
              ━ 0%
            </span>
          );
        }
      },
    },
    {
      key: "actions",
      label: "Profile",
      sortable: false,
      width: "130px",
      render: (row) => (
        <button
          onClick={(e) => { e.stopPropagation(); router.push(`/institutions/${row.slug}`); }}
          style={{
            display: "inline-flex", alignItems: "center", gap: "6px",
            padding: "8px 16px", borderRadius: "24px",
            background: "linear-gradient(135deg, var(--green-light), rgba(16,185,129,0.15))", 
            color: "var(--green-dark)",
            border: "1px solid rgba(16,185,129,0.3)",
            fontSize: "0.85rem", fontWeight: 800, cursor: "pointer",
            transition: "all 0.25s ease", whiteSpace: "nowrap",
            boxShadow: "0 2px 6px rgba(16,185,129,0.1)"
          }}
          onMouseEnter={e => { (e.currentTarget as HTMLButtonElement).style.background = "linear-gradient(135deg, var(--green-mid), var(--green-dark))"; (e.currentTarget as HTMLButtonElement).style.color = "white"; (e.currentTarget as HTMLButtonElement).style.transform = "translateY(-1px)"; (e.currentTarget as HTMLButtonElement).style.boxShadow = "0 4px 12px rgba(16,185,129,0.3)"; }}
          onMouseLeave={e => { (e.currentTarget as HTMLButtonElement).style.background = "linear-gradient(135deg, var(--green-light), rgba(16,185,129,0.15))"; (e.currentTarget as HTMLButtonElement).style.color = "var(--green-dark)"; (e.currentTarget as HTMLButtonElement).style.transform = "none"; (e.currentTarget as HTMLButtonElement).style.boxShadow = "0 2px 6px rgba(16,185,129,0.1)"; }}
        >
          View Profile <ArrowRight size={14} />
        </button>
      ),
    },
  ];

  return (
    <motion.div className="fade-in" initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ display: "flex", flexDirection: "column", gap: "2.5rem", paddingBottom: "3rem" }}>

      {/* Header */}
      <header style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div style={{ display: "inline-flex", alignItems: "center", gap: "8px", background: "var(--green-light)", color: "var(--green-dark)", padding: "6px 14px", borderRadius: "20px", fontSize: "0.82rem", fontWeight: 700, width: "fit-content", border: "1px solid rgba(5,150,105,0.15)" }}>
          <Landmark size={13} /> Global Partner Network
        </div>
        <h1 style={{ fontSize: "clamp(2rem, 4vw, 3rem)", fontWeight: 900, color: "var(--ink)", letterSpacing: "-0.04em", lineHeight: 1.1 }}>
          Partner Institutions
        </h1>
        <p style={{ color: "var(--slate)", fontSize: "1.05rem", maxWidth: "650px", lineHeight: 1.6 }}>
          A comprehensive index of global and domestic institutions actively collaborating in research. Discover impactful partnerships and joint innovation.
        </p>
      </header>

      {/* Metric Dashboard — all counts synced with fetched data */}
      <motion.div className="grid-4" variants={containerVariants} initial="hidden" animate="show">
        <motion.div className="stat-card" variants={itemVariants} style={{ background: "linear-gradient(135deg, #ffffff, #f8fafc)", border: "1px solid var(--glass-border)" }}>
          <div className="stat-icon" style={{ background: "#ecfdf5", color: "#059669" }}><Landmark size={18} /></div>
          <div className="stat-label">Active Partners</div>
          {/* Uses data.length — matches actual institutions with papers */}
          <div className="stat-value">{loading ? "..." : activeCount.toLocaleString()}</div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants} style={{ background: "linear-gradient(135deg, #ffffff, #f8fafc)", border: "1px solid var(--glass-border)" }}>
          <div className="stat-icon" style={{ background: "#eff6ff", color: "#2563eb" }}><BookOpen size={18} /></div>
          <div className="stat-label">Total Publications</div>
          <div className="stat-value">{loading ? "..." : aggStats.totalPapers.toLocaleString()}</div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants} style={{ background: "linear-gradient(135deg, #ffffff, #f8fafc)", border: "1px solid var(--glass-border)" }}>
          <div className="stat-icon" style={{ background: "#fffbeb", color: "#d97706" }}><Award size={18} /></div>
          <div className="stat-label">Total Citations</div>
          <div className="stat-value">{loading ? "..." : aggStats.totalCitations.toLocaleString()}</div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants} style={{ background: "linear-gradient(135deg, #ffffff, #f8fafc)", border: "1px solid var(--glass-border)" }}>
          <div className="stat-icon" style={{ background: "#f0fdf4", color: "#16a34a" }}><Users size={18} /></div>
          <div className="stat-label">Total Researchers</div>
          <div className="stat-value">{loading ? "..." : aggStats.totalResearchers.toLocaleString()}</div>
        </motion.div>
      </motion.div>

      {/* Top 3 Partners */}
      {!loading && top3Data.length > 0 && (
        <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
          <h2 style={{ fontSize: "1.35rem", fontWeight: 800, color: "var(--ink)", display: "flex", alignItems: "center", gap: "10px" }}>
            <Award size={20} color="var(--green-mid)" /> Leading Research Partners
          </h2>
          <div className="grid-3">
            {top3Data.map((item, index) => {
              const logo = INSTITUTE_LOGOS[item.slug] || `https://ui-avatars.com/api/?name=${encodeURIComponent(item.name)}&background=059669&color=fff&bold=true`;
              const rc = rankColors[index];
              return (
                <motion.div
                  key={item.slug}
                  whileHover={{ y: -8, boxShadow: `0 24px 48px ${rc.glow}, 0 4px 12px rgba(0,0,0,0.08)` }}
                  transition={{ type: "spring", stiffness: 300, damping: 20 }}
                  onClick={() => router.push(`/institutions/${item.slug}`)}
                  style={{
                    background: "linear-gradient(180deg, rgba(255,255,255,0.98) 0%, rgba(248,250,252,0.9) 100%)",
                    border: `1px solid ${rc.border}40`,
                    borderRadius: "20px", padding: "1.75rem", display: "flex",
                    flexDirection: "column", gap: "1.25rem", cursor: "pointer",
                    boxShadow: "0 12px 24px rgba(0,0,0,0.03), inset 0 2px 0 rgba(255,255,255,0.9)",
                    position: "relative", overflow: "hidden",
                    transformStyle: "preserve-3d"
                  }}
                >
                  {/* Top gradient accent strip */}
                  <div style={{ position: "absolute", top: 0, left: 0, width: "100%", height: "6px", background: rc.gradient }} />
                  {/* Background radial glow */}
                  <div style={{ position: "absolute", top: 0, right: 0, width: "150px", height: "150px", background: `radial-gradient(circle at top right, ${rc.border}20, transparent 70%)`, pointerEvents: "none" }} />

                  {/* Rank badge — top right */}
                  <div style={{
                    position: "absolute", top: "16px", right: "16px",
                    width: 38, height: 38, borderRadius: "50%",
                    background: rc.badge, color: rc.label,
                    display: "flex", alignItems: "center", justifyContent: "center",
                    fontSize: "1.1rem", fontWeight: 900,
                    boxShadow: `0 4px 12px ${rc.border}60, inset 0 2px 4px rgba(255,255,255,0.6)`,
                    border: "2px solid white", zIndex: 5,
                    textShadow: "0 1px 1px rgba(255,255,255,0.5)"
                  }}>
                    {rankLabels[index]}
                  </div>

                  <div style={{ display: "flex", alignItems: "flex-start", gap: "1.2rem", paddingRight: "3rem", position: "relative", zIndex: 2 }}>
                    <div style={{ position: "relative", width: 64, height: 64, flexShrink: 0 }}>
                      <SafeImg src={logo} alt={item.name} style={{ width: "100%", height: "100%", borderRadius: "14px", objectFit: "cover", border: "3px solid white", backgroundColor: "#fff", boxShadow: "0 8px 16px rgba(0,0,0,0.08)", position: "relative", zIndex: 2 }} />
                      <div style={{ position: "absolute", inset: 0, borderRadius: "14px", background: "inherit", filter: "blur(8px)", opacity: 0.5, zIndex: 1 }} />
                    </div>
                    <div style={{ flex: 1, minWidth: 0, paddingTop: "2px" }}>
                      <h3 style={{ fontSize: "1.15rem", fontWeight: 900, color: "var(--ink)", lineHeight: 1.3, marginBottom: "6px", overflow: "hidden", textOverflow: "ellipsis", display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical", letterSpacing: "-0.01em" }}>{item.name}</h3>
                      <span style={{ fontSize: "0.75rem", color: "var(--slate)", display: "inline-flex", alignItems: "center", gap: "6px", fontWeight: 700, background: "rgba(241,245,249,0.9)", padding: "4px 10px", borderRadius: "12px", border: "1px solid rgba(255,255,255,0.8)", boxShadow: "inset 0 1px 2px rgba(0,0,0,0.02)", backdropFilter: "blur(4px)" }}>
                        <Building2 size={11} style={{ color: rc.border }} /> {item.type || "Institution"}
                      </span>
                    </div>
                  </div>

                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1px 1fr 1px 1fr", alignItems: "center", background: "rgba(241,245,249,0.8)", padding: "14px 16px", borderRadius: "16px", border: "1px solid rgba(255,255,255,0.8)", boxShadow: "inset 0 2px 4px rgba(0,0,0,0.02)", position: "relative", zIndex: 2 }}>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: "1.3rem", fontWeight: 900, color: "var(--ink)", lineHeight: 1, fontVariantNumeric: "tabular-nums" }}>{(item.total_papers || 0).toLocaleString()}</div>
                      <div style={{ fontSize: "0.68rem", textTransform: "uppercase", color: "var(--slate-dark)", fontWeight: 800, letterSpacing: "0.06em", marginTop: "5px" }}>Papers</div>
                    </div>
                    <div style={{ width: 1, height: "32px", background: "rgba(148,163,184,0.2)" }} />
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: "1.3rem", fontWeight: 900, color: "var(--green-mid)", lineHeight: 1, fontVariantNumeric: "tabular-nums" }}>{(item.total_citations || 0).toLocaleString()}</div>
                      <div style={{ fontSize: "0.68rem", textTransform: "uppercase", color: "var(--slate-dark)", fontWeight: 800, letterSpacing: "0.06em", marginTop: "5px" }}>Citations</div>
                    </div>
                    <div style={{ width: 1, height: "32px", background: "rgba(148,163,184,0.2)" }} />
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: "1.3rem", fontWeight: 900, color: "#3b82f6", lineHeight: 1, fontVariantNumeric: "tabular-nums" }}>{(item.researcher_count || 0).toLocaleString()}</div>
                      <div style={{ fontSize: "0.68rem", textTransform: "uppercase", color: "var(--slate-dark)", fontWeight: 800, letterSpacing: "0.06em", marginTop: "5px" }}>Scholars</div>
                    </div>
                  </div>
                </motion.div>
              );
            })}
          </div>
        </div>
      )}

      {/* Directory Table */}
      <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "1rem" }}>
          <div>
            <h2 style={{ fontSize: "1.35rem", fontWeight: 800, color: "var(--ink)" }}>All Partners Directory</h2>
            {!loading && (
              <p style={{ fontSize: "0.8rem", color: "var(--slate)", fontWeight: 500, marginTop: "2px" }}>
                {filteredData.length.toLocaleString()} of {activeCount.toLocaleString()} institutions
              </p>
            )}
          </div>

          <div className="search-bar" style={{ width: "100%", maxWidth: "340px" }}>
            <Search size={16} style={{ color: "var(--slate)", flexShrink: 0 }} />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by name, type, or ROR..."
              style={{ width: "100%" }}
            />
          </div>
        </div>

        {loading ? (
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "6rem 0", gap: "1rem" }}>
            <Activity size={32} color="var(--green-mid)" className="animate-spin" />
            <span style={{ fontSize: "0.85rem", color: "var(--slate)", fontWeight: 600 }}>Loading institutions…</span>
          </div>
        ) : (
          <DataTable
            data={filteredData}
            columns={columns}
            pageSize={25}
            defaultSortKey="total_papers"
            defaultSortDir="desc"
            onRowClick={(row) => router.push(`/institutions/${row.slug}`)}
          />
        )}
      </div>
    </motion.div>
  );
}
