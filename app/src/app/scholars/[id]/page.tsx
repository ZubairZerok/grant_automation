"use client";
/* eslint-disable @next/next/no-img-element */
import SafeImg from "@/components/SafeImg";
import { useState, useEffect, useMemo } from "react";
import { motion } from "framer-motion";
import { ArrowLeft, FileText, Star, TrendingUp, Zap, CheckCircle, ChevronLeft, ChevronRight, AlertTriangle, Brain, Sparkles, RefreshCw, Compass, Lightbulb, Target, Activity, Award } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { useParams, useRouter } from "next/navigation";
import { api, ApiError } from "@/lib/api";
import DataTable from "@/components/DataTable";

const BAU_LOGO = "https://upload.wikimedia.org/wikipedia/en/a/a2/Bangladesh_Agriculture_University_logo.svg";

function ScholarAvatar({ scholar, profile, size = 110 }: { scholar: any; profile: any; size?: number }) {
  const isBau = profile?.use_bau_logo || profile?.is_bau;
  const initials = scholar.name
    .split(" ")
    .filter(Boolean)
    .map((w: string) => w[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  const containerStyle = {
    width: size, height: size, borderRadius: "50%",
    background: "#fff",
    display: "flex", alignItems: "center", justifyContent: "center",
    overflow: "hidden", flexShrink: 0,
    boxShadow: "0 8px 30px rgba(0,0,0,0.12), inset 0 0 0 2px rgba(255,255,255,0.5)",
    border: "4px solid rgba(76, 175, 109, 0.15)",
    position: "relative" as const,
    zIndex: 2,
    transition: "transform 0.3s ease, box-shadow 0.3s ease",
  };

  if (profile?.photo_url) {
    return (
      <div style={containerStyle} className="hover-scale">
        <SafeImg src={profile.photo_url} alt={scholar.name} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>
    );
  }

  if (isBau) {
    return (
      <div style={{...containerStyle, border: "4px solid rgba(0,0,0,0.05)"}} className="hover-scale">
        <img src={BAU_LOGO} alt="BAU" style={{ width: "75%", height: "75%", objectFit: "contain" }} />
      </div>
    );
  }

  return (
    <div style={{
      ...containerStyle,
      background: "linear-gradient(135deg, #a8e063, #56ab2f)",
      color: "white", fontSize: size * 0.35, fontWeight: 800,
      border: "4px solid rgba(255,255,255,0.8)",
      boxShadow: "0 8px 25px rgba(86,171,47,0.4)"
    }} className="hover-scale">
      {initials}
    </div>
  );
}

export default function ScholarDetail() {
  const { id } = useParams();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  // M4: distinguish 404 (not found) from other API errors
  const [errorType, setErrorType] = useState<null | "not_found" | "server_error">(null);
  const [activeTab, setActiveTab] = useState("All");

  // Brain Scholar Strategic Intelligence State
  const [intel, setIntel] = useState<any>(null);
  const [intelLoading, setIntelLoading] = useState(false);
  
  const router = useRouter();

  const loadScholarIntel = (force = false) => {
    if (!id) return;
    setIntelLoading(true);
    api.getScholarIntelligence(Number(id), force)
      .then(setIntel)
      .catch((err) => console.error("Scholar intelligence error:", err))
      .finally(() => setIntelLoading(false));
  };

  useEffect(() => {
    if (id) {
      loadScholarIntel(false);
    }
  }, [id]);

  useEffect(() => {
    if (id) {
      api.scholar(Number(id))
        .then(setData)
        .catch((err: unknown) => {
          if (err instanceof ApiError && err.status === 404) {
            setErrorType("not_found");
          } else {
            setErrorType("server_error");
          }
        })
        .finally(() => setLoading(false));
    }
  }, [id]);

  const methods = data?.methods;

  if (loading) return (
    <div>
      <div className="skeleton" style={{ width: "40%", height: 32, marginBottom: 16 }} />
      <div className="grid-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="glass" style={{ padding: "1.25rem", height: 100 }}>
            <div className="skeleton" style={{ width: "60%", height: 28, marginBottom: 8 }} />
            <div className="skeleton" style={{ width: "80%", height: 12 }} />
          </div>
        ))}
      </div>
    </div>
  );

  // M4: show appropriate message based on error type
  if (errorType || !data) return (
    <div className="empty-state glass" style={{ marginTop: "3rem" }}>
      {errorType === "not_found" ? (
        <>
          <p style={{ fontWeight: 700, fontSize: "1.1rem" }}>Scholar not found</p>
          <p style={{ fontSize: "0.9rem", color: "var(--slate)" }}>This profile may have been removed or never existed.</p>
        </>
      ) : (
        <>
          <AlertTriangle size={36} style={{ color: "var(--danger)", opacity: 0.7 }} />
          <p style={{ fontWeight: 700, fontSize: "1.1rem" }}>Something went wrong</p>
          <p style={{ fontSize: "0.9rem", color: "var(--slate)" }}>Failed to load scholar data. Please try again.</p>
        </>
      )}
      <button className="btn btn-primary" onClick={() => router.push("/scholars")}>
        <ArrowLeft size={15} /> Back to Leaderboard
      </button>
    </div>
  );

  const { author, stats, papers, topics, profile, affiliations, coauthors } = data;
  const papersList = papers || [];

  // Categorize papers based on work_type
  const categorizedPapers = {
    "All": papersList,
    "Journals": papersList.filter((p: any) => p.work_type === "article" || p.work_type === "journal-article"),
    "Conferences": papersList.filter((p: any) => p.work_type === "proceedings-article" || p.work_type === "conference-paper"),
    "Preprints": papersList.filter((p: any) => p.work_type === "preprint" || p.work_type === "posted-content"),
    "Other": papersList.filter((p: any) => !["article", "journal-article", "proceedings-article", "conference-paper", "preprint", "posted-content"].includes(p.work_type))
  };

  const tabs = ["All", "Journals", "Conferences", "Preprints", "Other"].filter(tab => categorizedPapers[tab as keyof typeof categorizedPapers].length > 0);
  const activePapers = categorizedPapers[activeTab as keyof typeof categorizedPapers] || categorizedPapers["All"];

  // Build yearly publication data
  const yearlyMap: Record<number, number> = {};
  papersList.forEach((p: any) => { if (p.year) yearlyMap[p.year] = (yearlyMap[p.year] || 0) + 1; });
  const yearlyData = Object.entries(yearlyMap)
    .map(([y, c]) => ({ year: Number(y), count: c }))
    .filter((d) => d.year > 1980)
    .sort((a, b) => a.year - b.year);

  // Topic distribution
  const topicMap: Record<string, number> = {};
  papersList.forEach((p: any) => { if (p.topic_slug) topicMap[p.topic_slug] = (topicMap[p.topic_slug] || 0) + 1; });
  const topicData = Object.entries(topicMap)
    .map(([t, c]) => ({ topic: t.replace(/_/g, " "), slug: t, count: c }))
    .sort((a, b) => b.count - a.count);
  const maxTopicCount = topicData[0]?.count || 1;

  const gsUrl = profile?.google_scholar_url;

  return (
    <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}>
      <button className="btn btn-ghost" style={{ marginBottom: "1rem", fontSize: "0.82rem" }}
        onClick={() => router.push("/scholars")}>
        <ArrowLeft size={15} /> Back to Leaderboard
      </button>

      {/* Advanced Premium Authority Header */}
      <div className="glass" style={{ 
        padding: "2.5rem", 
        marginBottom: "2rem", 
        position: "relative", 
        overflow: "hidden",
        borderRadius: "20px",
        background: "linear-gradient(145deg, rgba(255,255,255,0.95) 0%, rgba(245,250,245,0.85) 100%)",
        border: "1px solid rgba(255,255,255,0.8)",
        boxShadow: "0 12px 40px rgba(0,0,0,0.04)"
      }}>
        {/* Decorative Background Blobs */}
        <div style={{ position: "absolute", top: -80, right: -40, width: 300, height: 300, background: "radial-gradient(circle, rgba(76,175,109,0.08) 0%, transparent 70%)", borderRadius: "50%", zIndex: 0 }}></div>
        <div style={{ position: "absolute", bottom: -100, left: -50, width: 250, height: 250, background: "radial-gradient(circle, rgba(41,128,185,0.05) 0%, transparent 70%)", borderRadius: "50%", zIndex: 0 }}></div>
        
        <div style={{ display: "flex", alignItems: "center", gap: 32, flexWrap: "wrap", position: "relative", zIndex: 1 }}>
          <ScholarAvatar scholar={author} profile={profile} size={130} />
          <div style={{ flex: 1, minWidth: 280 }}>
            {/* Header Core Info */}
            <h1 style={{ 
              marginBottom: 4, 
              fontSize: "2.6rem", 
              fontWeight: 800, 
              letterSpacing: "-0.5px",
              background: "linear-gradient(90deg, #1e293b, #4caf6d)", 
              WebkitBackgroundClip: "text", 
              WebkitTextFillColor: "transparent" 
            }}>
              {author.name}
            </h1>
            
            {/* Dynamic Affiliation Block */}
            <div style={{ fontSize: "1.05rem", fontWeight: 500, color: "var(--gray)", marginBottom: 20, display: "flex", flexDirection: "column", gap: 4 }}>
              {profile?.designation && profile?.department ? (
                <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                  <span style={{ color: "#334155", fontWeight: 600 }}>{profile.designation}</span>
                  <span style={{ color: "#94a3b8" }}>•</span>
                  <span>{profile.department}</span>
                  {(profile.affiliation || profile.is_bau) && (
                    <>
                      <span style={{ color: "#94a3b8" }}>•</span>
                      <span>{profile.affiliation || "Bangladesh Agricultural University"}</span>
                    </>
                  )}
                </div>
              ) : affiliations && affiliations.length > 0 ? (
                <div>{affiliations[0].raw_affiliation_string || affiliations[0].institution_name}</div>
              ) : profile?.affiliation ? (
                <div>{profile.affiliation}</div>
              ) : null}
            </div>

            {/* Micro-Stats Badges */}
            <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginBottom: 20 }}>
              <span className="badge" style={{ fontSize: "0.85rem", padding: "6px 14px", background: "rgba(76,175,109,0.1)", color: "#2e7d32", border: "1px solid rgba(76,175,109,0.2)", borderRadius: "20px" }}>
                <strong>h-index:</strong> {stats?.h_index ?? "—"}
              </span>
              <span className="badge" style={{ fontSize: "0.85rem", padding: "6px 14px", background: "rgba(0,0,0,0.03)", color: "#475569", border: "1px solid rgba(0,0,0,0.05)", borderRadius: "20px" }}>
                <strong>i10-index:</strong> {stats?.i10_index ?? "—"}
              </span>
              <span className="badge" style={{ fontSize: "0.85rem", padding: "6px 14px", background: "rgba(0,0,0,0.03)", color: "#475569", border: "1px solid rgba(0,0,0,0.05)", borderRadius: "20px" }}>
                <strong>{topics?.length ?? 0}</strong> Domains
              </span>
              {stats?.first_pub_year && stats.first_pub_year > 1980 && (
                <span className="badge" style={{ fontSize: "0.85rem", padding: "6px 14px", background: "rgba(0,0,0,0.03)", color: "#475569", border: "1px solid rgba(0,0,0,0.05)", borderRadius: "20px" }}>
                  Active {stats.first_pub_year}–{stats.last_pub_year}
                </span>
              )}
            </div>

            {/* Interactive Links Row */}
            <div style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "center" }}>
              {profile?.email && (
                <a href={`mailto:${profile.email}`} className="btn-link-hover" style={{ 
                  display: "inline-flex", alignItems: "center", gap: 8, fontSize: "0.9rem", fontWeight: 600,
                  padding: "8px 16px", borderRadius: "10px", background: "rgba(76,175,109,0.1)", color: "#2e7d32", textDecoration: "none",
                  transition: "all 0.2s ease"
                }}>
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path><polyline points="22,6 12,13 2,6"></polyline></svg>
                  {profile.email}
                </a>
              )}
              {gsUrl && (
                <a href={gsUrl} target="_blank" rel="noopener noreferrer" className="btn-link-hover" style={{ 
                  display: "inline-flex", alignItems: "center", gap: 8, fontSize: "0.9rem", fontWeight: 600,
                  padding: "8px 16px", borderRadius: "10px", background: "rgba(0,0,0,0.04)", color: "#334155", textDecoration: "none",
                  transition: "all 0.2s ease"
                }}>
                  <img src="https://upload.wikimedia.org/wikipedia/commons/c/c7/Google_Scholar_logo.svg" alt="GS" style={{ width: 16, height: 16 }} />
                  Google Scholar
                </a>
              )}
              {profile?.orcid_id && (
                <a href={`https://orcid.org/${profile.orcid_id}`} target="_blank" rel="noopener noreferrer" className="btn-link-hover" style={{ 
                  display: "inline-flex", alignItems: "center", gap: 8, fontSize: "0.9rem", fontWeight: 600,
                  padding: "8px 16px", borderRadius: "10px", background: "rgba(0,0,0,0.04)", color: "#334155", textDecoration: "none",
                  transition: "all 0.2s ease"
                }}>
                  <img src="https://upload.wikimedia.org/wikipedia/commons/0/06/ORCID_iD.svg" alt="ORCID" style={{ width: 16, height: 16 }} />
                  ORCID
                </a>
              )}
              {profile?.research_gate_url && (
                <a href={profile.research_gate_url} target="_blank" rel="noopener noreferrer" className="btn-link-hover" style={{ 
                  display: "inline-flex", alignItems: "center", gap: 8, fontSize: "0.9rem", fontWeight: 600,
                  padding: "8px 16px", borderRadius: "10px", background: "rgba(0,0,0,0.04)", color: "#334155", textDecoration: "none",
                  transition: "all 0.2s ease"
                }}>
                  <img src="https://upload.wikimedia.org/wikipedia/commons/5/5e/ResearchGate_icon_SVG.svg" alt="ResearchGate" style={{ width: 16, height: 16 }} />
                  ResearchGate
                </a>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* 🧠 Sovereign Scholar Strategic Diagnostic (DeepSeek v4 Flash) */}
      <section style={{ marginBottom: "2rem" }}>
        <div style={{
          background: "linear-gradient(135deg, rgba(16, 185, 129, 0.05) 0%, rgba(20, 184, 166, 0.03) 100%)",
          borderRadius: "20px",
          border: "1px solid rgba(16, 185, 129, 0.2)",
          padding: "2rem",
          boxShadow: "0 10px 30px rgba(0,0,0,0.03)",
          position: "relative"
        }}>
          {/* Diagnostic Header */}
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
                    Sovereign Scholar Strategic Diagnostic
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
                  Qualitative evaluation of scientific posture, breakthrough contributions, blindspots, and lab upgrade roadmap
                </p>
              </div>
            </div>

            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              {intel?.trajectory_verdict && (
                <div style={{
                  padding: "6px 14px", borderRadius: "10px",
                  background: intel.trajectory_verdict.includes("Pioneer") ? "rgba(16, 185, 129, 0.15)" : intel.trajectory_verdict.includes("Workhorse") ? "rgba(59, 130, 246, 0.15)" : "rgba(245, 158, 11, 0.15)",
                  color: intel.trajectory_verdict.includes("Pioneer") ? "#065f46" : intel.trajectory_verdict.includes("Workhorse") ? "#1e40af" : "#92400e",
                  fontWeight: 800, fontSize: "0.85rem", display: "flex", alignItems: "center", gap: 6,
                  border: "1px solid rgba(0,0,0,0.06)"
                }}>
                  <Award size={16} /> Trajectory: {intel.trajectory_verdict}
                </div>
              )}
              <button
                onClick={() => loadScholarIntel(true)}
                disabled={intelLoading}
                className="btn btn-ghost"
                style={{
                  fontSize: "0.8rem", padding: "6px 12px",
                  borderRadius: "10px", border: "1px solid rgba(0,0,0,0.1)",
                  display: "flex", alignItems: "center", gap: 6,
                  background: "#fff", cursor: intelLoading ? "not-allowed" : "pointer"
                }}
              >
                <RefreshCw size={14} className={intelLoading ? "animate-spin" : ""} />
                {intelLoading ? "Auditing Scholar..." : "Recompute Diagnostic"}
              </button>
            </div>
          </div>

          {/* Diagnostic Body */}
          {intelLoading && !intel ? (
            <div style={{ padding: "2.5rem 1rem", textAlign: "center" }}>
              <div style={{ display: "inline-flex", alignItems: "center", gap: 12, padding: "12px 24px", borderRadius: "30px", background: "rgba(255,255,255,0.9)", boxShadow: "0 4px 20px rgba(0,0,0,0.05)" }}>
                <Activity size={20} className="animate-spin" color="#059669" />
                <span style={{ fontSize: "0.9rem", fontWeight: 600, color: "var(--ink)" }}>
                  DeepSeek v4 Flash is auditing research depth, methodology rigor, and blindspots with maximum thinking...
                </span>
              </div>
            </div>
          ) : intel ? (
            <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
              {/* Intellectual Profile */}
              {intel.intellectual_profile && (
                <div className="glass" style={{ padding: "1.5rem", borderRadius: "14px", background: "rgba(255,255,255,0.85)", borderLeft: "4px solid #059669" }}>
                  <h3 style={{ fontSize: "1.05rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem", display: "flex", alignItems: "center", gap: 8 }}>
                    <Compass size={18} color="#059669" /> Intellectual Profile & Scientific Posture
                  </h3>
                  <div style={{ fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.7, whiteSpace: "pre-line" }}>
                    {intel.intellectual_profile}
                  </div>
                </div>
              )}

              {/* 2-column Grid: Core Contributions & Critical Blindspots */}
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: "1.25rem" }}>
                {/* Core Breakthroughs */}
                {intel.core_contributions && (
                  <div className="glass" style={{ padding: "1.5rem", borderRadius: "14px", background: "rgba(255,255,255,0.85)", borderLeft: "4px solid #10b981" }}>
                    <h3 style={{ fontSize: "1.05rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem", display: "flex", alignItems: "center", gap: 8 }}>
                      <Target size={18} color="#10b981" /> Tangible Agronomic & Scientific Contributions
                    </h3>
                    <div style={{ fontSize: "0.9rem", color: "var(--slate)", lineHeight: 1.6 }}>
                      {intel.core_contributions}
                    </div>
                  </div>
                )}

                {/* Critical Blindspots */}
                {intel.critical_blindspots && (
                  <div className="glass" style={{ padding: "1.5rem", borderRadius: "14px", background: "rgba(255,255,255,0.85)", borderLeft: "4px solid #f59e0b" }}>
                    <h3 style={{ fontSize: "1.05rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem", display: "flex", alignItems: "center", gap: 8 }}>
                      <AlertTriangle size={18} color="#f59e0b" /> Critical Blindspots & What is Missing
                    </h3>
                    <div style={{ fontSize: "0.9rem", color: "var(--slate)", lineHeight: 1.6 }}>
                      {intel.critical_blindspots}
                    </div>
                  </div>
                )}
              </div>

              {/* Modernization Roadmap */}
              {intel.modernization_roadmap && (
                <div className="glass" style={{ padding: "1.5rem", borderRadius: "14px", background: "rgba(255,255,255,0.85)", borderLeft: "4px solid #2563eb" }}>
                  <h3 style={{ fontSize: "1.05rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem", display: "flex", alignItems: "center", gap: 8 }}>
                    <Lightbulb size={18} color="#2563eb" /> Lab Modernization & Internationalization Roadmap
                  </h3>
                  <div style={{ fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.7, whiteSpace: "pre-line" }}>
                    {intel.modernization_roadmap}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div style={{ padding: "2rem", textAlign: "center", background: "#fff", borderRadius: "12px" }}>
              <p style={{ fontSize: "0.95rem", color: "var(--slate)", marginBottom: "1rem" }}>
                No qualitative strategic diagnostic computed yet for this researcher.
              </p>
              <button
                onClick={() => loadScholarIntel(true)}
                className="btn btn-primary"
                style={{ display: "inline-flex", alignItems: "center", gap: 8, padding: "10px 20px" }}
              >
                <Sparkles size={16} /> Audit Researcher with DeepSeek v4 Flash
              </button>
            </div>
          )}
        </div>
      </section>

      {/* Advanced Stats */}
      <div className="grid-4" style={{ marginBottom: "2rem" }}>
        {[
          { icon: <FileText size={20} />, val: stats?.total_papers ?? 0, label: "Total Publications" },
          { icon: <CheckCircle size={20} />, val: categorizedPapers["Journals"]?.length ?? 0, label: "Peer-Reviewed Journals" },
          { icon: <Star size={20} />, val: stats?.total_citations ?? 0, label: "Total Citations" },
          { icon: <TrendingUp size={20} />, val: stats?.h_index ?? 0, label: "h-index" },
        ].map((s, i) => (
          <motion.div key={s.label} className="stat-card glass" style={{ padding: "1.2rem", display: "flex", flexDirection: "column", gap: 8 }}
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}>
            <div style={{ color: "var(--gray)", display: "flex", alignItems: "center", gap: 6 }}>
              {s.icon} <span style={{ fontSize: "0.85rem", fontWeight: 600 }}>{s.label}</span>
            </div>
            <div style={{ fontSize: "1.8rem", fontWeight: 800, color: "var(--ink)" }}>{typeof s.val === "number" && s.val > 1000 ? s.val.toLocaleString() : s.val}</div>
          </motion.div>
        ))}
      </div>

      <div className="grid-2" style={{ marginBottom: "2rem" }}>
        {/* Publication Timeline */}
        <motion.div className="glass" style={{ padding: "1.5rem" }}
          initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }}>
          <h3 style={{ marginBottom: "1rem" }}>Publication Timeline</h3>
          {yearlyData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220} initialDimension={{ width: 600, height: 260 }}>
              <BarChart data={yearlyData}>
                <XAxis dataKey="year" tick={{ fontSize: 11 }} tickLine={false} axisLine={false} />
                <YAxis tick={{ fontSize: 11 }} allowDecimals={false} tickLine={false} axisLine={false} />
                <Tooltip cursor={{ fill: "rgba(0,0,0,0.04)" }} contentStyle={{ background: "rgba(255,255,255,0.95)", border: "none", borderRadius: 10, boxShadow: "0 4px 20px rgba(0,0,0,0.08)" }} />
                <Bar dataKey="count" fill="#4caf6d" radius={[4, 4, 0, 0]} name="Papers" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="empty-state"><p>No year data</p></div>
          )}
        </motion.div>

        {/* Topic Distribution */}
        <motion.div className="glass" style={{ padding: "1.5rem" }}
          initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
          <h3 style={{ marginBottom: "1rem" }}>Research Domains</h3>
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {topicData.slice(0, 8).map((t, i) => (
              <div key={t.topic} style={{ display: "flex", alignItems: "center", gap: 12, cursor: "pointer" }}
                onClick={() => router.push(`/topics/${t.slug}`)}>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontSize: "0.85rem", fontWeight: 600, textTransform: "capitalize", marginBottom: 6, color: "var(--ink)" }}>
                    {t.topic}
                  </div>
                  <div className="progress-bar" style={{ height: 6 }}>
                    <motion.div className="progress-fill"
                      initial={{ width: 0 }}
                      animate={{ width: `${(t.count / maxTopicCount) * 100}%` }}
                      transition={{ delay: 0.3 + i * 0.05, duration: 0.5 }}
                    />
                  </div>
                </div>
                <span className="badge badge-green" style={{ fontSize: "0.75rem", flexShrink: 0 }}>{t.count}</span>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Categorized Papers Table */}
      <motion.div className="glass" style={{ padding: "0" }}
        initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25 }}>
        
        <div style={{ padding: "1.5rem 1.5rem 0", display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 10 }}>
          <div className="section-header" style={{ marginBottom: 0 }}>
            <h3>Publications</h3>
          </div>
          {/* L3: scrollbar hidden on overflow so tab bar stays clean */}
          <div style={{ display: "flex", gap: 8, overflowX: "auto", paddingBottom: 10, scrollbarWidth: "none", msOverflowStyle: "none" } as React.CSSProperties}>
            {tabs.map(tab => (
              <button key={tab} 
                className={`btn ${activeTab === tab ? "btn-green" : "btn-ghost"}`}
                style={{ fontSize: "0.85rem", padding: "6px 14px", borderRadius: 20, flexShrink: 0 }}
                onClick={() => setActiveTab(tab)}>
                {tab} <span style={{ opacity: 0.7, marginLeft: 4 }}>({categorizedPapers[tab as keyof typeof categorizedPapers].length})</span>
              </button>
            ))}
          </div>
        </div>

        <div style={{ padding: "1rem 1.5rem 1.5rem" }}>
          <DataTable
            data={activePapers}
            columns={[
              {
                key: "title",
                label: "Title",
                render: (p: any) => (
                  <div style={{ maxWidth: 380 }}>
                    {/* M5: plain text rendering — no XSS risk from scraped HTML in titles */}
                    <div style={{ fontWeight: 600, fontSize: "0.85rem", lineHeight: 1.4, color: "var(--ink)" }}>{p.title}</div>
                    {p.is_peer_reviewed === 1 && <span className="badge badge-green" style={{ fontSize: "0.65rem", padding: "2px 6px", marginTop: 4 }}>Peer Reviewed</span>}
                    {p.open_access_status && p.open_access_status !== "unknown" && p.open_access_status !== "closed" && <span className="badge badge-gray" style={{ fontSize: "0.65rem", padding: "2px 6px", marginTop: 4, marginLeft: 4 }}>Open Access</span>}
                  </div>
                )
              },
              {
                key: "work_type",
                label: "Type",
                render: (p: any) => <span className="badge badge-gray" style={{ fontSize: "0.75rem", textTransform: "capitalize" }}>{p.work_type?.replace("-", " ") || "Unknown"}</span>
              },
              {
                key: "year",
                label: "Year",
                render: (p: any) => <span className="chip">{p.year ?? "—"}</span>
              },
              {
                key: "citations",
                label: "Citations",
                render: (p: any) => <span className="badge badge-green" style={{ fontSize: "0.75rem" }}>{p.citations?.toLocaleString() ?? 0}</span>
              },
              {
                key: "topic_slug",
                label: "Topic",
                render: (p: any) => (
                  <span 
                    style={{ fontSize: "0.8rem", color: "var(--green-mid)", textTransform: "capitalize", cursor: "pointer", fontWeight: 600 }}
                    onClick={(e) => { e.stopPropagation(); router.push(`/topics/${p.topic_slug}`); }}>
                    {p.topic_slug?.replace(/_/g, " ") ?? "—"}
                  </span>
                )
              },
              {
                key: "journal",
                label: "Journal / Venue",
                truncate: true,
                render: (p: any) => <span style={{ fontSize: "0.8rem", color: "var(--gray)", display: "block", maxWidth: 160, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{p.journal || "—"}</span>
              }
            ]}
            pageSize={10}
            defaultSortKey="citations"
            defaultSortDir="desc"
            onRowClick={(p: any) => {
              if (p.doi) {
                window.open(p.doi.startsWith('http') ? p.doi : `https://doi.org/${p.doi}`, '_blank');
              } else {
                window.open(`https://scholar.google.com/scholar?q=${encodeURIComponent(p.title)}`, '_blank');
              }
            }}
          />
        </div>
      </motion.div>

      {/* Methods & Tools and Coauthors Row */}
      <div className="grid-2" style={{ marginTop: "2rem" }}>
        {/* Methods & Tools */}
        {methods && methods.length > 0 && (
          <motion.div className="glass" style={{ padding: "1.5rem" }}
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.23 }}>
            <div className="section-header" style={{ marginBottom: "1rem" }}>
              <h3>Tech Stack & Methods</h3>
              <span className="badge badge-gray">{methods.length} items</span>
            </div>
            
            <DataTable
              data={methods}
              columns={[
                { key: "name", label: "Method / Technique Name" },
                {
                  key: "category",
                  label: "Category",
                  render: (m: any) => <span className="badge badge-gray" style={{ textTransform: "capitalize", fontSize: "0.72rem" }}>{m.category?.replace(/_/g, " ")}</span>
                },
                {
                  key: "count",
                  label: "Mentions",
                  width: "120px",
                  render: (m: any) => <span className="badge badge-green" style={{ fontSize: "0.75rem" }}>{m.count?.toLocaleString()}</span>
                }
              ]}
              pageSize={10}
              defaultSortKey="count"
              defaultSortDir="desc"
            />
          </motion.div>
        )}

        {/* Co-authors */}
        {coauthors && coauthors.length > 0 && (
          <motion.div className="glass" style={{ padding: "1.5rem" }}
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.22 }}>
            <div className="section-header">
              <h3>Interactive Network</h3>
              <span className="badge badge-gray">{coauthors.length} collaborators</span>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))", gap: 12 }}>
              {coauthors.slice(0, 8).map((c: any) => (
                <div key={c.id}
                  style={{ display: "flex", alignItems: "center", gap: 12, padding: "12px 14px", borderRadius: 12, background: "rgba(76,175,109,0.05)", border: "1px solid rgba(76,175,109,0.1)", cursor: "pointer", transition: "all 0.2s" }}
                  onMouseEnter={e => e.currentTarget.style.background = "rgba(76,175,109,0.1)"}
                  onMouseLeave={e => e.currentTarget.style.background = "rgba(76,175,109,0.05)"}
                  onClick={() => router.push(`/scholars/${c.id}`)}>
                  <div style={{ width: 36, height: 36, borderRadius: 10, background: "linear-gradient(135deg,#7ec98f,#4caf6d)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: "0.8rem", fontWeight: 800, color: "white", flexShrink: 0 }}>
                    {c.name.split(" ").map((w: string) => w[0]).join("").slice(0, 2)}
                  </div>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontSize: "0.85rem", fontWeight: 600, color: "var(--ink)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{c.name}</div>
                    <div style={{ fontSize: "0.75rem", color: "var(--gray)" }}>{c.shared_papers} shared papers</div>
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </div>

    </motion.div>
  );
}
