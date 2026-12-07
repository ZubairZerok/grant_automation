"use client";
import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer,
  BarChart, Bar
} from "recharts";
import {
  FileText, Users, BookOpen, Lightbulb, TrendingUp,
  AlertCircle, Globe, Star, ArrowRight, Activity,
  Server, Play, Loader2, RefreshCw
} from "lucide-react";
import StatCard from "@/components/StatCard";
import { api } from "@/lib/api";
import { useRouter } from "next/navigation";

const PIE_COLORS = [
  "#2e9e55","#5cb87a","#4caf6d","#a8d5b5","#b2dfdb","#c8e6c9",
  "#558b2f","#81c995","#33691e","#e8f5e9","#66bb6a","#43a047",
];

function SkeletonBar({ w = "100%", h = 16 }: { w?: string; h?: number }) {
  return <div className="skeleton" style={{ width: w, height: h, marginBottom: 4 }} />;
}

export default function Dashboard() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [serverStatus, setServerStatus] = useState<"checking" | "online" | "offline" | "starting">("checking");
  const [startMsg, setStartMsg] = useState<string>("");
  const [startError, setStartError] = useState<string>("");
  const router = useRouter();

  const fetchDashboardData = async () => {
    setLoading(true);
    setStartError("");
    try {
      const res = await api.dashboard();
      setData(res);
      setServerStatus("online");
    } catch (err: any) {
      console.warn("Backend not reachable:", err);
      // Verify via backend status check
      const statusRes = await api.backendStatus();
      if (statusRes.running) {
        setServerStatus("online");
      } else {
        setServerStatus("offline");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const handleStartBackend = async () => {
    setServerStatus("starting");
    setStartMsg("Initiating Uvicorn backend process on port 8000...");
    setStartError("");
    try {
      const res = await api.startBackend();
      setStartMsg(res?.message || "FastAPI backend started!");
      setServerStatus("online");
      // Immediately fetch fresh dashboard data
      await fetchDashboardData();
    } catch (err: any) {
      console.error("Start backend error:", err);
      setServerStatus("offline");
      setStartError(err?.message || "Failed to start backend server");
    }
  };

  const stats = data?.stats || {};

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
    >
      {/* Header */}
      <div className="topbar">
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
            {serverStatus === "online" ? (
              <span className="badge" style={{ background: "#dcfce7", color: "#166534", border: "1px solid #86efac" }}>
                ● Backend Online :8000
              </span>
            ) : serverStatus === "starting" ? (
              <span className="badge" style={{ background: "#fef3c7", color: "#b45309", border: "1px solid #fde68a" }}>
                <Loader2 size={11} className="animate-spin" /> Starting Engine...
              </span>
            ) : serverStatus === "checking" ? (
              <span className="badge" style={{ background: "#f1f5f9", color: "#64748b" }}>
                <Loader2 size={11} className="animate-spin" /> Checking...
              </span>
            ) : (
              <span className="badge" style={{ background: "#fee2e2", color: "#dc2626", border: "1px solid #fca5a5" }}>
                ● Backend Offline
              </span>
            )}
            <span style={{ fontSize: "0.78rem", color: "var(--gray)", fontWeight: 500 }}>
              Agriculture Universities/Institutes
            </span>
          </div>
          <h1>Research Intelligence</h1>
          <p style={{ color: "var(--gray)", fontSize: "0.9rem", marginTop: 5, display: "flex", alignItems: "center", gap: "6px" }}>
            Your private agro-research brain — powered by
            <strong style={{ color: "var(--green-dark)", display: "flex", alignItems: "center" }}>
              {loading ? <Activity size={14} className="animate-spin" /> : (stats.total_papers?.toLocaleString() || "—")}
            </strong>
            papers across
            <strong style={{ color: "var(--green-dark)", display: "flex", alignItems: "center" }}>
              {loading ? <Activity size={14} className="animate-spin" /> : (stats.total_topics || "—")}
            </strong>
            topics
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
          {serverStatus === "offline" && (
            <button
              id="start-backend-topbar-btn"
              className="btn"
              onClick={handleStartBackend}
              style={{
                fontSize: "0.85rem",
                background: "linear-gradient(135deg, #16a34a 0%, #15803d 100%)",
                color: "#ffffff",
                border: "1px solid #15803d",
                boxShadow: "0 2px 10px rgba(22, 163, 74, 0.35)",
                display: "flex",
                alignItems: "center",
                gap: "6px",
                fontWeight: 600,
                padding: "8px 14px",
                cursor: "pointer"
              }}
            >
              <Play size={14} fill="currentColor" /> Start Backend Server
            </button>
          )}

          {serverStatus === "starting" && (
            <button
              className="btn"
              disabled
              style={{
                fontSize: "0.85rem",
                background: "#fef3c7",
                color: "#92400e",
                border: "1px solid #fde68a",
                display: "flex",
                alignItems: "center",
                gap: "6px",
                padding: "8px 14px"
              }}
            >
              <Loader2 size={14} className="animate-spin" /> Starting Server...
            </button>
          )}

          {serverStatus === "online" && (
            <button
              className="btn btn-ghost"
              onClick={fetchDashboardData}
              title="FastAPI server is running. Click to re-fetch."
              style={{
                fontSize: "0.82rem",
                display: "flex",
                alignItems: "center",
                gap: "6px",
                color: "#166534",
                background: "#f0fdf4",
                border: "1px solid #bbf7d0",
                padding: "8px 12px"
              }}
            >
              <Server size={14} /> Server Ready :8000
            </button>
          )}

          <button className="btn btn-green" onClick={() => router.push("/search")} style={{ fontSize: "0.85rem" }}>
            <FileText size={15} /> Search Papers
          </button>
          <button className="btn btn-ghost" onClick={() => router.push("/topics")} style={{ fontSize: "0.85rem" }}>
            <BookOpen size={15} /> Browse Topics
          </button>
        </div>
      </div>

      {/* Backend Offline Action Alert Banner */}
      {serverStatus === "offline" && !loading && (
        <motion.div
          initial={{ opacity: 0, y: -8 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass"
          style={{
            padding: "1.4rem 1.6rem",
            marginBottom: "1.5rem",
            background: "linear-gradient(135deg, rgba(254, 242, 242, 0.95) 0%, rgba(255, 255, 255, 0.98) 100%)",
            border: "1px solid #fecaca",
            borderRadius: "var(--radius)",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            flexWrap: "wrap",
            gap: "1.2rem",
            boxShadow: "0 4px 20px rgba(220, 38, 38, 0.08)"
          }}
        >
          <div style={{ display: "flex", alignItems: "flex-start", gap: "14px", maxWidth: "680px" }}>
            <div style={{
              width: "42px",
              height: "42px",
              borderRadius: "10px",
              background: "#fee2e2",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "#dc2626",
              flexShrink: 0
            }}>
              <Server size={22} />
            </div>
            <div>
              <h3 style={{ fontSize: "1.02rem", fontWeight: 700, color: "#991b1b", marginBottom: "4px" }}>
                FastAPI Backend Server is Not Running
              </h3>
              <p style={{ fontSize: "0.86rem", color: "#7f1d1d", lineHeight: 1.5, margin: 0 }}>
                The research brain API (Port 8000) is stopped. Click the button to launch the Python engine and load live data for the full paper corpus, scholar profiles, commercialization opportunities, and research tools.
              </p>
              {startError && (
                <div style={{ marginTop: "6px", fontSize: "0.82rem", color: "#b91c1c", fontWeight: 600 }}>
                  ⚠️ {startError}
                </div>
              )}
            </div>
          </div>

          <button
            id="start-backend-banner-btn"
            onClick={handleStartBackend}
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "8px",
              padding: "0.75rem 1.4rem",
              fontSize: "0.92rem",
              fontWeight: 700,
              color: "#ffffff",
              background: "linear-gradient(135deg, #16a34a 0%, #15803d 100%)",
              border: "none",
              borderRadius: "var(--radius-sm)",
              boxShadow: "0 4px 14px rgba(22, 163, 74, 0.35)",
              cursor: "pointer",
              transition: "transform 0.15s ease"
            }}
          >
            <Play size={16} fill="currentColor" /> Start Backend Server Now
          </button>
        </motion.div>
      )}

      {/* Backend Starting Progress Banner */}
      {serverStatus === "starting" && (
        <motion.div
          initial={{ opacity: 0, y: -8 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass"
          style={{
            padding: "1.3rem 1.6rem",
            marginBottom: "1.5rem",
            background: "linear-gradient(135deg, rgba(254, 249, 195, 0.95) 0%, rgba(255, 255, 255, 0.98) 100%)",
            border: "1px solid #fef08a",
            borderRadius: "var(--radius)",
            display: "flex",
            alignItems: "center",
            gap: "14px",
            boxShadow: "0 4px 20px rgba(202, 138, 4, 0.08)"
          }}
        >
          <Loader2 size={24} className="animate-spin" style={{ color: "#ca8a04", flexShrink: 0 }} />
          <div>
            <h4 style={{ fontSize: "0.98rem", fontWeight: 700, color: "#854d0e", marginBottom: "2px" }}>
              Starting Research Engine Backend...
            </h4>
            <p style={{ fontSize: "0.85rem", color: "#a16207", margin: 0 }}>
              {startMsg || "Spawning Uvicorn ASGI server on port 8000 and establishing database connections..."}
            </p>
          </div>
        </motion.div>
      )}

      {/* Stats grid */}
      <div className="grid-4" style={{ marginBottom: "1.5rem" }}>
        {loading ? (
          Array.from({ length: 8 }).map((_, i) => (
            <div key={i} className="glass" style={{ padding: "1.4rem 1.5rem", height: 100, display: "flex", flexDirection: "column", justifyContent: "center" }}>
              <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "8px" }}>
                <div className="skeleton" style={{ width: 32, height: 32, borderRadius: 8 }} />
                <SkeletonBar w="60%" h={24} />
              </div>
              <SkeletonBar w="40%" h={12} />
            </div>
          ))
        ) : (
          <>
            <StatCard value={stats.total_papers || 0} label="Total Papers" icon={<FileText size={18} />} delay={0} onClick={() => router.push("/search")} />
            <StatCard value={stats.total_citations || 0} label="Total Citations" icon={<Star size={18} />} delay={0.05} />
            <StatCard value={stats.total_authors || 0} label="Researchers" icon={<Users size={18} />} delay={0.1} onClick={() => router.push("/scholars")} />
            <StatCard value={stats.total_topics || 0} label="Topics" icon={<BookOpen size={18} />} delay={0.15} onClick={() => router.push("/topics")} />
            <StatCard value={stats.total_biz_ideas || 0} label="Business Ideas" icon={<Lightbulb size={18} />} delay={0.2} onClick={() => router.push("/business")} />
            <StatCard value={stats.total_saas_ideas || 0} label="SaaS Ideas" icon={<Globe size={18} />} delay={0.25} onClick={() => router.push("/business")} />
            <StatCard value={stats.total_gaps || 0} label="Research Gaps" icon={<AlertCircle size={18} />} delay={0.3} onClick={() => router.push("/gaps")} />
            <StatCard value={stats.total_citations ? Math.round(stats.total_citations / (stats.total_papers || 1)) : 0} label="Avg Citations" icon={<TrendingUp size={18} />} delay={0.35} />
          </>
        )}
      </div>

      {/* Charts Row */}
      <div className="grid-2" style={{ marginBottom: "1.5rem" }}>
        {/* Publications over time */}
        <motion.div
          className="glass"
          style={{ padding: "1.5rem", cursor: "pointer" }}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.2 }}
          whileHover={{ y: -2 }}
          onClick={() => router.push("/trends")}
        >
          <div className="section-header">
            <h3>Publications Over Time</h3>
            <span className="badge badge-gray">1990 – 2027 <ArrowRight size={10} /></span>
          </div>
          {loading ? (
            <SkeletonBar w="100%" h={200} />
          ) : (data?.yearly_publications || []).length === 0 ? (
            <div className="empty-state" style={{ height: 200 }}><p>No publication data yet</p></div>
          ) : (
            <ResponsiveContainer width="100%" height={200} initialDimension={{ width: 600, height: 260 }}>
              <AreaChart data={data?.yearly_publications || []} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="var(--green-mid)" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="var(--green-mid)" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <XAxis dataKey="year" tickLine={false} axisLine={false} tick={{ fontSize: 10, fill: "var(--gray)" }} />
                <YAxis tickLine={false} axisLine={false} tick={{ fontSize: 10, fill: "var(--gray)" }} />
                <Tooltip contentStyle={{ borderRadius: 8, border: "none", boxShadow: "var(--shadow-sm)" }} />
                <Area type="monotone" dataKey="count" stroke="var(--green-mid)" fillOpacity={1} fill="url(#colorCount)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </motion.div>

        {/* Top Research Institutions */}
        <motion.div
          className="glass"
          style={{ padding: "1.5rem", cursor: "pointer" }}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.25 }}
          whileHover={{ y: -2 }}
          onClick={() => router.push("/institutions")}
        >
          <div className="section-header">
            <h3>Top Research Institutions</h3>
            <span className="badge badge-gray">By Publications <ArrowRight size={10} /></span>
          </div>
          {loading ? (
            <SkeletonBar w="100%" h={200} />
          ) : (data?.top_institutions || []).length === 0 ? (
            <div className="empty-state" style={{ height: 200 }}><p>No institution data yet</p></div>
          ) : (
            <ResponsiveContainer width="100%" height={200} initialDimension={{ width: 600, height: 260 }}>
              <BarChart layout="vertical" data={data?.top_institutions || []} margin={{ top: 0, right: 10, left: 0, bottom: 0 }}>
                <XAxis type="number" hide />
                <YAxis dataKey="name" type="category" axisLine={false} tickLine={false} tick={{ fontSize: 10, fill: "var(--gray)" }} width={120} tickFormatter={(val: any) => val.length > 18 ? val.substring(0, 18) + "..." : val} />
                <Tooltip cursor={{ fill: "rgba(0,0,0,0.02)" }} contentStyle={{ borderRadius: 8, border: "none", boxShadow: "var(--shadow-sm)" }} />
                <Bar dataKey="total_papers" fill="var(--green-mid)" radius={[0, 4, 4, 0]} barSize={14} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </motion.div>
      </div>

      {/* Bottom row */}
      <div className="grid-2">
        {/* Top papers */}
        <motion.div
          className="glass"
          style={{ padding: "1.5rem" }}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.3 }}
        >
          <div className="section-header">
            <h3>Most Cited Papers</h3>
            <button className="btn btn-ghost" style={{ fontSize: "0.75rem", padding: "3px 10px" }} onClick={() => router.push("/search")}>
              All papers <ArrowRight size={12} />
            </button>
          </div>
          {loading ? (
            Array.from({ length: 4 }).map((_, i) => (
              <div key={i} style={{ marginBottom: 12 }}>
                <SkeletonBar w="80%" h={14} />
                <SkeletonBar w="40%" h={10} />
              </div>
            ))
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {(data?.top_papers || []).map((p: any, i: number) => (
                <motion.div
                  key={p.id}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.35 + i * 0.05 }}
                  style={{
                    display: "flex", alignItems: "flex-start", gap: 12,
                    padding: "0.75rem", borderRadius: 10,
                    background: i === 0 ? "var(--green-light)" : "transparent",
                    transition: "background 0.15s",
                    cursor: "pointer",
                  }}
                  onClick={() => router.push(`/search?q=${encodeURIComponent(p.title)}`)}
                  onMouseEnter={(e) => { (e.currentTarget as HTMLElement).style.background = "var(--green-light)"; }}
                  onMouseLeave={(e) => { (e.currentTarget as HTMLElement).style.background = i === 0 ? "var(--green-light)" : "transparent"; }}
                >
                  <div style={{
                    width: 28, height: 28, borderRadius: 8, background: i < 3 ? "var(--ink)" : "#e5e7eb",
                    color: i < 3 ? "white" : "var(--gray-dark)", display: "flex", alignItems: "center", justifyContent: "center",
                    fontSize: "0.72rem", fontWeight: 700, flexShrink: 0,
                  }}>
                    {i + 1}
                  </div>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    {/* M5: use plain text — avoids XSS from scraped HTML in paper titles */}
                    <div style={{
                      fontSize: "0.83rem", fontWeight: 600, color: "var(--ink)",
                      lineHeight: 1.35, overflow: "hidden",
                      display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical" as const,
                    }}>{p.title}</div>
                    <div style={{ display: "flex", gap: 8, marginTop: 4, flexWrap: "wrap", alignItems: "center" }}>
                      <span style={{ fontSize: "0.72rem", color: "var(--gray)" }}>{p.year}</span>
                      {p.topic_slug && (
                        <span className="chip" style={{ cursor: "pointer" }}
                          onClick={(e) => { e.stopPropagation(); router.push(`/topics/${p.topic_slug}`); }}>
                          {p.topic_slug.replace(/_/g, " ")}
                        </span>
                      )}
                      <span style={{ fontSize: "0.72rem", fontWeight: 700, color: "var(--green-mid)" }}>
                        {p.citations?.toLocaleString()} citations
                      </span>
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>

        {/* Top scholars */}
        <motion.div
          className="glass"
          style={{ padding: "1.5rem" }}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.35 }}
        >
          <div className="section-header">
            <h3>Top Scholars</h3>
            <button className="btn btn-ghost" style={{ fontSize: "0.75rem", padding: "3px 10px" }} onClick={() => router.push("/scholars")}>
              All scholars <ArrowRight size={12} />
            </button>
          </div>
          {loading ? (
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {Array.from({ length: 6 }).map((_, i) => (
                <div key={i} style={{ display: "flex", gap: 10 }}>
                  <SkeletonBar w="28px" h={28} />
                  <div style={{ flex: 1 }}>
                    <SkeletonBar w="60%" h={14} />
                    <SkeletonBar w="40%" h={10} />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
              {(data?.top_scholars || []).map((s: any, i: number) => (
                <motion.div
                  key={s.id ?? s.name}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.4 + i * 0.04 }}
                  style={{
                    display: "flex", alignItems: "center", gap: 12,
                    padding: "0.65rem 0.75rem", borderRadius: 10,
                    cursor: "pointer", transition: "background 0.15s",
                  }}
                  onClick={() => s.id && router.push(`/scholars/${s.id}`)}
                  onMouseEnter={(e) => { (e.currentTarget as HTMLElement).style.background = "var(--green-light)"; }}
                  onMouseLeave={(e) => { (e.currentTarget as HTMLElement).style.background = "transparent"; }}
                >
                  <div style={{
                    width: 36, height: 36, borderRadius: 10,
                    background: i === 0
                      ? "linear-gradient(135deg,#2e9e55,#1a6b38)"
                      : i < 3 ? "linear-gradient(135deg,#5cb87a,#2e9e55)"
                      : "linear-gradient(135deg,#a8d5b5,#5cb87a)",
                    display: "flex", alignItems: "center", justifyContent: "center",
                    fontSize: "0.8rem", fontWeight: 800, color: "white", flexShrink: 0,
                  }}>
                    {s.name.split(" ").filter(Boolean).map((w: string) => w[0]).join("").slice(0, 2)}
                  </div>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontSize: "0.85rem", fontWeight: 600, color: "var(--ink)", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {s.name}
                    </div>
                    <div style={{ fontSize: "0.72rem", color: "var(--gray)" }}>
                      {s.total_papers} papers · {s.total_citations?.toLocaleString()} citations
                    </div>
                  </div>
                  <span className="badge badge-green" style={{ fontSize: "0.68rem" }}>h{s.h_index}</span>
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>
      </div>

      {/* Top topics quick row */}
      {!loading && (data?.top_topics || []).length > 0 && (
        <motion.div
          className="glass"
          style={{ padding: "1.5rem", marginTop: "1.5rem" }}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.45 }}
        >
          <div className="section-header">
            <h3>Top Research Topics</h3>
            <button className="btn btn-ghost" style={{ fontSize: "0.75rem", padding: "3px 10px" }} onClick={() => router.push("/topics")}>
              All topics <ArrowRight size={12} />
            </button>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))", gap: 8 }}>
            {(data?.top_topics || []).map((t: any, i: number) => (
              <div
                key={`${t.slug}-${i}`}
                style={{ padding: "0.85rem 1rem", borderRadius: 10, background: "var(--green-light)", cursor: "pointer", transition: "all 0.15s" }}
                onClick={() => router.push(`/topics/${t.slug}`)}
                onMouseEnter={(e) => { (e.currentTarget as HTMLElement).style.background = "rgba(46,158,85,0.15)"; (e.currentTarget as HTMLElement).style.transform = "translateY(-2px)"; }}
                onMouseLeave={(e) => { (e.currentTarget as HTMLElement).style.background = "var(--green-light)"; (e.currentTarget as HTMLElement).style.transform = ""; }}
              >
                <div style={{ fontWeight: 700, fontSize: "0.85rem", color: "var(--green-dark)", marginBottom: 3, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                  {t.name || t.slug.replace(/_/g, " ")}
                </div>
                <div style={{ fontSize: "0.72rem", color: "var(--gray)" }}>
                  {t.total_papers?.toLocaleString()} papers · {t.total_citations?.toLocaleString()} cited
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      )}
    </motion.div>
  );
}
