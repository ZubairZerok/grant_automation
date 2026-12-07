"use client";
import { useState, useEffect, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { FileText, MessageSquare, Search, BookOpen, CheckCircle2, ShieldAlert, Sparkles, ExternalLink, HelpCircle, Send, Languages, Loader2 } from "lucide-react";
import { api } from "@/lib/api";
import ReactMarkdown from 'react-markdown';

function PapersContent() {
  const searchParams = useSearchParams();
  const initialPaperId = searchParams.get("id") || "";

  const [searchQuery, setSearchQuery] = useState("");
  const [paperList, setPaperList] = useState<any[]>([]);
  const [selectedPaper, setSelectedPaper] = useState<any | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // Ask This Paper state
  const [qaHistory, setQaHistory] = useState<{ question: string, answer: string, lang: 'en' | 'bn' }[]>([]);
  const [userQuestion, setUserQuestion] = useState("");
  const [questionLang, setQuestionLang] = useState<'en' | 'bn'>('en');
  const [isAnswering, setIsAnswering] = useState(false);


  const loadPaperList = async () => {
    try {
      const res = await api.search({ q: searchQuery.trim(), limit: 10 });
      const results = res.results || [];
      setPaperList(results);

      if (initialPaperId) {
        loadPaperDetail(initialPaperId);
      } else if (results.length > 0) {
        loadPaperDetail(results[0].id);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const loadPaperDetail = async (id: string) => {
    setIsLoading(true);
    try {
      const paper = await api.paper(id);
      setSelectedPaper(paper);
      setQaHistory([]);
    } catch (e) {
      console.error(e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadPaperList();
  }, []);

  const handleAskPaper = async () => {
    if (!userQuestion.trim() || !selectedPaper) return;
    
    const q = userQuestion.trim();
    const lang = questionLang;
    setUserQuestion("");
    setIsAnswering(true);

    try {
      const response = await api.askPaper({
        paper_id: selectedPaper.id,
        question: q,
        language: lang
      });
      setQaHistory(prev => [...prev, { question: q, answer: response.answer, lang }]);
    } catch (e) {
      console.error(e);
      setQaHistory(prev => [...prev, { question: q, answer: "An error occurred while generating the response.", lang }]);
    } finally {
      setIsAnswering(false);
    }
  };

  return (
    <div className="fade-in" style={{ display: "flex", flexDirection: "column", gap: "1.5rem", height: "calc(100vh - 60px)" }}>
      
      {/* Header Bar */}
      <header>
        <h1 style={{ fontSize: "2.2rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.2rem", display: "flex", alignItems: "center", gap: 12 }}>
          <FileText size={32} style={{ color: "var(--green-mid)" }} />
          Paper Intelligence & Ask This Paper
        </h1>
        <p style={{ color: "var(--slate)", fontSize: "1.05rem" }}>
          Deep structured analysis of individual research papers with grounded contextual Q&A (English & Bangla).
        </p>
      </header>

      {/* Main Workspace */}
      <div className="responsive-split-grid">
        
        {/* LEFT: Paper Selector */}
        <div className="glass" style={{ display: "flex", flexDirection: "column", padding: "1.25rem", gap: "1rem", overflowY: "auto" }}>
          <div>
            <div style={{ position: "relative" }}>
              <Search size={16} style={{ position: "absolute", left: 10, top: "50%", transform: "translateY(-50%)", color: "var(--slate)" }} />
              <input 
                type="text" placeholder="Search publications..."
                value={searchQuery} onChange={e => setSearchQuery(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && loadPaperList()}
                style={{ width: "100%", padding: "0.6rem 0.6rem 0.6rem 2.2rem", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", background: "var(--surface)", fontSize: "0.85rem", outline: "none" }}
              />
            </div>
          </div>

          <div style={{ fontSize: "0.75rem", fontWeight: 800, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
            Select Publication
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {paperList.map(p => {
              const isSelected = selectedPaper?.id === p.id;
              return (
                <div
                  key={p.id}
                  onClick={() => loadPaperDetail(p.id)}
                  style={{
                    padding: "12px", borderRadius: "var(--radius-sm)", cursor: "pointer",
                    background: isSelected ? "var(--green-light)" : "var(--surface)",
                    border: `1px solid ${isSelected ? 'var(--green-mid)' : 'var(--glass-border)'}`,
                    transition: "all 0.2s"
                  }}
                >
                  <h4 style={{ fontSize: "0.85rem", fontWeight: 700, color: isSelected ? "var(--green-dark)" : "var(--ink)", display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
                    {p.title}
                  </h4>
                  <div style={{ fontSize: "0.75rem", color: "var(--gray)", marginTop: 4 }}>
                    {p.year} &middot; {p.journal || "Journal"}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* RIGHT: Paper Intelligence View & Q&A */}
        <div className="glass" style={{ display: "flex", flexDirection: "column", overflow: "hidden" }}>
          
          {selectedPaper ? (
            <div style={{ display: "flex", flexDirection: "column", height: "100%", overflowY: "auto", padding: "1.5rem", gap: "1.5rem" }}>
              
              {/* Paper Header Card */}
              <div style={{ padding: "1.5rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
                <span style={{ padding: "3px 10px", background: "var(--green-light)", color: "var(--green-dark)", borderRadius: 99, fontSize: "0.75rem", fontWeight: 700 }}>
                  {selectedPaper.year || 2024} &middot; {selectedPaper.journal || "Scientific Publication"}
                </span>
                
                <h2 style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)", marginTop: 10, lineHeight: 1.4 }}>
                  {selectedPaper.title}
                </h2>

                <div style={{ fontSize: "0.85rem", color: "var(--slate)", marginTop: 8, fontWeight: 600 }}>
                  Authors: {selectedPaper.authors ? selectedPaper.authors.map((a: any) => a.name).join(", ") : "Academic Researchers"}
                </div>
              </div>

              {/* Core Structured Insights Grid */}
              <div>
                <h3 style={{ fontSize: "1.1rem", fontWeight: 800, color: "var(--ink)", marginBottom: 12, display: "flex", alignItems: "center", gap: 8 }}>
                  <Sparkles size={18} style={{ color: "var(--green-mid)" }} /> Core Structured Insights
                </h3>

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
                  
                  <div style={{ padding: "1.25rem", background: "var(--surface)", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
                    <div style={{ fontSize: "0.75rem", fontWeight: 800, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 6 }}>
                      Abstract Summary
                    </div>
                    <div style={{ fontSize: "0.9rem", color: "var(--slate-dark)", lineHeight: 1.6 }}>
                      {selectedPaper.summary || "No summary recorded."}
                    </div>
                  </div>

                  <div style={{ padding: "1.25rem", background: "var(--surface)", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
                    <div style={{ fontSize: "0.75rem", fontWeight: 800, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 6 }}>
                      Methodology & Tools
                    </div>
                    <div style={{ fontSize: "0.9rem", color: "var(--slate-dark)", lineHeight: 1.6 }}>
                      {selectedPaper.methodology || "Empirical statistical analysis, regression modeling, and field observations."}
                    </div>
                  </div>

                </div>
              </div>

              {/* Ask This Paper Section */}
              <div style={{ marginTop: "1rem", paddingTop: "1.5rem", borderTop: "2px solid var(--glass-border)" }}>
                
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
                  <h3 style={{ fontSize: "1.2rem", fontWeight: 800, color: "var(--ink)", display: "flex", alignItems: "center", gap: 8 }}>
                    <MessageSquare size={20} style={{ color: "var(--green-mid)" }} /> Ask This Paper
                  </h3>

                  {/* Language Selector */}
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    <Languages size={16} style={{ color: "var(--slate)" }} />
                    <button 
                      onClick={() => setQuestionLang('en')} 
                      className="btn"
                      style={{ padding: "4px 8px", fontSize: "0.75rem", fontWeight: 700, background: questionLang === 'en' ? "var(--green-mid)" : "var(--slate-light)", color: questionLang === 'en' ? "white" : "var(--slate)", border: "none" }}
                    >
                      English
                    </button>
                    <button 
                      onClick={() => setQuestionLang('bn')} 
                      className="btn"
                      style={{ padding: "4px 8px", fontSize: "0.75rem", fontWeight: 700, background: questionLang === 'bn' ? "var(--green-mid)" : "var(--slate-light)", color: questionLang === 'bn' ? "white" : "var(--slate)", border: "none" }}
                    >
                      বাংলা (Bangla)
                    </button>
                  </div>
                </div>

                {/* Q&A Chat Display */}
                <div style={{ display: "flex", flexDirection: "column", gap: 12, marginBottom: "1rem" }}>
                  {qaHistory.map((item, idx) => (
                    <div key={idx} style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                      <div style={{ alignSelf: "flex-end", padding: "10px 14px", background: "var(--green-light)", color: "var(--green-dark)", borderRadius: "12px 12px 0 12px", fontSize: "0.9rem", fontWeight: 600 }}>
                        {item.question}
                      </div>
                      <div className="prose prose-sm max-w-none" style={{ alignSelf: "flex-start", padding: "12px 16px", background: "var(--surface)", border: "1px solid var(--glass-border)", borderRadius: "12px 12px 12px 0", fontSize: "0.95rem", color: "var(--ink)", lineHeight: 1.6 }}>
                        <ReactMarkdown>{item.answer}</ReactMarkdown>
                      </div>
                    </div>
                  ))}
                  
                  {isAnswering && (
                    <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                      <div style={{ alignSelf: "flex-start", padding: "12px 16px", background: "var(--surface)", border: "1px solid var(--glass-border)", borderRadius: "12px 12px 12px 0", display: "flex", alignItems: "center", gap: 8, color: "var(--slate)" }}>
                        <Loader2 size={16} className="animate-spin" /> Thinking...
                      </div>
                    </div>
                  )}
                </div>

                {/* Input Bar */}
                <div style={{ display: "flex", gap: 10 }}>
                  <input 
                    type="text" 
                    placeholder={questionLang === 'bn' ? "এই গবেষণাপত্র সম্পর্কিত প্রশ্নটি বাংলায় লিখুন..." : "Ask a specific question about this paper's methodology or findings..."}
                    value={userQuestion} onChange={e => setUserQuestion(e.target.value)}
                    onKeyDown={e => e.key === 'Enter' && handleAskPaper()}
                    style={{ flex: 1, padding: "0.85rem", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", background: "var(--surface)", fontSize: "0.95rem", outline: "none" }}
                  />
                  <button 
                    className="btn btn-green" 
                    onClick={handleAskPaper}
                    disabled={isAnswering}
                    style={{ padding: "0 1.5rem", fontWeight: 700, display: "flex", alignItems: "center", gap: 6 }}
                  >
                    <Send size={16} /> Ask
                  </button>
                </div>

              </div>

            </div>
          ) : (
            <div style={{ textAlign: "center", padding: "4rem", color: "var(--slate)" }}>
              Select a publication on the left to inspect intelligence.
            </div>
          )}

        </div>

      </div>
    </div>
  );
}

export default function PapersPage() {
  return (
    <Suspense fallback={<div style={{ padding: "4rem", textAlign: "center", color: "var(--slate)" }}>Loading Paper Intelligence...</div>}>
      <PapersContent />
    </Suspense>
  );
}

