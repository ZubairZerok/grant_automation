"use client";
import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Library, Search, Play, CheckCircle2, AlertCircle, Loader2, Copy, FileText, ChevronRight, XCircle, Settings2, Download, Mail, Printer } from "lucide-react";
import { api } from "@/lib/api";
import ReactMarkdown from "react-markdown";

export default function LitReviewPage() {
  const [query, setQuery] = useState("");
  const [topics, setTopics] = useState<any[]>([]);
  const [selectedTopics, setSelectedTopics] = useState<string[]>([]);
  const [yearFrom, setYearFrom] = useState<number>(1990);
  const [yearTo, setYearTo] = useState<number>(new Date().getFullYear() + 1);
  const [limit, setLimit] = useState<number>(10);
  
  const [isSynthesizing, setIsSynthesizing] = useState(false);
  const [resultMarkdown, setResultMarkdown] = useState("");
  const [sources, setSources] = useState<any[]>([]);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);
  
  const abortControllerRef = useRef<AbortController | null>(null);
  
  const [topicSearch, setTopicSearch] = useState("");
  const [isTopicDropdownOpen, setIsTopicDropdownOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);
  
  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsTopicDropdownOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  // Fetch topics
  useEffect(() => {
    api.topics().then(res => setTopics(res || [])).catch(console.error);
    
    // Cleanup abort controller on unmount
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
    };
  }, []);

  const handleToggleTopic = (slug: string) => {
    setSelectedTopics(prev => 
      prev.includes(slug) ? prev.filter(t => t !== slug) : [...prev, slug]
    );
  };

  const handleSynthesize = async () => {
    if (!query.trim()) {
      setError("Please enter a research query.");
      return;
    }
    if (yearFrom > yearTo) {
      setError("From Year cannot be greater than To Year.");
      return;
    }
    
    setError("");
    setIsSynthesizing(true);
    setResultMarkdown("");
    setSources([]);
    
    // Cancel any ongoing request
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    abortControllerRef.current = new AbortController();

    let chunkBuffer = "";
    let flushInterval: any = null;

    const startFlusher = () => {
      flushInterval = setInterval(() => {
        if (chunkBuffer) {
          const toAdd = chunkBuffer;
          chunkBuffer = "";
          setResultMarkdown(prev => prev + toAdd);
        }
      }, 100);
    };

    startFlusher();

    try {
      await api.generateLitReviewStream(
        { query, topics: selectedTopics, year_from: yearFrom, year_to: yearTo, limit },
        abortControllerRef.current.signal,
        (fetchedSources) => setSources(fetchedSources),
        (chunk) => {
          chunkBuffer += chunk;
        },
        (errMsg) => setError(errMsg)
      );
    } catch (err: any) {
      if (err.name === 'AbortError') {
        console.log("Synthesis aborted.");
      } else {
        setError(err.message || "An error occurred during synthesis.");
      }
    } finally {
      if (flushInterval) clearInterval(flushInterval);
      if (chunkBuffer) {
        setResultMarkdown(prev => prev + chunkBuffer);
        chunkBuffer = "";
      }
      setIsSynthesizing(false);
      abortControllerRef.current = null;
    }
  };
  
  const handleCancel = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      setIsSynthesizing(false);
      abortControllerRef.current = null;
      setError("Synthesis cancelled by user.");
    }
  };

  const handleCopy = () => {
    let textToCopy = resultMarkdown;
    if (sources.length > 0) {
      textToCopy += "\n\n### References\n" + sources.map((s, i) => `[${i + 1}] ${s.title} (${s.year}). ${s.summary}`).join("\n");
    }
    navigator.clipboard.writeText(textToCopy);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadDocx = () => {
    const header = "<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word' xmlns='http://www.w3.org/TR/REC-html40'><head><meta charset='utf-8'><title>Literature Review</title><style>body { font-family: Arial, sans-serif; line-height: 1.6; } h1, h2, h3 { color: #0F172A; } p { color: #334155; }</style></head><body>";
    const footer = "</body></html>";
    let bodyHTML = document.querySelector('.markdown-content')?.innerHTML;
    if (!bodyHTML) {
      bodyHTML = resultMarkdown
        .replace(/^### (.*$)/gim, '<h3>$1</h3>')
        .replace(/^## (.*$)/gim, '<h2>$1</h2>')
        .replace(/^# (.*$)/gim, '<h1>$1</h1>')
        .replace(/\n\n/g, '</p><p>')
        .replace(/\n/g, '<br />');
      bodyHTML = `<p>${bodyHTML}</p>`;
    }
    const source = header + bodyHTML + footer;
    const url = 'data:application/vnd.ms-word;charset=utf-8,' + encodeURIComponent(source);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'Literature_Review.doc';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  const handleDownloadPdf = () => {
    window.print(); // simple fallback to browser's PDF engine
  };

  const handleEmail = () => {
    const subject = encodeURIComponent("Literature Review: " + query);
    const body = encodeURIComponent(resultMarkdown + "\n\nSources:\n" + sources.map((s, i) => `[${i+1}] ${s.title} (${s.year})`).join("\n"));
    window.location.href = `mailto:?subject=${subject}&body=${body}`;
  };

  const filteredTopics = topics.filter(t => t.name.toLowerCase().includes(topicSearch.toLowerCase()));

  return (
    <motion.div 
      className="fade-in" 
      initial={{ opacity: 0, y: -10 }} 
      animate={{ opacity: 1, y: 0 }} 
      transition={{ duration: 0.3 }}
      style={{ display: "flex", flexDirection: "column", height: "calc(100vh - 60px)", gap: "1.5rem" }}
    >
      <header>
        <h1 style={{ fontSize: "2.2rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.2rem", display: "flex", alignItems: "center", gap: 12 }}>
          <Library size={32} style={{ color: "var(--green-mid)" }} />
          Literature Review Synthesizer
        </h1>
        <p style={{ color: "var(--slate)", fontSize: "1.1rem" }}>
          Instant, AI-generated academic literature reviews with verifiable citations.
        </p>
      </header>

      <div className="lit-review-grid">
        
        {/* LEFT PANE: Configuration */}
        <div className="glass" style={{ display: "flex", flexDirection: "column", padding: "1.5rem", overflowY: "auto", gap: "1.5rem" }}>
          <div>
            <label style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 8 }}>
              <Search size={14} /> Research Query
            </label>
            <textarea 
              placeholder="E.g., What are the impacts of energy poverty on rural women?"
              value={query}
              onChange={e => setQuery(e.target.value)}
              style={{
                width: "100%", height: "120px", resize: "none", padding: "1rem", 
                borderRadius: "var(--radius)", border: "1px solid var(--glass-border)", 
                background: "var(--surface)", color: "var(--ink)", fontSize: "0.95rem", outline: "none",
                fontFamily: "inherit", boxShadow: "inset 0 2px 4px rgba(0,0,0,0.02)"
              }}
            />
          </div>

          <div ref={dropdownRef}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
              <label style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                Filter by Topic (Optional)
              </label>
              {selectedTopics.length > 0 && (
                <button 
                  onClick={() => setSelectedTopics([])} 
                  className="btn-ghost" 
                  style={{ fontSize: "0.75rem", padding: "2px 6px", color: "var(--gray)", border: "none", background: "none", cursor: "pointer" }}
                >
                  Clear
                </button>
              )}
            </div>
            
            <div style={{ position: "relative" }}>
              <div style={{ position: "relative" }}>
                <Search size={16} style={{ position: "absolute", left: 10, top: "50%", transform: "translateY(-50%)", color: "var(--slate)" }} />
                <input 
                  type="text" 
                  placeholder="Search topics..." 
                  value={topicSearch}
                  onChange={e => setTopicSearch(e.target.value)}
                  onFocus={() => setIsTopicDropdownOpen(true)}
                  style={{
                    width: "100%", padding: "0.75rem 1rem 0.75rem 2rem", borderRadius: "var(--radius)", 
                    border: "1px solid var(--glass-border)", background: "var(--surface)", 
                    color: "var(--ink)", outline: "none", fontSize: "0.95rem"
                  }}
                />
              </div>
              
              <AnimatePresence>
                {isTopicDropdownOpen && (
                  <motion.div 
                    initial={{ opacity: 0, y: -5 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -5 }}
                    style={{ 
                      position: "absolute", top: "100%", left: 0, right: 0, zIndex: 50, 
                      background: "var(--surface)", border: "1px solid var(--glass-border)", 
                      borderRadius: "var(--radius)", maxHeight: "200px", overflowY: "auto", 
                      boxShadow: "0 10px 15px -3px rgba(0,0,0,0.1), 0 4px 6px -2px rgba(0,0,0,0.05)", marginTop: "4px"
                    }}
                  >
                    {filteredTopics.map(t => {
                      const isActive = selectedTopics.includes(t.slug);
                      return (
                        <div
                          key={t.slug}
                          onClick={() => handleToggleTopic(t.slug)}
                          style={{
                            padding: "10px 12px", cursor: "pointer", display: "flex", alignItems: "center", justifyContent: "space-between",
                            background: isActive ? "var(--green-light)" : "transparent",
                            color: isActive ? "var(--green-dark)" : "var(--ink)",
                            fontWeight: isActive ? 600 : 400,
                            borderBottom: "1px solid var(--glass-border)",
                            transition: "background 0.2s"
                          }}
                        >
                          {t.name}
                          {isActive && <CheckCircle2 size={16} />}
                        </div>
                      );
                    })}
                    {filteredTopics.length === 0 && <div style={{ padding: "10px 12px", color: "var(--slate)", fontSize: "0.9rem" }}>No topics found.</div>}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
            
            {/* Show selected chips below */}
            {selectedTopics.length > 0 && (
              <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", marginTop: "12px" }}>
                {selectedTopics.map(slug => {
                  const t = topics.find(x => x.slug === slug);
                  return (
                    <span key={slug} style={{
                      padding: "4px 10px", borderRadius: "99px", fontSize: "0.8rem", fontWeight: 600,
                      background: "var(--green-light)", color: "var(--green-dark)", display: "flex", alignItems: "center", gap: "6px",
                      border: "1px solid var(--green-mid)"
                    }}>
                      {t?.name || slug}
                      <XCircle size={14} style={{ cursor: "pointer", opacity: 0.7 }} onClick={() => handleToggleTopic(slug)} />
                    </span>
                  );
                })}
              </div>
            )}
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
            <div>
              <label style={{ display: "block", fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 8 }}>
                From Year
              </label>
              <input 
                type="number" value={yearFrom} onChange={e => setYearFrom(parseInt(e.target.value) || 1990)}
                style={{
                  width: "100%", padding: "0.75rem", borderRadius: "var(--radius-sm)", 
                  border: "1px solid var(--glass-border)", background: "var(--surface)", 
                  color: "var(--ink)", outline: "none", fontWeight: 600
                }}
              />
            </div>
            <div>
              <label style={{ display: "block", fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 8 }}>
                To Year
              </label>
              <input 
                type="number" value={yearTo} onChange={e => setYearTo(parseInt(e.target.value) || new Date().getFullYear())}
                style={{
                  width: "100%", padding: "0.75rem", borderRadius: "var(--radius-sm)", 
                  border: "1px solid var(--glass-border)", background: "var(--surface)", 
                  color: "var(--ink)", outline: "none", fontWeight: 600
                }}
              />
            </div>
          </div>
          
          <div>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
              <label style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                <Settings2 size={14} /> Paper Limit
              </label>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <input 
                  type="number" 
                  min="1" 
                  max="50000" 
                  value={limit} 
                  onChange={e => setLimit(parseInt(e.target.value) || 10)}
                  style={{
                    width: "80px", padding: "4px 8px", borderRadius: "var(--radius-sm)", 
                    border: "1px solid var(--glass-border)", background: "var(--surface)", 
                    color: "var(--ink)", outline: "none", fontWeight: 600, fontSize: "0.9rem"
                  }}
                />
                <button onClick={() => setLimit(50000)} className="btn-ghost" style={{ fontSize: "0.75rem", padding: "2px 6px", border: "1px solid var(--glass-border)", borderRadius: "4px", background: "var(--surface)", cursor: "pointer" }}>Max All</button>
              </div>
            </div>
            <input 
              type="range" min="1" max="50000" value={limit} onChange={e => setLimit(parseInt(e.target.value) || 10)}
              style={{ width: "100%", cursor: "pointer", accentColor: "var(--green-mid)" }}
            />
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: "0.75rem", color: "var(--gray)", marginTop: 8, fontWeight: 600 }}>
              <span>1</span>
              <span style={{ 
                fontSize: "1rem", 
                color: "var(--green-dark)", 
                background: "var(--green-light)",
                padding: "2px 10px",
                borderRadius: "12px",
                boxShadow: "0 0 10px rgba(16, 185, 129, 0.2)",
                fontWeight: 800,
                border: "1px solid var(--green-mid)"
              }}>{limit.toLocaleString()} Papers</span>
              <span>50k+</span>
            </div>
          </div>

          <div style={{ marginTop: "auto" }}>
            <AnimatePresence>
              {error && (
                <motion.div 
                  initial={{ opacity: 0, y: 5 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
                  style={{ display: "flex", gap: 8, alignItems: "center", color: "var(--danger)", fontSize: "0.85rem", marginBottom: 12, padding: "10px", background: "rgba(239, 68, 68, 0.1)", borderRadius: 8, border: "1px solid rgba(239,68,68,0.2)" }}
                >
                  <AlertCircle size={16} /> {error}
                </motion.div>
              )}
            </AnimatePresence>
            
            {isSynthesizing ? (
              <button
                onClick={handleCancel}
                className="btn"
                style={{ width: "100%", padding: "1rem", fontSize: "1.05rem", fontWeight: 700, display: "flex", justifyContent: "center", gap: 10, background: "var(--danger)", color: "white", border: "none" }}
              >
                <XCircle size={20} /> Cancel Synthesis
              </button>
            ) : (
              <button
                onClick={handleSynthesize}
                disabled={!query.trim()}
                className="btn btn-green"
                style={{ width: "100%", padding: "1rem", fontSize: "1.05rem", fontWeight: 700, display: "flex", justifyContent: "center", gap: 10, opacity: !query.trim() ? 0.5 : 1 }}
              >
                <Play size={20} /> Generate Review
              </button>
            )}
          </div>
        </div>

        {/* RIGHT PANE: Output */}
        <div className="glass" style={{ display: "flex", flexDirection: "column", overflow: "hidden", position: "relative" }}>
          
          <div style={{ padding: "1.5rem", borderBottom: "1px solid var(--glass-border)", display: "flex", justifyContent: "space-between", alignItems: "center", background: "var(--glass-bg)", zIndex: 10 }}>
            <h2 style={{ fontSize: "1.2rem", fontWeight: 700, display: "flex", alignItems: "center", gap: 8, color: "var(--ink)" }}>
              <FileText size={20} style={{ color: "var(--slate)" }} /> Output Document
            </h2>
            
            {(resultMarkdown || sources.length > 0) && (
              <div style={{ display: "flex", gap: "8px" }}>
                <button onClick={handleDownloadPdf} disabled={isSynthesizing} className="btn btn-ghost" style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.85rem", padding: "6px 12px", opacity: isSynthesizing ? 0.5 : 1 }} title="Print / Save as PDF">
                  <Printer size={16} /> PDF
                </button>
                <button onClick={handleDownloadDocx} disabled={isSynthesizing} className="btn btn-ghost" style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.85rem", padding: "6px 12px", opacity: isSynthesizing ? 0.5 : 1 }} title="Download as .doc">
                  <Download size={16} /> DOCX
                </button>
                <button onClick={handleEmail} disabled={isSynthesizing} className="btn btn-ghost" style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.85rem", padding: "6px 12px", opacity: isSynthesizing ? 0.5 : 1 }} title="Send via Email">
                  <Mail size={16} /> Email
                </button>
                <button onClick={handleCopy} disabled={isSynthesizing} className="btn btn-ghost" style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.85rem", padding: "6px 12px", opacity: isSynthesizing ? 0.5 : 1 }}>
                  {copied ? <CheckCircle2 size={16} style={{ color: "var(--green-mid)" }} /> : <Copy size={16} />}
                  {copied ? "Copied" : "Copy"}
                </button>
              </div>
            )}
          </div>

          <div style={{ flex: 1, overflowY: "auto", padding: "2rem", backgroundColor: "var(--surface)", position: "relative" }}>
            
            {/* Overlay Loading State (Only when absolutely no content yet) */}
            <AnimatePresence>
              {isSynthesizing && !resultMarkdown && sources.length === 0 && (
                <motion.div 
                  initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                  style={{ 
                    position: "absolute", inset: 0, background: "var(--surface)", 
                    display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", 
                    zIndex: 20, color: "var(--ink)"
                  }}
                >
                  <div style={{ 
                    width: 72, height: 72, borderRadius: "50%", 
                    background: "linear-gradient(135deg, rgba(16,185,129,0.15), rgba(16,185,129,0.02))",
                    display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 20,
                    border: "1px solid rgba(16,185,129,0.3)"
                  }}>
                    <Loader2 size={36} className="animate-spin" style={{ color: "var(--green-mid)" }} />
                  </div>
                  <h3 style={{ fontSize: "1.25rem", fontWeight: 700, marginBottom: 8, background: "linear-gradient(to right, var(--green-dark), var(--green-mid))", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>AI is analyzing literature...</h3>
                  <p style={{ maxWidth: 400, textAlign: "center", lineHeight: 1.5, color: "var(--slate)" }}>
                    Reading up to {limit} papers, synthesizing themes, identifying gaps, and formatting citations.
                  </p>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Content Area */}
            {resultMarkdown || sources.length > 0 ? (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="markdown-content" style={{ maxWidth: "800px", margin: "0 auto", color: "var(--ink)", lineHeight: 1.7, fontSize: "1.05rem" }}>
                <style>{`
                  .markdown-content h1, .markdown-content h2, .markdown-content h3 { color: var(--ink); margin-top: 1.5em; margin-bottom: 0.5em; font-weight: 800; }
                  .markdown-content h1 { font-size: 1.8rem; border-bottom: 1px solid var(--glass-border); padding-bottom: 0.3em; background: linear-gradient(to right, var(--ink), var(--slate)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
                  .markdown-content h2 { font-size: 1.5rem; color: var(--slate-dark); }
                  .markdown-content h3 { font-size: 1.25rem; }
                  .markdown-content p { margin-bottom: 1em; color: var(--slate-dark, var(--ink)); }
                  .markdown-content ul, .markdown-content ol { margin-bottom: 1em; padding-left: 1.5em; }
                  .markdown-content li { margin-bottom: 0.5em; }
                  .markdown-content strong { color: var(--ink); font-weight: 700; }
                  .markdown-content blockquote { border-left: 4px solid var(--green-mid); padding-left: 1em; color: var(--slate); font-style: italic; background: var(--glass-bg); padding: 1em; border-radius: 0 8px 8px 0; }
                `}</style>
                <ReactMarkdown>{resultMarkdown}</ReactMarkdown>
                
                {isSynthesizing && (
                  <motion.span
                    animate={{ opacity: [1, 0, 1] }}
                    transition={{ repeat: Infinity, duration: 0.8 }}
                    style={{
                      display: "inline-block", width: "10px", height: "20px", background: "var(--green-mid)",
                      marginLeft: "4px", verticalAlign: "middle", borderRadius: "2px", boxShadow: "0 0 10px var(--green-light)"
                    }}
                  />
                )}
                
                {sources.length > 0 && (
                  <div style={{ marginTop: "4rem", paddingTop: "2rem", borderTop: "2px solid var(--glass-border)" }}>
                    <h3 style={{ fontSize: "1.4rem", fontWeight: 800, marginBottom: "1.5rem", color: "var(--ink)" }}>Bibliography / Sources</h3>
                    <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
                      {sources.map((src, idx) => (
                        <div key={src.id} style={{ display: "flex", gap: "1rem", alignItems: "flex-start" }}>
                          <span style={{ 
                            background: "var(--slate-light)", color: "var(--slate)", 
                            fontWeight: 700, padding: "4px 8px", borderRadius: 6, fontSize: "0.85rem",
                            flexShrink: 0, marginTop: 4, border: "1px solid var(--glass-border)"
                          }}>
                            [{idx + 1}]
                          </span>
                          <div>
                            <h4 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--ink)", marginBottom: 4 }}>{src.title}</h4>
                            <p style={{ fontSize: "0.85rem", color: "var(--gray)", marginBottom: 6 }}>
                              Published: {src.year} &middot; Citations: {src.citations}
                            </p>
                            <p style={{ fontSize: "0.9rem", color: "var(--slate)", display: "-webkit-box", WebkitLineClamp: 3, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
                              {src.summary || "No summary available."}
                            </p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </motion.div>
            ) : !isSynthesizing ? (
              <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", height: "100%", color: "var(--slate)", opacity: 0.6 }}>
                <Library size={64} style={{ marginBottom: 24, opacity: 0.5 }} />
                <h3 style={{ fontSize: "1.25rem", color: "var(--slate)", fontWeight: 600 }}>Ready to Synthesize</h3>
                <p style={{ maxWidth: 400, textAlign: "center", lineHeight: 1.5, marginTop: 8 }}>
                  Configure your parameters on the left pane and hit Generate Review.
                </p>
              </div>
            ) : null}
          </div>
        </div>

      </div>
    </motion.div>
  );
}
