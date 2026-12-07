"use client";

import { useState, useEffect, useMemo, Suspense } from "react";
import { api, API_BASE } from "../../lib/api";
import { useRouter, useSearchParams } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { 
  Search, 
  Activity, 
  SlidersHorizontal, 
  TrendingUp, 
  Calendar, 
  Award, 
  Bookmark, 
  X, 
  ShieldAlert,
  ArrowRight,
  Sparkles,
  BookOpen,
  Download
} from "lucide-react";
import Pagination from "../../components/Pagination";

const CITATION_STOPS = [0, 5, 10, 25, 50, 100, 250, 500, 1000, 2000];

function SearchPageContent() {
  const router = useRouter();
  const searchParams = useSearchParams();

  // Read URL search params on mount or param updates
  const urlQ = searchParams?.get("q") || "";
  const urlTopic = searchParams?.get("topic") || "";
  const urlInstitution = searchParams?.get("institution") || "";
  const urlFunder = searchParams?.get("funder") || "";
  const urlAuthor = searchParams?.get("author") || "";
  const urlYearFrom = searchParams?.get("year_from") ? Number(searchParams.get("year_from")) : 1990;
  const urlYearTo = searchParams?.get("year_to") ? Number(searchParams.get("year_to")) : new Date().getFullYear() + 1;
  const urlMinCitations = searchParams?.get("min_citations") ? Number(searchParams.get("min_citations")) : 0;
  const urlWorkType = searchParams?.get("work_type") || "";
  const urlIsPeerReviewed = searchParams?.get("is_peer_reviewed") || "";
  const urlPage = searchParams?.get("page") ? Number(searchParams.get("page")) : 1;

  // State management
  const [query, setQuery] = useState(urlQ);
  const [selectedTopic, setSelectedTopic] = useState(urlTopic);
  const [selectedInstitution, setSelectedInstitution] = useState(urlInstitution);
  const [selectedFunder, setSelectedFunder] = useState(urlFunder);
  const [author, setAuthor] = useState(urlAuthor);
  const [yearFrom, setYearFrom] = useState(urlYearFrom);
  const [yearTo, setYearTo] = useState(urlYearTo);
  const [minCitations, setMinCitations] = useState(urlMinCitations);
  const [selectedWorkType, setSelectedWorkType] = useState(urlWorkType);
  const [isPeerReviewed, setIsPeerReviewed] = useState(urlIsPeerReviewed);
  const [page, setPage] = useState(urlPage);

  const [results, setResults] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [topics, setTopics] = useState<any[]>([]);
  const [institutions, setInstitutions] = useState<any[]>([]);
  const [isFiltersExpanded, setIsFiltersExpanded] = useState(false);

  const pageSize = 10;

  // Compute readable names for selected topic and institution slugs
  const selectedTopicName = useMemo(() => {
    if (!selectedTopic) return "";
    const t = topics.find(topic => topic.slug === selectedTopic);
    return t ? t.name : selectedTopic.replace(/_/g, " ");
  }, [selectedTopic, topics]);

  const selectedInstitutionName = useMemo(() => {
    if (!selectedInstitution) return "";
    const inst = institutions.find(i => i.slug === selectedInstitution);
    return inst ? inst.name : selectedInstitution.replace(/_/g, " ");
  }, [selectedInstitution, institutions]);

  // Count active filters (excluding query string)
  const activeFiltersCount = useMemo(() => {
    let count = 0;
    if (selectedTopic) count++;
    if (selectedInstitution) count++;
    if (selectedFunder) count++;
    if (author) count++;
    if (yearFrom !== 1990 || yearTo !== new Date().getFullYear() + 1) count++;
    if (minCitations > 0) count++;
    return count;
  }, [selectedTopic, selectedInstitution, selectedFunder, author, yearFrom, yearTo, minCitations]);

  // Sync funder query param if it changes from route level (e.g. redirected from funding page)
  useEffect(() => {
    setSelectedFunder(urlFunder);
  }, [urlFunder]);

  // Fetch topics and institutions on mount
  useEffect(() => {
    api.topics().then(res => setTopics(res || [])).catch(console.error);
    api.institutions().then(res => setInstitutions(res || [])).catch(console.error);
  }, []);

  // Debounced URL updates when states change
  useEffect(() => {
    const handler = setTimeout(() => {
      const params = new URLSearchParams();
      if (query) params.set("q", query);
      if (selectedTopic) params.set("topic", selectedTopic);
      if (selectedInstitution) params.set("institution", selectedInstitution);
      if (selectedFunder) params.set("funder", selectedFunder);
      if (author) params.set("author", author);
      if (yearFrom !== 1990) params.set("year_from", String(yearFrom));
      if (yearTo !== new Date().getFullYear() + 1) params.set("year_to", String(yearTo));
      if (minCitations > 0) params.set("min_citations", String(minCitations));
      if (selectedWorkType) params.set("work_type", selectedWorkType);
      if (isPeerReviewed) params.set("is_peer_reviewed", isPeerReviewed);
      if (page > 1) params.set("page", String(page));

      router.replace(`/search?${params.toString()}`);
    }, 400);

    return () => clearTimeout(handler);
  }, [query, selectedTopic, selectedInstitution, selectedFunder, author, yearFrom, yearTo, minCitations, selectedWorkType, isPeerReviewed, page]);

  // Query search results when searchParams in URL change
  useEffect(() => {
    setLoading(true);
    
    api.search({
      q: urlQ,
      topic: urlTopic,
      institution: urlInstitution,
      funder: urlFunder,
      author: urlAuthor,
      year_from: urlYearFrom,
      year_to: urlYearTo,
      min_citations: urlMinCitations,
      work_type: urlWorkType,
      is_peer_reviewed: urlIsPeerReviewed,
      limit: pageSize,
      offset: (urlPage - 1) * pageSize
    })
      .then(data => {
        setResults(data.results || []);
        setTotal(data.total || 0);
        setLoading(false);
      })
      .catch(err => {
        console.error("Search query failed", err);
        setLoading(false);
      });
  }, [searchParams, urlQ, urlTopic, urlInstitution, urlFunder, urlAuthor, urlYearFrom, urlYearTo, urlMinCitations, urlWorkType, urlIsPeerReviewed, urlPage]);

  // Reset all filters to default
  const handleClearFilters = () => {
    setQuery("");
    setSelectedTopic("");
    setSelectedInstitution("");
    setSelectedFunder("");
    setAuthor("");
    setYearFrom(1990);
    setYearTo(new Date().getFullYear() + 1);
    setMinCitations(0);
    setSelectedWorkType("");
    setIsPeerReviewed("");
    setPage(1);
  };

  const handleExport = () => {

    const params = new URLSearchParams();
    if (query) params.set("q", query);
    if (selectedTopic) params.set("topic", selectedTopic);
    if (selectedInstitution) params.set("institution", selectedInstitution);
    if (selectedFunder) params.set("funder", selectedFunder);
    if (author) params.set("author", author);
    if (yearFrom !== 1990) params.set("year_from", String(yearFrom));
    if (yearTo !== new Date().getFullYear() + 1) params.set("year_to", String(yearTo));
    if (minCitations > 0) params.set("min_citations", String(minCitations));
    if (selectedWorkType) params.set("work_type", selectedWorkType);
    if (isPeerReviewed) params.set("is_peer_reviewed", isPeerReviewed);
    
    window.open(`${API_BASE}/api/export/papers?${params.toString()}`, '_blank');
  };

  // Check if any filter is active
  const hasActiveFilters = useMemo(() => {
    return (
      query !== "" ||
      selectedTopic !== "" ||
      selectedInstitution !== "" ||
      selectedFunder !== "" ||
      author !== "" ||
      yearFrom !== 1990 ||
      yearTo !== new Date().getFullYear() + 1 ||
      minCitations > 0 ||
      selectedWorkType !== "" ||
      isPeerReviewed !== ""
    );
  }, [query, selectedTopic, selectedInstitution, selectedFunder, author, yearFrom, yearTo, minCitations, selectedWorkType, isPeerReviewed]);

  // Safe React JSX text highlighting
  const highlightText = (text: string, searchStr: string) => {
    if (!text) return null;
    if (!searchStr || !searchStr.trim()) {
      return <span>{text}</span>;
    }
    const cleanSearch = searchStr.trim().replace(/[-\/\\^$*+?.()|[\]{}]/g, '\\$&');
    const words = cleanSearch.split(/\s+/).filter(w => w.length > 1);
    if (words.length === 0) return <span>{text}</span>;

    const regex = new RegExp(`(${words.join("|")})`, "gi");
    const parts = text.split(regex);

    return (
      <span>
        {parts.map((part, i) =>
          regex.test(part) ? (
            <mark key={i} style={{ backgroundColor: "rgba(5, 150, 105, 0.18)", color: "var(--green-dark)", fontWeight: 700, borderRadius: "3px", padding: "0px 2px" }}>
              {part}
            </mark>
          ) : (
            <span key={i}>{part}</span>
          )
        )}
      </span>
    );
  };

  // Pagination count
  const totalPages = Math.ceil(total / pageSize);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
      <header>
        <h1 style={{ fontSize: "2.5rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem" }}>
          Deep Search
        </h1>
        <p style={{ color: "var(--slate)", fontSize: "1.1rem" }}>
          Full-text index search over papers, key findings, and identified research gaps.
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
              placeholder="Search by keywords, author names, journal, or gaps..."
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

            {/* Export CSV Button */}
            <button 
              onClick={handleExport}
              className="btn btn-ghost"
              style={{ 
                color: "var(--ink)", 
                borderColor: "var(--glass-border)",
                height: "46px",
                padding: "0 1.25rem",
                display: "flex",
                alignItems: "center",
                gap: "8px",
                background: "var(--surface)"
              }}
            >
              <Download size={16} /> Export CSV
            </button>

            {/* Clear All Button */}
            {hasActiveFilters && (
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
                {/* Author Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Author Name
                  </label>
                  <input
                    type="text"
                    value={author}
                    onChange={(e) => { setAuthor(e.target.value); setPage(1); }}
                    placeholder="Search by author name..."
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
                  />
                </div>
                {/* Topic Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Research Topic
                  </label>
                  <select
                    value={selectedTopic}
                    onChange={(e) => { setSelectedTopic(e.target.value); setPage(1); }}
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

                {/* Institution Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Partner Institution
                  </label>
                  <select
                    value={selectedInstitution}
                    onChange={(e) => { setSelectedInstitution(e.target.value); setPage(1); }}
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
                    <option value="">All Institutions</option>
                    {institutions.map(i => (
                      <option key={i.slug} value={i.slug}>{i.name}</option>
                    ))}
                  </select>
                </div>

                {/* Year Range */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Publication Years
                  </label>
                  <div style={{ display: "flex", gap: "8px", alignItems: "center" }}>
                    <input 
                      type="number"
                      value={yearFrom}
                      onChange={(e) => { setYearFrom(Number(e.target.value)); setPage(1); }}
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
                      min={1990}
                      max={2030}
                    />
                    <span style={{ fontSize: "0.85rem", color: "var(--slate)" }}>to</span>
                    <input 
                      type="number"
                      value={yearTo}
                      onChange={(e) => { setYearTo(Number(e.target.value)); setPage(1); }}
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
                      min={1990}
                      max={2030}
                    />
                  </div>
                </div>

                {/* Min Citations */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                      Min Citations
                    </label>
                    <span style={{ fontSize: "0.8rem", fontWeight: 700, color: "var(--green-mid)" }}>{minCitations === 2000 ? "2000+" : `${minCitations}+`}</span>
                  </div>
                  <input 
                    type="range"
                    value={CITATION_STOPS.includes(minCitations) ? CITATION_STOPS.indexOf(minCitations) : 0}
                    min={0}
                    max={CITATION_STOPS.length - 1}
                    step={1}
                    onChange={(e) => { setMinCitations(CITATION_STOPS[Number(e.target.value)]); setPage(1); }}
                    style={{ width: "100%", cursor: "pointer", accentColor: "var(--green-mid)", marginTop: "4px" }}
                  />
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.65rem", color: "var(--slate)", marginTop: "2px" }}>
                    <span>0</span>
                    <span>100</span>
                    <span>500</span>
                    <span>2000+</span>
                  </div>
                </div>

                {/* Work Type — disabled: data not yet populated */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px", opacity: 0.45, pointerEvents: "none" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Work Type
                  </label>
                  <div style={{
                    width: "100%",
                    padding: "10px 12px",
                    borderRadius: "var(--radius-sm)",
                    border: "1px solid var(--glass-border)",
                    background: "var(--slate-light)",
                    color: "var(--slate)",
                    fontWeight: 500,
                    fontSize: "0.85rem",
                    display: "flex",
                    alignItems: "center",
                    gap: 6,
                  }}>
                    <span style={{ fontSize: "0.7rem" }}>🔒</span> Not yet available
                  </div>
                </div>

                {/* Peer Review Status — disabled: data not yet populated */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px", opacity: 0.45, pointerEvents: "none" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Peer Review Status
                  </label>
                  <div style={{
                    padding: "10px 12px",
                    borderRadius: "var(--radius-sm)",
                    border: "1px solid var(--glass-border)",
                    background: "var(--slate-light)",
                    color: "var(--slate)",
                    fontWeight: 500,
                    fontSize: "0.85rem",
                    display: "flex",
                    alignItems: "center",
                    gap: 6,
                  }}>
                    <span style={{ fontSize: "0.7rem" }}>🔒</span> Not yet available
                  </div>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Horizontal Active Filter Chips */}
        {!isFiltersExpanded && hasActiveFilters && (
          <div style={{ display: "flex", gap: "6px", flexWrap: "wrap", alignItems: "center", paddingTop: "0.25rem", borderTop: "1px solid var(--glass-border)" }}>
            <span style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", marginRight: "4px" }}>Active Filters:</span>
            {author && (
              <span className="badge badge-green" style={{ textTransform: "none", fontSize: "0.75rem", gap: "8px", padding: "4px 10px" }}>
                Author: {author}
                <X size={12} style={{ cursor: "pointer", display: "inline-block" }} onClick={() => { setAuthor(""); setPage(1); }} />
              </span>
            )}
            {selectedTopic && (
              <span className="badge badge-green" style={{ textTransform: "none", fontSize: "0.75rem", gap: "8px", padding: "4px 10px" }}>
                Topic: {selectedTopicName}
                <X size={12} style={{ cursor: "pointer", display: "inline-block" }} onClick={() => { setSelectedTopic(""); setPage(1); }} />
              </span>
            )}
            {selectedInstitution && (
              <span className="badge badge-green" style={{ textTransform: "none", fontSize: "0.75rem", gap: "8px", padding: "4px 10px" }}>
                Institution: {selectedInstitutionName}
                <X size={12} style={{ cursor: "pointer", display: "inline-block" }} onClick={() => { setSelectedInstitution(""); setPage(1); }} />
              </span>
            )}
            {selectedFunder && (
              <span className="badge badge-green" style={{ textTransform: "none", fontSize: "0.75rem", gap: "8px", padding: "4px 10px" }}>
                Funder: {selectedFunder}
                <X size={12} style={{ cursor: "pointer", display: "inline-block" }} onClick={() => { setSelectedFunder(""); setPage(1); }} />
              </span>
            )}
            {(yearFrom !== 1990 || yearTo !== new Date().getFullYear() + 1) && (
              <span className="badge badge-green" style={{ textTransform: "none", fontSize: "0.75rem", gap: "8px", padding: "4px 10px" }}>
                Years: {yearFrom} - {yearTo}
                <X size={12} style={{ cursor: "pointer", display: "inline-block" }} onClick={() => { setYearFrom(1990); setYearTo(new Date().getFullYear() + 1); setPage(1); }} />
              </span>
            )}
            {minCitations > 0 && (
              <span className="badge badge-green" style={{ textTransform: "none", fontSize: "0.75rem", gap: "8px", padding: "4px 10px" }}>
                Citations: ≥{minCitations}
                <X size={12} style={{ cursor: "pointer", display: "inline-block" }} onClick={() => { setMinCitations(0); setPage(1); }} />
              </span>
            )}
          </div>
        )}
      </div>

      {/* Main Results Listing */}
      <main style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
        {/* Results Summary */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ color: "var(--slate)", fontSize: "0.9rem", fontWeight: 600 }}>
            {loading ? (
              <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
                <Activity size={14} className="animate-spin" /> Fetching matches...
              </span>
            ) : (
              <span>Found {total.toLocaleString()} papers matching criteria</span>
            )}
          </div>
        </div>

        {/* Results Cards List */}
        <AnimatePresence mode="wait">
          {loading ? (
            <motion.div 
              key="loading" 
              initial={{ opacity: 0 }} 
              animate={{ opacity: 1 }} 
              exit={{ opacity: 0 }}
              style={{ display: "flex", flexDirection: "column", gap: "1rem" }}
            >
              {Array.from({ length: 3 }).map((_, i) => (
                <div key={i} className="glass" style={{ height: "180px", padding: "1.5rem", display: "flex", flexDirection: "column", gap: "12px" }}>
                  <div className="skeleton" style={{ height: "24px", width: "70%" }} />
                  <div className="skeleton" style={{ height: "16px", width: "40%" }} />
                  <div className="skeleton" style={{ height: "60px", width: "100%" }} />
                </div>
              ))}
            </motion.div>
          ) : results.length === 0 ? (
            <motion.div 
              key="empty" 
              initial={{ opacity: 0 }} 
              animate={{ opacity: 1 }} 
              exit={{ opacity: 0 }}
              className="empty-state" 
              style={{ height: 350, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center" }}
            >
              <ShieldAlert size={48} color="var(--slate)" style={{ marginBottom: "1rem", opacity: 0.5 }} />
              <h3 style={{ fontSize: "1.1rem", fontWeight: 700, color: "var(--ink)", marginBottom: "0.25rem" }}>No Publications Found</h3>
              <p style={{ fontSize: "0.85rem", color: "var(--slate)" }}>Try removing filter facets or softening keywords.</p>
            </motion.div>
          ) : (
            <motion.div 
              key="list" 
              initial={{ opacity: 0 }} 
              animate={{ opacity: 1 }} 
              exit={{ opacity: 0 }}
              style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}
            >
              {results.map((paper) => (
                <article 
                  key={paper.id} 
                  className="paper-card"
                  onClick={() => router.push(`/papers/${encodeURIComponent(paper.id)}`)}
                  style={{ position: "relative" }}
                >
                  {/* Top Row Badges */}
                  <div style={{ display: "flex", gap: "6px", flexWrap: "wrap", marginBottom: "0.75rem" }}>
                    {paper.year && (
                      <span className="badge badge-gray" style={{ fontSize: "0.7rem", padding: "2px 8px" }}>
                        <Calendar size={12} style={{ display: "inline", marginRight: 4, verticalAlign: "text-bottom" }} />
                        {paper.year}
                      </span>
                    )}
                    {paper.work_type && (
                      <span className="badge badge-gray" style={{ fontSize: "0.7rem", padding: "2px 8px" }}>
                        {paper.work_type}
                      </span>
                    )}
                    {paper.is_peer_reviewed === "True" && (
                      <span className="badge badge-live" style={{ fontSize: "0.7rem", padding: "2px 8px" }}>
                        Peer Reviewed
                      </span>
                    )}
                    {paper.open_access_status === "gold" && (
                      <span className="badge badge-green" style={{ fontSize: "0.7rem", padding: "2px 8px", textTransform: "capitalize" }}>
                        Open Access
                      </span>
                    )}
                  </div>

                  {/* Paper Title */}
                  <h3 style={{ fontSize: "1.15rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem", lineHeight: 1.35 }}>
                    {highlightText(paper.title, urlQ)}
                  </h3>

                  {/* Authors List */}
                  <div style={{ fontSize: "0.85rem", color: "var(--green-mid)", fontWeight: 600, marginBottom: "0.75rem" }}>
                    {highlightText(paper.authors, urlQ)}
                  </div>

                  {/* Summary Excerpt */}
                  {paper.summary && (
                    <p style={{ 
                      fontSize: "0.9rem", 
                      color: "var(--slate-dark)", 
                      lineHeight: 1.5, 
                      marginBottom: "1rem",
                      display: "-webkit-box",
                      WebkitLineClamp: 3,
                      WebkitBoxOrient: "vertical",
                      overflow: "hidden"
                    }}>
                      {highlightText(paper.summary, urlQ)}
                    </p>
                  )}

                  {/* Bangladesh Context Preview */}
                  {paper.bangladesh_context && (
                    <div style={{ 
                      fontSize: "0.8rem", 
                      backgroundColor: "var(--green-light)", 
                      borderLeft: "3px solid var(--green-mid)", 
                      padding: "6px 12px", 
                      borderRadius: "0 4px 4px 0",
                      marginBottom: "1rem",
                      color: "var(--green-dark)",
                      fontWeight: 500
                    }}>
                      <Sparkles size={12} style={{ display: "inline", marginRight: 4, verticalAlign: "middle" }} />
                      <strong>Local Impact:</strong> {highlightText(paper.bangladesh_context, urlQ)}
                    </div>
                  )}

                  {/* Card Footer Info */}
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderTop: "1px solid var(--glass-border)", paddingTop: "0.75rem", fontSize: "0.8rem" }}>
                    <div style={{ display: "flex", gap: "12px", color: "var(--slate)", fontWeight: 500 }}>
                      {paper.journal && (
                        <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                          <BookOpen size={12} /> {paper.journal}
                        </span>
                      )}
                      <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                        <Award size={12} /> {paper.citations || 0} Citations
                      </span>
                    </div>

                    <button 
                      className="btn btn-ghost"
                      style={{ padding: "4px 10px", fontSize: "0.75rem", border: "1px solid var(--glass-border)" }}
                    >
                      Explore <ArrowRight size={12} style={{ display: "inline", marginLeft: 4 }} />
                    </button>
                  </div>
                </article>
              ))}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Pagination Controls */}
        {!loading && totalPages > 1 && (
          <Pagination 
            currentPage={page}
            totalPages={totalPages}
            onPageChange={setPage}
            disabled={loading}
          />
        )}
      </main>
    </div>
  );
}

export default function SearchPage() {
  return (
    <Suspense fallback={
      <div style={{ display: "flex", justifyContent: "center", padding: "4rem", color: "var(--green-mid)" }}>
        <Activity size={32} className="animate-spin" />
      </div>
    }>
      <SearchPageContent />
    </Suspense>
  );
}
