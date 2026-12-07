"use client";
import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { Compass, Search, Filter, CheckCircle2, Bookmark, Table, Quote, Sparkles, ArrowUpDown } from "lucide-react";
import { api } from "@/lib/api";
import { useRouter } from "next/navigation";
import Modal from "@/components/Modal";

const DEFAULT_QUERY = "Climate-Smart Agriculture";

export default function DiscoverPage() {
  const router = useRouter();
  const [query, setQuery] = useState(DEFAULT_QUERY);
  const [submitted, setSubmitted] = useState(DEFAULT_QUERY);
  const [results, setResults] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [sortBy, setSortBy] = useState<"relevance" | "citations" | "newest">("relevance");
  const [selectedTopics, setSelectedTopics] = useState<string[]>([]);
  const [topics, setTopics] = useState<any[]>([]);
  const [concepts, setConcepts] = useState<string[]>([]);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  // Project Selection Modal
  const [projects, setProjects] = useState<any[]>([]);
  const [showProjectModal, setShowProjectModal] = useState<string | null>(null); // paper_id
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [isSavingProject, setIsSavingProject] = useState(false);

  useEffect(() => {
    api.topics().then(res => setTopics(res || [])).catch(console.error);
    api.getProjects().then(res => {
      setProjects(res || []);
      if (res && res.length > 0) setSelectedProjectId(res[0].id);
    }).catch(console.error);
  }, []);

  // Re-query whenever the submitted query, topic or sort changes — the server
  // sorts the whole result set (BM25 relevance, citations or recency), not
  // just the 20 rows on screen.
  const topicFilter = selectedTopics[0] || "";
  useEffect(() => {
    let alive = true;
    const q = submitted.trim();
    api.search({ q, topic: topicFilter, sort: q ? sortBy : (sortBy === "relevance" ? "citations" : sortBy), limit: 20 })
      .then(res => {
        if (!alive) return;
        setResults(res.results || []);
        setTotal(res.total || 0);
        setConcepts(q.split(/\s+/).filter(w => w.length > 3).slice(0, 4));
      })
      .catch(console.error)
      .finally(() => alive && setIsLoading(false));
    return () => { alive = false; };
  }, [submitted, topicFilter, sortBy]);

  const handleSearch = (searchQuery?: string) => {
    const q = searchQuery !== undefined ? searchQuery : query;
    if (q === submitted) return; // effect would not re-run; avoid a stuck spinner
    setIsLoading(true);
    setSubmitted(q);
  };

  const handleCite = (paper: any) => {
    // Only emit fields we actually have — never invent a year or journal.
    const authors = (paper.authors || "").split(/,\s*/).filter(Boolean).join(" and ");
    const fields = [
      `  title={${paper.title}}`,
      authors && `  author={${authors}}`,
      paper.journal && `  journal={${paper.journal}}`,
      paper.year && `  year={${paper.year}}`,
      paper.doi && `  doi={${String(paper.doi).replace(/^https?:\/\/doi\.org\//, "")}}`,
    ].filter(Boolean);
    const bib = `@article{${String(paper.id).replace(/[^a-z0-9]/gi, "")},\n${fields.join(",\n")}\n}`;
    navigator.clipboard?.writeText(bib).catch(() => {});
    setCopiedId(paper.id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleSaveToProject = async () => {
    if (!showProjectModal || !selectedProjectId) return;
    setIsSavingProject(true);
    try {
      await api.addPaperToProject(selectedProjectId, showProjectModal);
      setShowProjectModal(null);
      // Show success notification or similar here in a real app
    } catch (e) {
      console.error(e);
    } finally {
      setIsSavingProject(false);
    }
  };

  return (
    <div className="fade-in" style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
      <header style={{ background: "linear-gradient(135deg, rgba(16,185,129,0.08), rgba(5,150,105,0.02))", padding: "2rem", borderRadius: "var(--radius)", border: "1px solid rgba(16,185,129,0.2)" }}>
        <h1 style={{ fontSize: "2.4rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.4rem", display: "flex", alignItems: "center", gap: 14 }}>
          <Compass size={36} style={{ color: "var(--green-mid)" }} />
          Scholar Discovery Engine
        </h1>
        <p style={{ color: "var(--slate)", fontSize: "1.1rem", maxWidth: "800px", lineHeight: 1.5 }}>
          Search millions of agricultural and bioscience publications using natural language. Grounded in verified academic metadata.
        </p>

        {/* Universal Search Box */}
        <div style={{ display: "flex", gap: 12, marginTop: "1.5rem" }}>
          <div style={{ position: "relative", flex: 1 }}>
            <Search size={20} style={{ position: "absolute", left: 16, top: "50%", transform: "translateY(-50%)", color: "var(--slate)" }} />
            <input 
              type="text"
              placeholder="Ask a research question or search topics (e.g. Impact of drought on salinity levels in coastal Bangladesh)..."
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleSearch()}
              style={{
                width: "100%", padding: "1rem 1rem 1rem 3.2rem", borderRadius: "var(--radius)",
                border: "1px solid var(--glass-border)", background: "var(--surface)",
                color: "var(--ink)", fontSize: "1.05rem", outline: "none",
                boxShadow: "0 4px 12px rgba(0,0,0,0.03)"
              }}
            />
          </div>
          <button 
            className="btn btn-green" 
            onClick={() => handleSearch()}
            style={{ padding: "0 2rem", fontSize: "1rem", fontWeight: 700, display: "flex", alignItems: "center", gap: 8 }}
          >
            {isLoading ? <Sparkles className="animate-spin" size={20} /> : <Search size={20} />} Discover
          </button>
        </div>
      </header>

      {/* Main Grid */}
      <div className="responsive-split-grid-280">
        
        {/* Filters Panel */}
        <div className="glass" style={{ padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1.5rem", height: "fit-content" }}>
          <div>
            <h3 style={{ fontSize: "0.9rem", fontWeight: 800, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 12, display: "flex", alignItems: "center", gap: 6 }}>
              <Filter size={16} /> Domain Filters
            </h3>
            
            <div style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--ink)", marginBottom: 8 }}>Agricultural Topics</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 6, maxHeight: "250px", overflowY: "auto" }}>
              {topics.slice(0, 15).map(t => {
                const isSel = selectedTopics.includes(t.slug);
                return (
                  <div 
                    key={t.slug}
                    onClick={() => {
                      setIsLoading(true);
                      setSelectedTopics(isSel ? [] : [t.slug]);
                    }}
                    style={{
                      padding: "8px 12px", borderRadius: "var(--radius-sm)", cursor: "pointer",
                      fontSize: "0.85rem", background: isSel ? "var(--green-light)" : "var(--surface)",
                      color: isSel ? "var(--green-dark)" : "var(--ink)",
                      border: "1px solid " + (isSel ? "var(--green-mid)" : "var(--glass-border)"),
                      fontWeight: isSel ? 700 : 400
                    }}
                  >
                    {t.name}
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Search Results */}
        <div style={{ display: "flex", flexDirection: "column", gap: "1.2rem", flex: 1 }}>
          
          {/* Header Controls */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "1rem 1.5rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
            <div style={{ fontSize: "0.95rem", color: "var(--slate)", fontWeight: 600 }}>
              Found <strong style={{ color: "var(--ink)" }}>{total}</strong> relevant studies
            </div>

            {/* Inferred Concepts */}
            {concepts.length > 0 && (
              <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                <span style={{ fontSize: "0.75rem", color: "var(--slate)", fontWeight: 700, textTransform: "uppercase" }}>Detected Concepts:</span>
                {concepts.map(c => (
                  <span key={c} style={{ padding: "2px 8px", background: "var(--green-light)", color: "var(--green-dark)", borderRadius: 99, fontSize: "0.75rem", fontWeight: 600 }}>
                    {c}
                  </span>
                ))}
              </div>
            )}

            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <ArrowUpDown size={14} style={{ color: "var(--slate)" }} />
              <select 
                value={sortBy} 
                onChange={e => {
                  setIsLoading(true);
                  setSortBy(e.target.value as "relevance" | "citations" | "newest");
                }}
                style={{ padding: "6px 12px", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", background: "var(--surface)", color: "var(--ink)", fontSize: "0.85rem", fontWeight: 600 }}
              >
                <option value="relevance">Sort by Relevance</option>
                <option value="citations">Sort by Citations</option>
                <option value="newest">Sort by Newest</option>
              </select>
            </div>
          </div>

          {/* Results List */}
          {isLoading ? (
            <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
              {[1, 2, 3].map(i => (
                <div key={i} className="glass fade-in" style={{ padding: "1.5rem", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)", display: "flex", flexDirection: "column", gap: 16 }}>
                   <div style={{ width: "60%", height: "24px", background: "var(--slate-light)", borderRadius: 4, opacity: 0.6 }} className="animate-pulse" />
                   <div style={{ display: "flex", gap: 12 }}>
                     <div style={{ width: "20%", height: "14px", background: "var(--slate-light)", borderRadius: 4, opacity: 0.6 }} className="animate-pulse" />
                     <div style={{ width: "30%", height: "14px", background: "var(--slate-light)", borderRadius: 4, opacity: 0.6 }} className="animate-pulse" />
                   </div>
                   <div style={{ width: "100%", height: "16px", background: "var(--slate-light)", borderRadius: 4, opacity: 0.6, marginTop: 8 }} className="animate-pulse" />
                   <div style={{ width: "90%", height: "16px", background: "var(--slate-light)", borderRadius: 4, opacity: 0.6 }} className="animate-pulse" />
                   <div style={{ width: "70%", height: "16px", background: "var(--slate-light)", borderRadius: 4, opacity: 0.6 }} className="animate-pulse" />
                </div>
              ))}
            </div>
          ) : (
            results.map((paper) => (
            <motion.div 
              key={paper.id} 
              className="glass" 
              style={{ padding: "1.5rem", display: "flex", flexDirection: "column", gap: "0.8rem", transition: "transform 0.2s" }}
              whileHover={{ y: -2 }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16 }}>
                <h3 style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--ink)", lineHeight: 1.4 }}>
                  <a href={`/papers?id=${encodeURIComponent(paper.id)}`} style={{ color: "inherit", textDecoration: "none" }} className="hover-link">
                    {paper.title}
                  </a>
                </h3>
                {paper.open_access_status && (
                  <span style={{ padding: "2px 8px", background: "rgba(16,185,129,0.1)", color: "var(--green-dark)", borderRadius: 4, fontSize: "0.75rem", fontWeight: 700, flexShrink: 0, border: "1px solid rgba(16,185,129,0.2)" }}>
                    Open Access
                  </span>
                )}
              </div>

              <div style={{ fontSize: "0.85rem", color: "var(--slate)", display: "flex", gap: 12, flexWrap: "wrap", fontWeight: 600 }}>
                <span>{paper.authors || "Unknown Authors"}</span>
                <span>&bull;</span>
                <span>{paper.journal || "Agricultural Research Journal"} ({paper.year})</span>
                <span>&bull;</span>
                <span style={{ color: "var(--green-dark)" }}>{paper.citations || 0} Citations</span>
              </div>

              <p style={{ fontSize: "0.95rem", color: "var(--slate-dark)", lineHeight: 1.6, display: "-webkit-box", WebkitLineClamp: 3, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
                {paper.summary || "No abstract summary available for this publication."}
              </p>

              <div style={{ display: "flex", gap: 10, marginTop: "0.5rem", paddingTop: "0.8rem", borderTop: "1px solid var(--glass-border)" }}>
                <button 
                  onClick={() => router.push(`/matrix`)}
                  className="btn btn-ghost" 
                  style={{ fontSize: "0.8rem", padding: "6px 12px", display: "flex", alignItems: "center", gap: 6 }}
                >
                  <Table size={14} /> Add to Matrix
                </button>

                <button 
                  onClick={() => setShowProjectModal(paper.id)}
                  className="btn btn-ghost" 
                  style={{ fontSize: "0.8rem", padding: "6px 12px", display: "flex", alignItems: "center", gap: 6 }}
                >
                  <Bookmark size={14} /> Save to Project
                </button>

                <button 
                  onClick={() => handleCite(paper)}
                  className="btn btn-ghost" 
                  style={{ fontSize: "0.8rem", padding: "6px 12px", display: "flex", alignItems: "center", gap: 6 }}
                >
                  {copiedId === paper.id ? <CheckCircle2 size={14} style={{ color: "var(--green-mid)" }} /> : <Quote size={14} />}
                  {copiedId === paper.id ? "BibTeX Copied" : "Cite"}
                </button>
              </div>
            </motion.div>
          )))}
          
          {(!isLoading && results.length > 0) && (
            <div style={{ textAlign: "center", padding: "2rem", color: "var(--slate)", fontSize: "0.9rem", fontWeight: 600 }}>
              End of results
            </div>
          )}

          {results.length === 0 && !isLoading && (
            <motion.div 
              initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }}
              style={{ textAlign: "center", padding: "5rem 2rem", color: "var(--slate)", background: "var(--glass-bg)", borderRadius: "var(--radius)", border: "1px dashed var(--glass-border)", display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}
            >
              <div style={{ background: "var(--surface)", padding: "20px", borderRadius: "50%", boxShadow: "0 10px 30px rgba(0,0,0,0.05)" }}>
                <Compass size={48} style={{ color: "var(--slate)", opacity: 0.6 }} />
              </div>
              <h3 style={{ fontSize: "1.4rem", fontWeight: 800, color: "var(--ink)", marginTop: 8 }}>No studies found</h3>
              <p style={{ maxWidth: 400, margin: "0 auto", lineHeight: 1.6 }}>Try adjusting your keywords, expanding your domain filters, or using broader scientific concepts.</p>
              
              <button className="btn btn-ghost" onClick={() => {setQuery(""); setSelectedTopics([]); handleSearch("");}} style={{ marginTop: 12, padding: "8px 20px" }}>
                Clear all filters
              </button>
            </motion.div>
          )}
        </div>

      </div>

      {/* Save to Project Modal */}
      <Modal
        isOpen={!!showProjectModal}
        onClose={() => setShowProjectModal(null)}
        title="Save to Project"
        subtitle="Choose a research project to store this publication."
        maxWidth="450px"
        footer={
          <>
            <button className="btn btn-ghost" onClick={() => setShowProjectModal(null)}>Cancel</button>
            <button className="btn btn-green" onClick={handleSaveToProject} disabled={isSavingProject || !selectedProjectId}>
              {isSavingProject ? "Saving..." : "Save Paper"}
            </button>
          </>
        }
      >
        <div>
          <label style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)" }}>Select Project</label>
          <select 
            value={selectedProjectId} 
            onChange={e => setSelectedProjectId(e.target.value)}
            style={{ width: "100%", padding: "0.75rem", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", marginTop: 6, outline: "none", background: "var(--surface)" }}
          >
            {projects.map(p => (
              <option key={p.id} value={p.id}>{p.title}</option>
            ))}
          </select>
        </div>
      </Modal>

    </div>
  );
}
