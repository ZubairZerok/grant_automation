"use client";

import { useEffect, useState, useMemo } from "react";
import { api } from "../../lib/api";
import { 
  ResponsiveContainer, 
  LineChart, 
  Line, 
  AreaChart, 
  Area, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend 
} from "recharts";

const compactNum = (v: number) => new Intl.NumberFormat("en", { notation: "compact", maximumFractionDigits: 1 }).format(v);
import { motion, AnimatePresence } from "framer-motion";
import { Activity, TrendingUp, BookOpen, Award, Hash, Globe } from "lucide-react";

const GROUP_NAMES: Record<string, string> = {
  'aqua': 'Fisheries & Aquaculture',
  'A': 'Economics & Social Sciences',
  'B': 'Agri-Engineering & Env',
  'C': 'Livestock (Main)',
  'D': 'Livestock (Other)',
  'E': 'Food Engineering',
  'F': 'Food Safety',
  'G': 'Bioinformatics',
  'H': 'Veterinary & Medicine',
  'I': 'Crop Science & Agronomy',
};

const CHART_COLORS = [
  "var(--green-mid)",
  "#3B82F6", // Blue
  "#F59E0B", // Amber
  "#8B5CF6", // Purple
  "#EC4899", // Pink
  "#06B6D4", // Cyan
  "#10B981", // Emerald
  "#6366F1", // Indigo
  "#F97316", // Orange
  "#84CC16", // Lime
];

// Beautiful custom tooltip
const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    const sortedPayload = [...payload].sort((a: any, b: any) => (b.value || 0) - (a.value || 0));
    return (
      <div style={{
        background: "var(--surface)",
        border: "1px solid var(--glass-border)",
        padding: "12px 16px",
        borderRadius: "var(--radius-sm)",
        boxShadow: "var(--shadow-md)",
        backdropFilter: "blur(8px)"
      }}>
        <p style={{ margin: 0, fontWeight: 700, color: "var(--ink)", fontSize: "0.85rem", marginBottom: "6px" }}>
          Year: {label}
        </p>
        {sortedPayload.map((entry: any, index: number) => (
          <p key={index} style={{
            margin: 0,
            fontSize: "0.8rem",
            color: entry.color,
            display: "flex",
            justifyContent: "space-between",
            gap: "24px",
            fontWeight: 600,
            lineHeight: 1.5
          }}>
            <span>{entry.name}:</span>
            <span style={{ fontWeight: 800, color: "var(--ink)" }}>
              {entry.value.toLocaleString()}
            </span>
          </p>
        ))}
      </div>
    );
  }
  return null;
};

export default function TrendsPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [institutions, setInstitutions] = useState<any[]>([]);
  const [selectedInstitution, setSelectedInstitution] = useState<string>("");

  // Fetch institutions on mount
  useEffect(() => {
    api.institutions()
      .then(res => setInstitutions(res || []))
      .catch(console.error);
  }, []);

  // Fetch trends data when selected institution changes
  useEffect(() => {
    setLoading(true);
    api.trends(selectedInstitution ? { institution: selectedInstitution } : undefined)
      .then(res => {
        setData(res);
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to fetch trends data", err);
        setLoading(false);
      });
  }, [selectedInstitution]);

  // Pivot flat yearly data to wide format for Recharts
  const pivotedYearlyByGroup = useMemo(() => {
    if (!data?.yearly_by_group) return [];
    const yearsMap: Record<number, any> = {};
    data.yearly_by_group.forEach((item: any) => {
      const year = item.year;
      const groupName = GROUP_NAMES[item.group_code] || `Group ${item.group_code}`;
      if (!yearsMap[year]) {
        yearsMap[year] = { year };
      }
      yearsMap[year][groupName] = item.count;
    });
    return Object.values(yearsMap).sort((a: any, b: any) => a.year - b.year);
  }, [data]);

  // Unique group names for line chart series
  const allGroupNames = useMemo(() => {
    if (!data?.yearly_by_group) return [];
    const names = new Set<string>();
    data.yearly_by_group.forEach((item: any) => {
      names.add(GROUP_NAMES[item.group_code] || `Group ${item.group_code}`);
    });
    return Array.from(names);
  }, [data]);

  // Stats calculation
  const stats = useMemo(() => {
    if (!data) return { totalCitations: 0, topGroup: "N/A", hotTopic: "N/A", topKeyword: "N/A" };
    
    // Total Citations
    const totalCitations = data.citations_over_time?.reduce((sum: number, c: any) => sum + (c.citations || 0), 0) || 0;
    
    // Top Group by Paper Count
    const groupCounts: Record<string, number> = {};
    data.yearly_by_group?.forEach((item: any) => {
      const groupName = GROUP_NAMES[item.group_code] || `Group ${item.group_code}`;
      groupCounts[groupName] = (groupCounts[groupName] || 0) + item.count;
    });
    let topGroup = "N/A";
    let maxGroupCount = 0;
    Object.entries(groupCounts).forEach(([name, count]) => {
      if (count > maxGroupCount) {
        maxGroupCount = count;
        topGroup = name;
      }
    });

    const hotTopic = data.hot_topics?.[0]?.name || "N/A";
    const topKeyword = data.top_keywords?.[0]?.keyword || "N/A";

    return { totalCitations, topGroup, hotTopic, topKeyword };
  }, [data]);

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
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "1.5rem" }}>
        <div>
          <h1 style={{ fontSize: "2.5rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem" }}>Research Intelligence Analytics</h1>
          <p style={{ color: "var(--slate)", fontSize: "1.1rem" }}>Longitudinal topic momentum, citations velocity, and keyword hotspots.</p>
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
          <Globe size={18} color="var(--slate)" />
          <select 
            value={selectedInstitution} 
            onChange={(e) => setSelectedInstitution(e.target.value)}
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
            <option value="">All Institutions (Consolidated)</option>
            {institutions.map((inst) => (
              <option key={inst.slug} value={inst.slug}>
                {inst.name}
              </option>
            ))}
          </select>
        </div>
      </header>

      {/* Summary Cards Grid */}
      <motion.div className="grid-4" variants={containerVariants}>
        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon"><Award size={20} /></div>
          <div className="stat-label">Total Citations</div>
          <div className="stat-value count-up">{stats.totalCitations.toLocaleString()}</div>
          <div style={{ fontSize: "0.75rem", color: "var(--slate)", display: "flex", alignItems: "center", gap: "4px" }}>
            Aggregate citation footprint <TrendingUp size={12} color="var(--green-mid)" />
          </div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "#eff6ff", color: "#3b82f6" }}><BookOpen size={20} /></div>
          <div className="stat-label">Dominant Field</div>
          <div className="stat-value count-up" style={{ fontSize: "1.2rem", fontWeight: 700, margin: "8px 0" }}>
            {stats.topGroup}
          </div>
          <div style={{ fontSize: "0.75rem", color: "var(--slate)" }}>
            Field with highest paper count
          </div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "#fffbeb", color: "#d97706" }}><TrendingUp size={20} /></div>
          <div className="stat-label">#1 Hot Topic</div>
          <div className="stat-value count-up" style={{ fontSize: "1.1rem", fontWeight: 700, margin: "8px 0" }}>
            {stats.hotTopic}
          </div>
          <div style={{ fontSize: "0.75rem", color: "var(--slate)" }}>
            Highest recent research momentum
          </div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "#fdf2f8", color: "#db2777" }}><Hash size={20} /></div>
          <div className="stat-label">Top Keyword</div>
          <div className="stat-value count-up" style={{ fontSize: "1.25rem", fontWeight: 700, margin: "8px 0" }}>
            #{stats.topKeyword}
          </div>
          <div style={{ fontSize: "0.75rem", color: "var(--slate)" }}>
            Most frequent tag in abstracts
          </div>
        </motion.div>
      </motion.div>

      {/* Loading state / Charts Layout */}
      <AnimatePresence mode="wait">
        {loading ? (
          <motion.div 
            key="loading" 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "8rem", gap: "1rem" }}
          >
            <Activity size={48} color="var(--green-mid)" className="animate-spin" />
            <p style={{ color: "var(--slate)", fontWeight: 600 }}>Analyzing and processing longitudinal dataset...</p>
          </motion.div>
        ) : (
          <motion.div 
            key="charts"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3 }}
            style={{ display: "flex", flexDirection: "column", gap: "2rem" }}
          >
            {/* Row 1: Line Chart & Area Chart */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(450px, 1fr))", gap: "2rem" }}>
              {/* Publication Output Line Chart */}
              <div className="glass" style={{ padding: "2rem", display: "flex", flexDirection: "column", minHeight: "450px" }}>
                <div style={{ marginBottom: "1.5rem" }}>
                  <h3 style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--ink)", marginBottom: "0.25rem" }}>Topic Group Publications</h3>
                  <p style={{ fontSize: "0.85rem", color: "var(--slate)" }}>Yearly counts grouped by major agricultural disciplines.</p>
                </div>
                <div style={{ flex: 1, width: "100%" }}>
                  <ResponsiveContainer width="100%" height="100%" minHeight={300} initialDimension={{ width: 600, height: 260 }}>
                    <LineChart data={pivotedYearlyByGroup} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--gray-light)" />
                      <XAxis dataKey="year" stroke="var(--gray)" tick={{ fill: "var(--gray)", fontSize: 11 }} axisLine={false} tickLine={false} />
                      <YAxis stroke="var(--gray)" tick={{ fill: "var(--gray)", fontSize: 11 }} axisLine={false} tickLine={false} width={44} tickFormatter={compactNum} />
                      <Tooltip content={<CustomTooltip />} />
                      <Legend 
                        iconType="circle"
                        wrapperStyle={{ paddingTop: "15px", fontSize: "0.8rem", fontWeight: 500 }} 
                      />
                      {allGroupNames.map((name, i) => (
                        <Line 
                          key={name}
                          type="monotone"
                          dataKey={name}
                          stroke={CHART_COLORS[i % CHART_COLORS.length]}
                          strokeWidth={2.5}
                          dot={{ r: 3, strokeWidth: 1.5 }}
                          activeDot={{ r: 5 }}
                        />
                      ))}
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Citations Growth Area Chart */}
              <div className="glass" style={{ padding: "2rem", display: "flex", flexDirection: "column", minHeight: "450px" }}>
                <div style={{ marginBottom: "1.5rem" }}>
                  <h3 style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--ink)", marginBottom: "0.25rem" }}>Citations Over Time</h3>
                  <p style={{ fontSize: "0.85rem", color: "var(--slate)" }}>Evolution of research citation impact metrics.</p>
                </div>
                <div style={{ flex: 1, width: "100%" }}>
                  <ResponsiveContainer width="100%" height="100%" minHeight={300} initialDimension={{ width: 600, height: 260 }}>
                    <AreaChart data={data?.citations_over_time || []} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
                      <defs>
                        <linearGradient id="colorCitations" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="var(--green-mid)" stopOpacity={0.3}/>
                          <stop offset="95%" stopColor="var(--green-mid)" stopOpacity={0}/>
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--gray-light)" />
                      <XAxis dataKey="year" stroke="var(--gray)" tick={{ fill: "var(--gray)", fontSize: 11 }} axisLine={false} tickLine={false} />
                      <YAxis stroke="var(--gray)" tick={{ fill: "var(--gray)", fontSize: 11 }} axisLine={false} tickLine={false} width={44} tickFormatter={compactNum} />
                      <Tooltip content={<CustomTooltip />} />
                      <Legend wrapperStyle={{ paddingTop: "15px", fontSize: "0.8rem", fontWeight: 500 }} />
                      <Area 
                        type="monotone" 
                        name="Citations"
                        dataKey="citations" 
                        stroke="var(--green-mid)" 
                        strokeWidth={3}
                        fillOpacity={1} 
                        fill="url(#colorCitations)" 
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            {/* Row 2: Bar Chart & Tag Cloud */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(450px, 1fr))", gap: "2rem" }}>
              {/* Hot Topics Horizontal Bar Chart */}
              <div className="glass" style={{ padding: "2rem", display: "flex", flexDirection: "column", minHeight: "450px" }}>
                <div style={{ marginBottom: "1.5rem" }}>
                  <h3 style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--ink)", marginBottom: "0.25rem" }}>Hottest Topics</h3>
                  <p style={{ fontSize: "0.85rem", color: "var(--slate)" }}>Top 10 topics with high paper counts in recent years (since 2020).</p>
                </div>
                <div style={{ flex: 1, width: "100%" }}>
                  <ResponsiveContainer width="100%" height="100%" minHeight={300} initialDimension={{ width: 600, height: 260 }}>
                    <BarChart 
                      layout="vertical" 
                      data={data?.hot_topics?.slice(0, 10) || []} 
                      margin={{ top: 5, right: 10, left: 10, bottom: 5 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="var(--gray-light)" />
                      <XAxis type="number" stroke="var(--gray)" tick={{ fill: "var(--gray)", fontSize: 11 }} axisLine={false} tickLine={false} />
                      <YAxis 
                        dataKey="name" 
                        type="category" 
                        stroke="var(--gray)" 
                        tick={{ fill: "var(--ink)", fontSize: 10, fontWeight: 600 }} 
                        width={150} 
                        axisLine={false} 
                        tickLine={false} 
                      />
                      <Tooltip 
                        contentStyle={{ background: "var(--surface)", border: "1px solid var(--glass-border)", borderRadius: "8px" }} 
                        itemStyle={{ color: "var(--ink)", fontWeight: 600 }}
                      />
                      <Bar 
                        name="Recent Papers"
                        dataKey="recent_count" 
                        fill="var(--green-mid)" 
                        radius={[0, 4, 4, 0]} 
                        barSize={12} 
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Top Keywords Cloud */}
              <div className="glass" style={{ padding: "2rem", display: "flex", flexDirection: "column", minHeight: "450px" }}>
                <div style={{ marginBottom: "1.5rem" }}>
                  <h3 style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--ink)", marginBottom: "0.25rem" }}>Keyword Hotspots</h3>
                  <p style={{ fontSize: "0.85rem", color: "var(--slate)" }}>Dominant keywords occurring in research outputs (since 2018).</p>
                </div>
                <div style={{ flex: 1, overflowY: "auto", paddingRight: "8px" }}>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", justifyContent: "center" }}>
                    {data?.top_keywords?.map((kw: any, index: number) => {
                      const maxCount = Math.max(...data.top_keywords.map((k: any) => k.count), 1);
                      const ratio = kw.count / maxCount;
                      const fontSize = 0.8 + ratio * 0.5; // size scaling
                      
                      return (
                        <motion.span
                          key={kw.keyword}
                          initial={{ opacity: 0, scale: 0.8 }}
                          animate={{ opacity: 0.75 + ratio * 0.25, scale: 1 }}
                          transition={{ delay: Math.min(index * 0.02, 0.5) }}
                          className="chip"
                          style={{
                            fontSize: `${fontSize}rem`,
                            padding: "6px 14px",
                            display: "inline-flex",
                            alignItems: "center",
                            gap: "8px",
                            background: ratio > 0.55 ? "var(--green-light)" : "var(--slate-light)",
                            color: ratio > 0.55 ? "var(--green-dark)" : "var(--slate-dark)",
                            border: ratio > 0.55 ? "1px solid rgba(5, 150, 105, 0.25)" : "1px solid var(--glass-border)",
                            fontWeight: ratio > 0.5 ? 700 : 500,
                            borderRadius: "99px",
                            boxShadow: ratio > 0.7 ? "0 2px 6px rgba(5, 150, 105, 0.08)" : "none"
                          }}
                        >
                          {kw.keyword}
                          <span style={{ 
                            fontSize: "0.7rem", 
                            opacity: 0.7, 
                            background: ratio > 0.55 ? "rgba(4, 120, 87, 0.1)" : "rgba(100, 116, 139, 0.1)", 
                            borderRadius: "4px", 
                            padding: "2px 5px",
                            fontWeight: 700
                          }}>
                            {kw.count}
                          </span>
                        </motion.span>
                      );
                    })}
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
