"use client";

import { useState, useEffect, useMemo } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { DollarSign, Bookmark, Award, Search, Activity, BookOpen, ArrowRight } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer } from "recharts";
import DataTable, { Column } from "../../components/DataTable";
import { api } from "../../lib/api";
import { useRouter } from "next/navigation";
import Link from "next/link";

export default function FundingPage() {
  const router = useRouter();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedQuery(query);
    }, 300);
    return () => clearTimeout(handler);
  }, [query]);

  useEffect(() => {
    setLoading(true);
    api.funding({ search: debouncedQuery, limit: 100 })
      .then(res => {
        setData(res);
        setLoading(false);
      })
      .catch(console.error);
  }, [debouncedQuery]);

  const columns: Column<any>[] = [
    {
      key: "serial",
      label: "#",
      width: "60px",
      sortable: false,
      render: (row, index) => <span style={{ fontWeight: 600, color: "var(--slate)" }}>{index + 1}</span>
    },
    { key: "funder_name", label: "Funder Name" },
    { key: "paper_count", label: "Papers Funded", width: "150px" },
    { 
      key: "actions", 
      label: "Action", 
      sortable: false, 
      width: "120px",
      render: (row) => (
        <Link 
          href={`/search?funder=${encodeURIComponent(row.funder_name)}`}
          className="btn btn-ghost" 
          style={{ width: "100%", padding: "6px 0", display: "flex", justifyContent: "center", border: "1px solid var(--glass-border)", textDecoration: "none" }}
          onClick={(e) => e.stopPropagation()}
        >
          View
        </Link>
      )
    }
  ];

  const topFunder = useMemo(() => {
    if (!data?.top_funders_chart || data.top_funders_chart.length === 0) return "N/A";
    return data.top_funders_chart[0].name;
  }, [data]);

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
    <motion.div className="fade-in" initial="hidden" animate="show" variants={containerVariants} style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
      <header>
        <h1 style={{ fontSize: "2.5rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem" }}>Funding Intelligence</h1>
        <p style={{ color: "var(--slate)", fontSize: "1.1rem" }}>Discover who is funding the most impactful agricultural research.</p>
      </header>

      {/* Stat cards row (grid-3) */}
      <motion.div className="grid-3" variants={containerVariants}>
        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "#ecfdf5", color: "#10b981" }}><DollarSign size={20} /></div>
          <div className="stat-label">Total Unique Funders</div>
          <div className="stat-value count-up">{loading ? "..." : (data?.total_unique_funders || 0).toLocaleString()}</div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "#eff6ff", color: "#3b82f6" }}><Bookmark size={20} /></div>
          <div className="stat-label">Total Funding Mentions</div>
          <div className="stat-value count-up">{loading ? "..." : (data?.total_mentions || 0).toLocaleString()}</div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "#fffbeb", color: "#d97706" }}><Award size={20} /></div>
          <div className="stat-label">Top Funder</div>
          <div className="stat-value" style={{ fontSize: "1.15rem", fontWeight: 700, margin: "8px 0" }}>{loading ? "..." : topFunder}</div>
        </motion.div>
      </motion.div>

      {/* Top Funders Horizontal Bar Chart */}
      <motion.div className="glass" style={{ padding: "2rem", display: "flex", flexDirection: "column", minHeight: "450px" }} variants={itemVariants}>
        <div style={{ marginBottom: "1.5rem" }}>
          <h3 style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--ink)", marginBottom: "0.25rem" }}>Top Funders</h3>
          <p style={{ fontSize: "0.85rem", color: "var(--slate)" }}>Organizations funding the highest number of papers.</p>
        </div>
        {loading ? (
          <div style={{ flex: 1, display: "flex", justifyContent: "center", alignItems: "center" }}><Activity className="animate-spin" color="var(--green-mid)" size={32} /></div>
        ) : (
          <div style={{ flex: 1, width: "100%" }}>
            <ResponsiveContainer width="100%" height="100%" minHeight={300} initialDimension={{ width: 600, height: 260 }}>
              <BarChart layout="vertical" data={data?.top_funders_chart || []} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                <defs>
                  <linearGradient id="colorFunding" x1="0" y1="0" x2="1" y2="0">
                    <stop offset="0%" stopColor="var(--green-light)" stopOpacity={0.8}/>
                    <stop offset="100%" stopColor="var(--green-mid)" stopOpacity={1}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="var(--gray-light)" />
                <XAxis type="number" stroke="var(--gray)" tick={{ fill: "var(--gray)", fontSize: 11 }} axisLine={false} tickLine={false} />
                <YAxis dataKey="name" type="category" stroke="var(--gray)" tick={{ fill: "var(--ink)", fontSize: 11, fontWeight: 600 }} width={200} axisLine={false} tickLine={false} />
                <RechartsTooltip cursor={{ fill: "var(--gray-light)", opacity: 0.2 }} contentStyle={{ background: "var(--surface)", border: "1px solid var(--glass-border)", borderRadius: "8px", boxShadow: "var(--shadow-md)" }} itemStyle={{ color: "var(--green-dark)", fontWeight: 700 }} />
                <Bar name="Papers Funded" dataKey="count" fill="url(#colorFunding)" radius={[0, 4, 4, 0]} barSize={16} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </motion.div>

      {/* Funders Table */}
      <motion.div variants={itemVariants} style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <h2 style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)" }}>All Funders</h2>
        <div className="search-bar" style={{ maxWidth: "400px" }}>
          <Search size={18} style={{ color: "var(--slate)" }} />
          <input type="text" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search funders..." />
        </div>
        {loading ? (
          <div style={{ display: "flex", justifyContent: "center", padding: "4rem" }}><Activity size={32} color="var(--green-mid)" className="animate-spin" /></div>
        ) : (
          <DataTable data={data?.funders || []} columns={columns} pageSize={10} defaultSortKey="paper_count" defaultSortDir="desc" />
        )}
      </motion.div>

      {/* Recent Funded Research */}
      <motion.div variants={itemVariants} style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
        <h2 style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)" }}>Recently Funded Research</h2>
        <div className="grid-3">
          {loading ? (
            Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="glass animate-pulse" style={{ height: "180px", padding: "1.5rem" }}>
                <div style={{ width: "30%", height: "20px", background: "var(--slate-light)", borderRadius: "4px", marginBottom: "1rem" }} />
                <div style={{ width: "100%", height: "60px", background: "var(--slate-light)", borderRadius: "4px", marginBottom: "1rem" }} />
                <div style={{ width: "50%", height: "14px", background: "var(--slate-light)", borderRadius: "4px" }} />
              </div>
            ))
          ) : (
            (data?.recent_funded || []).map((paper: any, idx: number) => (
              <div
                key={`${paper.paper_id}-${idx}`}
                className="glass"
                style={{ padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1rem", cursor: "pointer", transition: "transform 0.2s" }}
                onClick={() => router.push(`/papers/${encodeURIComponent(paper.paper_id)}`)}
                onMouseEnter={(e) => e.currentTarget.style.transform = "translateY(-4px)"}
                onMouseLeave={(e) => e.currentTarget.style.transform = "translateY(0)"}
              >
                <div style={{ display: "inline-block", background: "var(--green-light)", color: "var(--green-dark)", padding: "4px 10px", borderRadius: "6px", fontSize: "0.75rem", fontWeight: 700, width: "fit-content" }}>
                  {paper.funder_name}
                </div>
                <h3 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--ink)", lineHeight: 1.4, flex: 1, display: "-webkit-box", WebkitLineClamp: 3, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
                  {paper.title}
                </h3>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderTop: "1px solid var(--glass-border)", paddingTop: "0.75rem" }}>
                  <span className="badge badge-gray" style={{ fontSize: "0.7rem", padding: "2px 8px" }}>{paper.year}</span>
                  {paper.topic_slug && (
                    <span style={{ fontSize: "0.75rem", color: "var(--slate)", display: "flex", alignItems: "center", gap: "4px" }}>
                      <BookOpen size={12} /> {paper.topic_slug.split('-').map((s:string) => s.charAt(0).toUpperCase() + s.slice(1)).join(' ')}
                    </span>
                  )}
                  <ArrowRight size={14} color="var(--slate)" />
                </div>
              </div>
            ))
          )}
        </div>
      </motion.div>
    </motion.div>
  );
}
