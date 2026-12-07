"use client";
import { useState, useEffect, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import Link from "next/link";
import { Lightbulb, Search, Activity, BookOpen, Filter, Target, Cpu, CheckCircle2, Copy, SlidersHorizontal, X, Check } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { api, API_BASE } from "@/lib/api";
import Pagination from "../../components/Pagination";
import Modal from "@/components/Modal";

const OPP_COLORS: Record<string, string> = {
  "SaaS platform": "#7ec98f",
  "Physical product": "#4caf6d",
  "Training program": "#a8d5b5",
  "Consulting service": "#2e7d4f",
  "Mobile app": "#81c995",
  "Hardware device": "#b2dfdb",
  "Aquaculture/Agriculture product": "#c8e6c9",
};

const FEASIBILITY_OPTS = ["", "High", "Medium", "Low"];
const IMPACT_OPTS = ["", "High", "Medium", "Low"];

function BusinessContent() {
  const searchParams = useSearchParams();
  const [data, setData] = useState<any>(null);
  const [topics, setTopics] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  
  // Filters initialized from URL
  const [feasibility, setFeasibility] = useState(searchParams.get("feasibility") || "");
  const [impact, setImpact] = useState(searchParams.get("impact") || "");
  const [oppType, setOppType] = useState(searchParams.get("opp_type") || searchParams.get("type") || "");
  const [topic, setTopic] = useState(searchParams.get("topic") || "");
  const [yearMin, setYearMin] = useState(searchParams.get("year_min") || "");
  const [query, setQuery] = useState(searchParams.get("q") || "");
  const [debouncedQuery, setDebouncedQuery] = useState(searchParams.get("q") || "");
  const [page, setPage] = useState(1);
  const [globalStats, setGlobalStats] = useState<any>({});
  const pageSize = 20;

  const [minPapers, setMinPapers] = useState(searchParams.get("min_papers") || "");
  const [isFiltersExpanded, setIsFiltersExpanded] = useState(!!(feasibility || impact || oppType || topic || yearMin || minPapers));
  const activeFiltersCount = [feasibility, impact, oppType, topic, yearMin, minPapers].filter(Boolean).length;
  
  const [selectedOppIds, setSelectedOppIds] = useState<number[]>([]);
  const [isMerging, setIsMerging] = useState(false);
  const [mergedResult, setMergedResult] = useState<any>(null);
  const [isCopied, setIsCopied] = useState(false);
  const [copiedOppId, setCopiedOppId] = useState<number | null>(null);

  const handleMerge = async () => {
    setIsMerging(true);
    try {
      const res = await fetch(`${API_BASE}/api/business/merge`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ opp_ids: selectedOppIds })
      });
      if (res.ok) {
        const resultData = await res.json();
        setMergedResult(resultData.merged_idea);
        setSelectedOppIds([]);
        setPage(1); 
      } else {
        const err = await res.json();
        alert("Failed to merge: " + (err.detail || "Unknown error"));
      }
    } catch (e) {
      console.error(e);
      alert("Error merging ideas");
    } finally {
      setIsMerging(false);
    }
  };

  // Fetch static data
  useEffect(() => {
    api.globalStats().then(setGlobalStats).catch(console.error);
    api.topics().then(res => setTopics(res.topics || [])).catch(console.error);
  }, []);

  // Debounce search
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedQuery(query);
      setPage(1);
    }, 400);
    return () => clearTimeout(handler);
  }, [query]);

  // Reset page on filter change
  useEffect(() => { setPage(1); }, [feasibility, oppType, impact, topic, yearMin, minPapers]);

  // Fetch main data
  useEffect(() => {
    setLoading(true);
    const params: Record<string, any> = {
      q: debouncedQuery,
      feasibility,
      opp_type: oppType,
      impact,
      topic,
      page: String(page),
      limit: String(pageSize),
      offset: String((page - 1) * pageSize)
    };
    if (yearMin) params.year_min = yearMin;
    if (minPapers) params.min_papers = minPapers;

    api.business(params)
      .then(setData)
      .finally(() => setLoading(false));
  }, [feasibility, oppType, impact, topic, yearMin, minPapers, debouncedQuery, page]);

  const handleClearFilters = () => {
    setQuery("");
    setFeasibility("");
    setImpact("");
    setOppType("");
    setTopic("");
    setYearMin("");
    setMinPapers("");
    setPage(1);
  };

  return (
    <motion.div className="fade-in" initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }} style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
      <header>
        <h1 style={{ fontSize: "2.5rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem" }}>
          Business Intelligence
        </h1>
        <p style={{ color: "var(--slate)", fontSize: "1.1rem" }}>
          {globalStats.total_biz_ideas?.toLocaleString() || "—"} commercialization opportunities extracted by AI
        </p>
      </header>

      {/* Redesigned Sticky Filter & Search Panel */}
      <div 
        className="glass"
        style={{ 
          position: "sticky", 
          top: "0", 
          zIndex: 40, 
          padding: "1.25rem", 
          display: "flex", 
          flexDirection: "column", 
          gap: "1rem",
          background: "var(--glass-bg)",
          backdropFilter: "blur(20px)",
          border: "1px solid var(--glass-border)",
          borderRadius: "var(--radius)",
          boxShadow: "var(--shadow-md)",
          transition: "all 0.3s var(--ease)"
        }}
      >
        {/* Main Controls Row: Search Input & Action Buttons */}
        <div style={{ display: "flex", gap: "0.75rem", alignItems: "center", width: "100%", flexWrap: "wrap" }}>
          <div className="search-bar" style={{ flex: 1, minWidth: "280px", maxWidth: "none", position: "relative", height: "46px" }}>
            <Search size={18} style={{ color: "var(--slate)", flexShrink: 0 }} />
            <input 
              type="text" 
              value={query} 
              onChange={(e) => { setQuery(e.target.value); setPage(1); }} 
              placeholder="Search ideas, targets, tech stack..."
              style={{ width: "100%", height: "100%", border: "none", outline: "none", background: "transparent" }}
            />
            {query && (
              <button 
                onClick={() => { setQuery(""); setPage(1); }}
                style={{ 
                  position: "absolute", 
                  right: "1rem", 
                  background: "transparent", 
                  border: "none", 
                  color: "var(--slate)", 
                  cursor: "pointer",
                  display: "flex",
                  alignItems: "center"
                }}
              >
                <X size={16} />
              </button>
            )}
          </div>

          <div style={{ display: "flex", gap: "0.75rem", alignItems: "center" }}>
            {/* Filter Toggle Button */}
            <button
              onClick={() => setIsFiltersExpanded(prev => !prev)}
              className={`btn ${isFiltersExpanded ? "btn-green" : "btn-ghost"}`}
              style={{ 
                display: "flex", 
                alignItems: "center", 
                gap: "8px", 
                height: "46px",
                padding: "0 1.25rem"
              }}
            >
              <SlidersHorizontal size={16} />
              <span className="hidden-mobile">Filters</span>
              {activeFiltersCount > 0 && (
                <span 
                  style={{ 
                    background: isFiltersExpanded ? "white" : "var(--green-mid)", 
                    color: isFiltersExpanded ? "var(--green-dark)" : "white", 
                    borderRadius: "50%", 
                    minWidth: "20px", 
                    height: "20px", 
                    padding: "0 6px",
                    display: "inline-flex", 
                    alignItems: "center", 
                    justifyContent: "center", 
                    fontSize: "0.72rem",
                    fontWeight: 700
                  }}
                >
                  {activeFiltersCount}
                </span>
              )}
            </button>

            {/* Clear All Button */}
            {(activeFiltersCount > 0 || query) && (
              <button 
                onClick={handleClearFilters}
                className="btn btn-ghost"
                style={{ 
                  color: "var(--danger)", 
                  borderColor: "rgba(239, 68, 68, 0.2)",
                  height: "46px",
                  padding: "0 1.25rem"
                }}
              >
                Clear All
              </button>
            )}
          </div>
        </div>

        {/* Collapsible Filter Panel */}
        <AnimatePresence initial={false}>
          {isFiltersExpanded && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: "auto", opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.2, ease: "easeInOut" }}
              style={{ overflow: "hidden" }}
            >
              <div 
                style={{ 
                  paddingTop: "1.25rem", 
                  borderTop: "1px solid var(--glass-border)", 
                  display: "grid", 
                  gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))", 
                  gap: "1.25rem" 
                }}
              >
                {/* Topic Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Domain / Topic
                  </label>
                  <select
                    value={topic}
                    onChange={(e) => { setTopic(e.target.value); setPage(1); }}
                    style={{
                      width: "100%",
                      padding: "10px 12px",
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--glass-border)",
                      background: "var(--surface)",
                      color: "var(--ink)",
                      fontWeight: 600,
                      fontSize: "0.85rem",
                      outline: "none"
                    }}
                  >
                    <option value="">All Topics</option>
                    {topics.map(t => (
                      <option key={t.slug} value={t.slug}>{t.name}</option>
                    ))}
                  </select>
                </div>

                {/* Opportunity Type Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Opportunity Type
                  </label>
                  <select
                    value={oppType}
                    onChange={(e) => { setOppType(e.target.value); setPage(1); }}
                    style={{
                      width: "100%",
                      padding: "10px 12px",
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--glass-border)",
                      background: "var(--surface)",
                      color: "var(--ink)",
                      fontWeight: 600,
                      fontSize: "0.85rem",
                      outline: "none"
                    }}
                  >
                    <option value="">All Types</option>
                    {Object.keys(OPP_COLORS).map((type, i) => (
                      <option key={`type-${i}`} value={type}>{type}</option>
                    ))}
                    {/* Add types from data if they are new */}
                    {(data?.type_counts || [])
                      .filter((c: any) => !OPP_COLORS[c.type])
                      .map((c: any, i: number) => (
                        <option key={`ctype-${i}`} value={c.type}>{c.type}</option>
                      ))
                    }
                  </select>
                </div>

                {/* Feasibility Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Feasibility
                  </label>
                  <select
                    value={feasibility}
                    onChange={(e) => { setFeasibility(e.target.value); setPage(1); }}
                    style={{
                      width: "100%",
                      padding: "10px 12px",
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--glass-border)",
                      background: "var(--surface)",
                      color: "var(--ink)",
                      fontWeight: 600,
                      fontSize: "0.85rem",
                      outline: "none"
                    }}
                  >
                    {FEASIBILITY_OPTS.map((f, i) => (
                        <option key={`f-${i}`} value={f}>{f || "Any Feasibility"}</option>
                    ))}
                  </select>
                </div>

                {/* Impact Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Commercial Impact
                  </label>
                  <select
                    value={impact}
                    onChange={(e) => { setImpact(e.target.value); setPage(1); }}
                    style={{
                      width: "100%",
                      padding: "10px 12px",
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--glass-border)",
                      background: "var(--surface)",
                      color: "var(--ink)",
                      fontWeight: 600,
                      fontSize: "0.85rem",
                      outline: "none"
                    }}
                  >
                    {IMPACT_OPTS.map((imp, i) => {
                        const countObj = data?.impact_counts?.find((c: any) => c.impact === imp);
                        return (
                            <option key={`imp-${i}`} value={imp}>
                            {imp || "Any Impact"} {countObj ? `(${countObj.count})` : ""}
                            </option>
                        );
                    })}
                  </select>
                </div>

                {/* Year Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Published Since
                  </label>
                  <select
                    value={yearMin}
                    onChange={(e) => { setYearMin(e.target.value); setPage(1); }}
                    style={{
                      width: "100%",
                      padding: "10px 12px",
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--glass-border)",
                      background: "var(--surface)",
                      color: "var(--ink)",
                      fontWeight: 600,
                      fontSize: "0.85rem",
                      outline: "none"
                    }}
                  >
                    <option value="">Any Year</option>
                    <option value="2023">2023 & Newer</option>
                    <option value="2020">2020 & Newer</option>
                    <option value="2015">2015 & Newer</option>
                  </select>
                </div>

                {/* Robustness Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Robustness
                  </label>
                  <select
                    value={minPapers}
                    onChange={(e) => { setMinPapers(e.target.value); setPage(1); }}
                    style={{
                      width: "100%",
                      padding: "10px 12px",
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--glass-border)",
                      background: "var(--surface)",
                      color: "var(--ink)",
                      fontWeight: 600,
                      fontSize: "0.85rem",
                      outline: "none"
                    }}
                  >
                    <option value="">Any Papers</option>
                    <option value="2">2+ Papers (Verified)</option>
                    <option value="5">5+ Papers (Robust)</option>
                    <option value="10">10+ Papers (Highly Robust)</option>
                  </select>
                </div>

              </div>

              {/* Type Distribution Chart included inside filter area */}
              <div style={{ marginTop: "1.5rem", paddingTop: "1.5rem", borderTop: "1px dashed var(--glass-border)" }}>
                  <div style={{ fontSize: "0.75rem", fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.05em", color: "var(--gray)", marginBottom: 12 }}>
                    Opportunity Types Overview
                  </div>
                  {loading && !data ? <div className="skeleton" style={{ height: 120 }} /> : (data?.type_counts || []).length === 0 ? (
                    <div className="empty-state" style={{ height: 120 }}><p>No opportunity data yet</p></div>
                  ) : (
                    <div style={{ height: Math.max(120, (data?.type_counts?.length || 0) * 25), width: "100%" }}>
                      <ResponsiveContainer width="100%" height="100%" initialDimension={{ width: 600, height: 260 }}>
                        <BarChart layout="vertical" data={data?.type_counts || []} margin={{ top: 0, right: 10, left: -20, bottom: 0 }}>
                          <XAxis type="number" hide />
                          <YAxis dataKey="type" type="category" axisLine={false} tickLine={false} tick={{ fontSize: 10, fill: "var(--gray)" }} width={140} tickFormatter={(val: any) => val.length > 25 ? val.substring(0, 25) + "..." : val} />
                          <Tooltip cursor={{ fill: "rgba(0,0,0,0.04)" }} contentStyle={{ borderRadius: 8, border: "none", boxShadow: "var(--shadow-sm)", fontSize: "0.8rem", background: "var(--glass-bg)", backdropFilter: "blur(20px)" }} />
                          <Bar 
                            dataKey="count" 
                            fill="var(--green-mid)" 
                            radius={[0, 4, 4, 0]} 
                            barSize={12} 
                            onClick={(e: any) => setOppType(oppType === e.type ? "" : e.type || "")} 
                            style={{ cursor: "pointer", transition: "opacity 0.2s" }}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  )}
                  {oppType && (
                    <button onClick={() => setOppType("")} style={{ marginTop: 10, fontSize: "0.7rem", color: "var(--green-mid)", cursor: "pointer", background: "none", border: "none", textDecoration: "underline" }}>
                      Clear Type Filter
                    </button>
                  )}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>


      {/* MAIN CONTENT AREA: RESULTS */}
      <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem", width: "100%" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ color: "var(--slate)", fontSize: "0.95rem", fontWeight: 600 }}>
            {loading ? (
              <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
                <Activity size={16} className="animate-spin" /> Analyzing pipeline...
              </span>
            ) : (
              <span>Found <strong style={{ color: "var(--ink)" }}>{data?.total?.toLocaleString() || 0}</strong> perfectly matched opportunities</span>
            )}
          </div>
        </div>

        <div id="business-results" style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(min(100%, 460px), 1fr))", gap: "1.25rem", alignItems: "start", scrollMarginTop: 16 }}>
          {loading && !data ? (
            Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="glass" style={{ padding: "1.5rem" }}>
                <div className="skeleton" style={{ width: "30%", height: 22, borderRadius: 99, marginBottom: 16 }} />
                <div className="skeleton" style={{ width: "90%", height: 16, marginBottom: 8 }} />
                <div className="skeleton" style={{ width: "80%", height: 16, marginBottom: 16 }} />
                <div className="skeleton" style={{ width: "100%", height: 40, borderRadius: 8 }} />
              </div>
            ))
          ) : (data?.results || []).length === 0 ? (
            <div className="glass" style={{ textAlign: "center", padding: "4rem 0", gridColumn: "1 / -1", color: "var(--slate)" }}>
              <Lightbulb size={48} style={{ margin: "0 auto 1rem", opacity: 0.2 }} />
              <h3 style={{ marginBottom: "0.5rem" }}>No exact matches found</h3>
              <p>Try loosening your filters or searching a broader keyword.</p>
            </div>
          ) : (
            <AnimatePresence mode="popLayout">
              {(data?.results || []).map((opp: any, i: number) => (
                <motion.div
                  key={opp.id}
                  className="glass card-hover"
                  style={{ 
                    padding: "1.5rem", display: "flex", flexDirection: "column", position: "relative"
                  }}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: Math.min(i * 0.03, 0.3) }}
                  layout
                >
                  {isMerging && selectedOppIds.includes(opp.id) && (
                    <div style={{
                      position: "absolute", inset: 0, borderRadius: "inherit",
                      background: "var(--glass-bg)", backdropFilter: "blur(4px)",
                      display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center",
                      zIndex: 10, color: "var(--slate)", fontWeight: 600, gap: "0.5rem"
                    }}>
                      <Activity className="animate-spin" size={24} />
                      Synthesizing...
                    </div>
                  )}
                  {/* Top Badges */}
                  <div style={{ display: "flex", gap: 8, marginBottom: 14, flexWrap: "wrap", alignItems: "center" }}>
                    <label style={{ 
                      display: "flex", 
                      alignItems: "center", 
                      gap: 6, 
                      cursor: "pointer", 
                      marginRight: "auto",
                      fontSize: "0.8rem",
                      fontWeight: 600,
                      color: selectedOppIds.includes(opp.id) ? "var(--green-dark)" : "var(--slate)"
                    }}>
                      <input 
                        type="checkbox" 
                        checked={selectedOppIds.includes(opp.id)} 
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSelectedOppIds(prev => [...prev, opp.id]);
                          } else {
                            setSelectedOppIds(prev => prev.filter(id => id !== opp.id));
                          }
                        }}
                        style={{ width: 16, height: 16, cursor: "pointer", accentColor: "var(--green-mid)" }}
                      />
                      {selectedOppIds.includes(opp.id) ? "Selected for Merge" : "Select to Merge"}
                    </label>
                    <span className="badge" style={{
                      background: OPP_COLORS[opp.type] ? OPP_COLORS[opp.type] + "30" : "var(--green-light)",
                      color: OPP_COLORS[opp.type] || "var(--green-mid)",
                      fontSize: "0.75rem", padding: "4px 10px"
                    }}>
                      <Lightbulb size={12} style={{ marginRight: 4 }} /> {opp.type}
                    </span>
                    <span className={`badge ${opp.feasibility === "High" ? "badge-black" : "badge-gray"}`} style={{ fontSize: "0.75rem", padding: "4px 10px" }}>
                      <CheckCircle2 size={12} style={{ marginRight: 4 }} /> {opp.feasibility} Feasibility
                    </span>
                    <span className={`badge ${opp.impact === "High" ? "badge-green" : "badge-gray"}`} style={{ fontSize: "0.75rem", padding: "4px 10px" }}>
                      <Activity size={12} style={{ marginRight: 4 }} /> {opp.impact} Impact
                    </span>
                    
                    <button 
                      className="btn btn-ghost" 
                      style={{ marginLeft: "auto", padding: "4px 8px", fontSize: "0.7rem", display: "flex", alignItems: "center", gap: 4 }}
                      onClick={() => {
                        navigator.clipboard.writeText(`[${opp.type}] ${opp.idea}`);
                        setCopiedOppId(opp.id);
                        setTimeout(() => setCopiedOppId(null), 2000);
                      }}
                    >
                      {copiedOppId === opp.id ? (
                        <><Check size={12} style={{ color: "var(--green-mid)" }} /> Copied</>
                      ) : (
                        <><Copy size={12} /> Copy Idea</>
                      )}
                    </button>
                  </div>
                  
                  <p style={{ fontSize: "1.05rem", fontWeight: 600, lineHeight: 1.5, marginBottom: 16, color: "var(--ink)", flex: 1 }}>
                    {opp.idea}
                  </p>
                  
                  {/* Rich Data Grid */}
                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem", marginBottom: 16 }}>
                    {opp.target_customers && (
                      <div style={{ padding: "0.75rem", borderRadius: 8, background: "rgba(0,0,0,0.02)", border: "1px solid var(--glass-border)" }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.7rem", fontWeight: 700, textTransform: "uppercase", color: "var(--gray)", marginBottom: 6 }}>
                          <Target size={12} /> Target Customers
                        </div>
                        <div style={{ fontSize: "0.85rem", color: "var(--slate)", lineHeight: 1.4 }}>
                          {opp.target_customers}
                        </div>
                      </div>
                    )}
                    
                    {opp.tech_stack && (
                      <div style={{ padding: "0.75rem", borderRadius: 8, background: "rgba(0,0,0,0.02)", border: "1px solid var(--glass-border)" }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.7rem", fontWeight: 700, textTransform: "uppercase", color: "var(--gray)", marginBottom: 6 }}>
                          <Cpu size={12} /> Technology Stack
                        </div>
                        <div style={{ fontSize: "0.85rem", color: "var(--slate)", lineHeight: 1.4 }}>
                          {opp.tech_stack}
                        </div>
                      </div>
                    )}
                  </div>
                  
                  {opp.revenue_model && (
                    <div style={{
                      padding: "0.6rem 0.85rem", borderRadius: 8,
                      background: "var(--green-light)", fontSize: "0.85rem", color: "var(--ink)",
                      marginBottom: 16, border: "1px solid rgba(0,0,0,0.05)"
                    }}>
                      <strong style={{ color: "var(--green-mid)" }}>Revenue Model: </strong>
                      {opp.revenue_model}
                    </div>
                  )}
                  
                  {/* Origin Papers */}
                  {opp.papers && opp.papers.length > 0 && (
                    <div style={{ marginTop: "1rem", paddingTop: "1rem", borderTop: "1px solid var(--glass-border)" }}>
                      <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: "0.5rem" }}>
                        Origin Papers
                      </div>
                      <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
                        {opp.papers.map((p: any) => (
                          <div key={p.id} style={{ display: "flex", alignItems: "flex-start", gap: 8 }}>
                            <BookOpen size={14} style={{ flexShrink: 0, marginTop: 2, color: "var(--gray)" }} />
                            <Link href={`/papers/${encodeURIComponent(p.id)}`} style={{ textDecoration: "none", flex: 1 }}>
                              <span 
                                style={{ fontSize: "0.85rem", fontStyle: "italic", lineHeight: 1.4, color: "var(--slate)", transition: "color 0.2s" }} 
                                className="hover-green"
                                onMouseEnter={(e) => (e.currentTarget.style.color = "var(--green-mid)")}
                                onMouseLeave={(e) => (e.currentTarget.style.color = "var(--slate)")}
                              >
                                {p.title}
                              </span>
                            </Link>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Closely Related Ideas */}
                  {opp.relevant_ideas && opp.relevant_ideas.length > 0 && (
                    <div style={{ marginTop: "1.25rem", padding: "1rem", background: "rgba(255,255,255,0.4)", borderRadius: 12, border: "1px solid var(--glass-border)" }}>
                      <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--green-dark)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: "0.75rem", display: "flex", alignItems: "center", gap: 6 }}>
                        ✨ Closely Related Opportunities
                      </div>
                      <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
                        {opp.relevant_ideas.map((ri: any) => {
                          const isRiSelected = selectedOppIds.includes(ri.id);
                          return (
                            <div 
                              key={ri.id} 
                              onClick={() => {
                                if (isRiSelected) {
                                  setSelectedOppIds(selectedOppIds.filter(id => id !== ri.id));
                                } else {
                                  setSelectedOppIds([...selectedOppIds, ri.id]);
                                }
                              }}
                              style={{ 
                                padding: "0.75rem", 
                                background: isRiSelected ? "var(--green-light)" : "var(--surface)", 
                                border: isRiSelected ? "1px solid var(--green-mid)" : "1px solid var(--glass-border)",
                                borderRadius: 8, 
                                fontSize: "0.85rem", 
                                color: isRiSelected ? "var(--green-dark)" : "var(--slate)", 
                                cursor: "pointer",
                                transition: "all 0.2s"
                              }}
                              className="hover-shadow-sm"
                            >
                              <div style={{ fontWeight: isRiSelected ? 700 : 500, marginBottom: 4, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                                <span>{isRiSelected ? "Selected for Merge" : "Click to select for merge"}</span>
                                {isRiSelected && <CheckCircle2 size={14} />}
                              </div>
                              <div style={{ opacity: isRiSelected ? 1 : 0.8 }}>{ri.idea}</div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}
                </motion.div>
              ))}
            </AnimatePresence>
          )}
        </div>

        {/* Pagination */}
        {!loading && data?.total > pageSize && (
          <div style={{ marginTop: "2.5rem", padding: "1.5rem", background: "var(--glass)", borderRadius: 12, border: "1px solid var(--glass-border)" }}>
            <Pagination 
              currentPage={page}
              totalPages={Math.ceil((data?.total ?? 0) / pageSize)}
              onPageChange={(p) => { setPage(p); document.getElementById("business-results")?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
              disabled={loading}
            />
          </div>
        )}
      </div>

      {/* Floating Action Bar */}
      <AnimatePresence>
        {selectedOppIds.length >= 2 && (
          <motion.div
            initial={{ opacity: 0, y: 50 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 50 }}
            style={{
              position: "fixed",
              bottom: "2rem",
              left: "50%",
              transform: "translateX(-50%)",
              background: "var(--glass-bg)",
              backdropFilter: "blur(20px)",
              border: "1px solid var(--green-mid)",
              boxShadow: "0 10px 30px rgba(0,255,100,0.15)",
              padding: "1rem 1.5rem",
              borderRadius: "999px",
              display: "flex",
              alignItems: "center",
              gap: "1.5rem",
              zIndex: 100
            }}
          >
            <span style={{ fontWeight: 600, color: "var(--ink)" }}>
              {selectedOppIds.length} ideas selected
            </span>
            <div style={{ display: "flex", gap: "0.75rem" }}>
              <button 
                onClick={() => setSelectedOppIds([])}
                className="btn btn-ghost"
                style={{ padding: "0.5rem 1rem", height: "auto" }}
              >
                Cancel
              </button>
              <button
                onClick={handleMerge}
                className="btn btn-green"
                disabled={isMerging}
                style={{ padding: "0.5rem 1.25rem", height: "auto", display: "flex", alignItems: "center", gap: 8 }}
              >
                {isMerging ? <Activity size={16} className="animate-spin" /> : <Cpu size={16} />}
                Merge with AI
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Synthesis Complete Modal */}
      <Modal
        isOpen={!!mergedResult}
        onClose={() => { setMergedResult(null); setIsCopied(false); }}
        title="✨ AI Synthesis Complete! ✨"
        subtitle="We've merged the selected ideas into this highly robust master opportunity."
        maxWidth="600px"
        footer={
          <>
            <button 
              onClick={() => {
                navigator.clipboard.writeText(mergedResult?.idea || "");
                setIsCopied(true);
                setTimeout(() => setIsCopied(false), 2000);
              }}
              className="btn btn-ghost" 
              style={{ flex: 1, padding: "0.75rem", display: "flex", alignItems: "center", justifyContent: "center" }}
            >
              {isCopied ? (
                <><CheckCircle2 size={16} style={{ marginRight: 6, color: "var(--green-mid)" }} /> Copied!</>
              ) : (
                <><Copy size={16} style={{ marginRight: 6 }} /> Copy Idea</>
              )}
            </button>
            <button 
              onClick={() => {
                setMergedResult(null);
                setIsCopied(false);
              }}
              className="btn btn-green" 
              style={{ flex: 1, padding: "0.75rem" }}
            >
              <CheckCircle2 size={16} style={{ marginRight: 6 }} /> Awesome, continue
            </button>
          </>
        }
      >
        {mergedResult && (
          <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
            <div style={{ padding: "1rem", background: "rgba(255,255,255,0.6)", borderRadius: "12px", border: "1px solid var(--glass-border)" }}>
              <strong style={{ display: "block", color: "var(--green-dark)", marginBottom: "0.5rem", fontSize: "0.85rem", textTransform: "uppercase" }}>Master Idea</strong>
              <div style={{ color: "var(--ink)", fontWeight: 600, lineHeight: 1.5 }}>{mergedResult.idea}</div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
              {mergedResult.target_customers && (
                <div style={{ padding: "1rem", background: "rgba(255,255,255,0.6)", borderRadius: "12px", border: "1px solid var(--glass-border)" }}>
                  <strong style={{ display: "block", color: "var(--green-dark)", marginBottom: "0.5rem", fontSize: "0.75rem", textTransform: "uppercase" }}>Target Customers</strong>
                  <div style={{ color: "var(--slate)", fontSize: "0.85rem" }}>{mergedResult.target_customers}</div>
                </div>
              )}
              {mergedResult.tech_stack && (
                <div style={{ padding: "1rem", background: "rgba(255,255,255,0.6)", borderRadius: "12px", border: "1px solid var(--glass-border)" }}>
                  <strong style={{ display: "block", color: "var(--green-dark)", marginBottom: "0.5rem", fontSize: "0.75rem", textTransform: "uppercase" }}>Tech Stack</strong>
                  <div style={{ color: "var(--slate)", fontSize: "0.85rem" }}>{mergedResult.tech_stack}</div>
                </div>
              )}
            </div>

            {mergedResult.revenue_model && (
              <div style={{ padding: "1rem", background: "rgba(255,255,255,0.6)", borderRadius: "12px", border: "1px solid var(--glass-border)" }}>
                <strong style={{ display: "block", color: "var(--green-dark)", marginBottom: "0.5rem", fontSize: "0.75rem", textTransform: "uppercase" }}>Revenue Model</strong>
                <div style={{ color: "var(--slate)", fontSize: "0.85rem" }}>{mergedResult.revenue_model}</div>
              </div>
            )}
          </div>
        )}
      </Modal>
    </motion.div>
  );
}

export default function BusinessPage() {
  return (
    <Suspense fallback={<div style={{ padding: "4rem", textAlign: "center", color: "var(--slate)" }}>Loading Business Intelligence...</div>}>
      <BusinessContent />
    </Suspense>
  );
}

