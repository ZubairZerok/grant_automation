"use client";

import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Brain, Send, Sparkles, AlertTriangle, ShieldCheck, TrendingUp,
  Cpu, Building2, Lightbulb, RefreshCw, Terminal, ChevronDown,
  ChevronRight, Bot, User, Flame, Compass, Database, CheckCircle2,
  Layers, ArrowRight
} from "lucide-react";
import ReactMarkdown from "react-markdown";
import { api } from "@/lib/api";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  reasoning?: string;
  timestamp: string;
}

const QUICK_PROMPTS = [
  {
    icon: Building2,
    title: "Audit BAU's Blindspots",
    prompt: "Audit Bangladesh Agricultural University (BAU) — what are their genuine scientific strengths, and what are their critical blindspots and obsolescence traps?"
  },
  {
    icon: ShieldCheck,
    title: "National Salinity Readiness",
    prompt: "Evaluate Bangladesh's sovereign research readiness for climate-induced soil and water salinity intrusion in the southern delta."
  },
  {
    icon: Lightbulb,
    title: "Commercialization Chasm",
    prompt: "Why do 31,700+ papers from Bangladesh produce almost zero domestic venture-funded AgTech startups? Audit the structural failure between academia and industry."
  },
  {
    icon: Flame,
    title: "BRRI vs BARI Diagnosis",
    prompt: "Compare Bangladesh Rice Research Institute (BRRI) vs Bangladesh Agricultural Research Institute (BARI) in terms of innovation speed, climate resilience, and modern genomics."
  },
  {
    icon: Compass,
    title: "Top Aquaculture Frontiers",
    prompt: "What are the top 5 high-impact, commercially viable spinoff opportunities in Bangladesh's shrimp and finfish aquaculture sector?"
  }
];

export default function BrainTerminalPage() {
  const [activeTab, setActiveTab] = useState<"oracle" | "national" | "scanner">("oracle");
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "assistant",
      content: "### Welcome to the ScholarInsyt National Intelligence Brain\n\nI am the autonomous macro-synthesis brain trained on Bangladesh's entire agricultural research corpus across **23 national universities and research institutes**.\n\nI do not simply list papers or count citations. I analyze **scientific trajectories, decadal paradigm shifts, institutional blindspots, and sovereign commercial frontiers**.\n\nAsk me anything about any institution, research domain, national vulnerability, or commercialization opportunity.",
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [expandedReasoning, setExpandedReasoning] = useState<Record<string, boolean>>({});

  // National Audit State
  const [nationalAudit, setNationalAudit] = useState<any>(null);
  const [auditLoading, setAuditLoading] = useState(false);

  // Health / Scanner State
  const [systemHealth, setSystemHealth] = useState<any>(null);
  const paperLabel: string = systemHealth?.total_papers?.toLocaleString() ?? "the full corpus of";

  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, streaming]);

  // Load National Audit
  const fetchNationalAudit = async (force = false) => {
    setAuditLoading(true);
    try {
      const data = await api.getNationalAudit(force);
      setNationalAudit(data);
    } catch (err) {
      console.error("Failed to load national audit:", err);
    } finally {
      setAuditLoading(false);
    }
  };

  // Load System Health
  const fetchHealth = async () => {
    try {
      const data = await api.health();
      setSystemHealth(data);
    } catch (err) {
      console.error("Failed to load system health:", err);
    }
  };

  useEffect(() => {
    fetchNationalAudit();
    fetchHealth();
  }, []);

  const handleSendMessage = async (textToSend?: string) => {
    const text = (textToSend || input).trim();
    if (!text || streaming) return;

    const userMsgId = "msg_" + Date.now();
    const assistantMsgId = "asst_" + (Date.now() + 1);

    const userMessage: ChatMessage = {
      id: userMsgId,
      role: "user",
      content: text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    const initialAssistantMessage: ChatMessage = {
      id: assistantMsgId,
      role: "assistant",
      content: "",
      reasoning: "",
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages(prev => [...prev, userMessage, initialAssistantMessage]);
    setInput("");
    setStreaming(true);
    setExpandedReasoning(prev => ({ ...prev, [assistantMsgId]: true }));

    const historyPayload = messages.slice(-6).map(m => ({
      role: m.role,
      content: m.content
    }));

    try {
      await api.streamBrainChat(
        { message: text, history: historyPayload },
        {
          onReasoning: (delta) => {
            setMessages(prev =>
              prev.map(m => m.id === assistantMsgId ? { ...m, reasoning: (m.reasoning || "") + delta } : m)
            );
          },
          onContent: (delta) => {
            setMessages(prev =>
              prev.map(m => m.id === assistantMsgId ? { ...m, content: m.content + delta } : m)
            );
          },
          onError: (err) => {
            setMessages(prev =>
              prev.map(m => m.id === assistantMsgId ? { ...m, content: m.content + `\n\n**Error:** ${err}` } : m)
            );
          }
        }
      );
    } catch (error: any) {
      setMessages(prev =>
        prev.map(m => m.id === assistantMsgId ? { ...m, content: `**Brain Interface Error:** ${error?.message || "Failed to reach DeepSeek v4 Flash engine."}` } : m)
      );
    } finally {
      setStreaming(false);
    }
  };

  return (
    <div className="container" style={{ maxWidth: 1400, paddingBottom: "4rem" }}>
      {/* ─── Top Header ─── */}
      <div className="topbar" style={{ marginBottom: "1.5rem" }}>
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
            <span className="badge" style={{ background: "linear-gradient(135deg, #10b981 0%, #059669 100%)", color: "#fff", fontWeight: 700, padding: "4px 10px", display: "flex", alignItems: "center", gap: 6 }}>
              <Brain size={14} /> National Strategic Brain
            </span>
            <span className="badge" style={{ background: "rgba(16, 185, 129, 0.1)", color: "var(--green-dark)", border: "1px solid rgba(16, 185, 129, 0.3)" }}>
              Engine: DeepSeek v4 Flash (Max Reasoning)
            </span>
          </div>
          <h1 style={{ fontSize: "2rem", fontWeight: 800, color: "var(--ink)" }}>
            Sovereign Research Intelligence Terminal
          </h1>
          <p style={{ color: "var(--slate)", fontSize: "0.95rem", marginTop: 4 }}>
            Autonomous macroscopic synthesis across {paperLabel} papers, 23 national universities & institutes, and 199 specialized domains.
          </p>
        </div>

        {/* Tab Switcher */}
        <div style={{ display: "flex", gap: 6, background: "var(--slate-light)", padding: 4, borderRadius: 12, border: "1px solid var(--glass-border)" }}>
          <button
            onClick={() => setActiveTab("oracle")}
            className="btn"
            style={{
              padding: "8px 16px",
              fontSize: "0.85rem",
              fontWeight: 600,
              borderRadius: 8,
              background: activeTab === "oracle" ? "#fff" : "transparent",
              color: activeTab === "oracle" ? "var(--green-dark)" : "var(--slate)",
              boxShadow: activeTab === "oracle" ? "var(--shadow-xs)" : "none",
              border: "none"
            }}
          >
            🧠 Brain Oracle (Chat)
          </button>
          <button
            onClick={() => setActiveTab("national")}
            className="btn"
            style={{
              padding: "8px 16px",
              fontSize: "0.85rem",
              fontWeight: 600,
              borderRadius: 8,
              background: activeTab === "national" ? "#fff" : "transparent",
              color: activeTab === "national" ? "var(--green-dark)" : "var(--slate)",
              boxShadow: activeTab === "national" ? "var(--shadow-xs)" : "none",
              border: "none"
            }}
          >
            🇧🇩 National Sovereign Audit
          </button>
          <button
            onClick={() => setActiveTab("scanner")}
            className="btn"
            style={{
              padding: "8px 16px",
              fontSize: "0.85rem",
              fontWeight: 600,
              borderRadius: 8,
              background: activeTab === "scanner" ? "#fff" : "transparent",
              color: activeTab === "scanner" ? "var(--green-dark)" : "var(--slate)",
              boxShadow: activeTab === "scanner" ? "var(--shadow-xs)" : "none",
              border: "none"
            }}
          >
            🧭 Brain Self-Diagnostics
          </button>
        </div>
      </div>

      {/* ─── TAB 1: BRAIN ORACLE (CHATBOT) ─── */}
      {activeTab === "oracle" && (
        <div style={{ display: "grid", gridTemplateColumns: "1fr 340px", gap: "1.5rem" }}>
          {/* Main Chat Stream Area */}
          <div style={{
            background: "var(--surface)",
            border: "1px solid var(--glass-border)",
            borderRadius: 16,
            display: "flex",
            flexDirection: "column",
            height: "75vh",
            overflow: "hidden",
            boxShadow: "var(--shadow-sm)"
          }}>
            {/* Messages Scroll Area */}
            <div style={{ flex: 1, overflowY: "auto", padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1.2rem" }}>
              {messages.map((msg) => (
                <div
                  key={msg.id}
                  style={{
                    display: "flex",
                    gap: 12,
                    alignItems: "flex-start",
                    maxWidth: msg.role === "user" ? "80%" : "100%",
                    alignSelf: msg.role === "user" ? "flex-end" : "flex-start"
                  }}
                >
                  {/* Icon */}
                  {msg.role === "assistant" && (
                    <div style={{
                      width: 36,
                      height: 36,
                      borderRadius: 10,
                      background: "linear-gradient(135deg, #10b981 0%, #059669 100%)",
                      color: "#fff",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      flexShrink: 0,
                      boxShadow: "0 2px 8px rgba(16, 185, 129, 0.3)"
                    }}>
                      <Brain size={20} />
                    </div>
                  )}

                  <div style={{ flex: 1 }}>
                    {/* Role Header */}
                    <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4, justifyContent: msg.role === "user" ? "flex-end" : "flex-start" }}>
                      <span style={{ fontSize: "0.78rem", fontWeight: 700, color: msg.role === "user" ? "var(--green-dark)" : "var(--ink)" }}>
                        {msg.role === "user" ? "You" : "ScholarInsyt Brain"}
                      </span>
                      <span style={{ fontSize: "0.72rem", color: "var(--slate)" }}>
                        {msg.timestamp}
                      </span>
                    </div>

                    {/* Reasoning Accordion (DeepSeek Thinking Process) */}
                    {msg.reasoning && (
                      <div style={{
                        marginBottom: 10,
                        border: "1px solid rgba(16, 185, 129, 0.2)",
                        borderRadius: 10,
                        background: "rgba(16, 185, 129, 0.03)",
                        overflow: "hidden"
                      }}>
                        <button
                          onClick={() => setExpandedReasoning(prev => ({ ...prev, [msg.id]: !prev[msg.id] }))}
                          style={{
                            width: "100%",
                            padding: "8px 12px",
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "space-between",
                            background: "transparent",
                            border: "none",
                            cursor: "pointer",
                            fontSize: "0.78rem",
                            color: "var(--green-dark)",
                            fontWeight: 600
                          }}
                        >
                          <span style={{ display: "flex", alignItems: "center", gap: 6 }}>
                            <Sparkles size={13} />
                            Brain Chain-of-Thought Reasoning
                          </span>
                          {expandedReasoning[msg.id] ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                        </button>
                        {expandedReasoning[msg.id] && (
                          <div style={{
                            padding: "10px 12px",
                            fontSize: "0.78rem",
                            color: "var(--slate)",
                            fontFamily: "monospace",
                            lineHeight: 1.5,
                            borderTop: "1px dashed rgba(16, 185, 129, 0.2)",
                            background: "rgba(255, 255, 255, 0.6)",
                            maxHeight: 200,
                            overflowY: "auto"
                          }}>
                            {msg.reasoning}
                          </div>
                        )}
                      </div>
                    )}

                    {/* Content Box */}
                    <div style={{
                      padding: "1rem 1.25rem",
                      borderRadius: 14,
                      background: msg.role === "user" ? "var(--green-light)" : "#fff",
                      border: msg.role === "user" ? "1px solid rgba(16, 185, 129, 0.25)" : "1px solid var(--glass-border)",
                      color: "var(--ink)",
                      fontSize: "0.92rem",
                      lineHeight: 1.6,
                      boxShadow: msg.role === "user" ? "none" : "var(--shadow-xs)"
                    }}>
                      {msg.content ? (
                        <div className="markdown-content">
                          <ReactMarkdown>
                            {msg.content}
                          </ReactMarkdown>
                        </div>
                      ) : (
                        <div style={{ display: "flex", alignItems: "center", gap: 8, color: "var(--slate)" }}>
                          <Cpu size={16} className="animate-spin" />
                          <span>DeepSeek v4 Flash is synthesizing deep strategic intelligence...</span>
                        </div>
                      )}
                    </div>
                  </div>

                  {msg.role === "user" && (
                    <div style={{
                      width: 36,
                      height: 36,
                      borderRadius: 10,
                      background: "var(--slate-light)",
                      color: "var(--slate)",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      flexShrink: 0
                    }}>
                      <User size={18} />
                    </div>
                  )}
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>

            {/* Input Bar */}
            <div style={{ padding: "1rem 1.25rem", borderTop: "1px solid var(--glass-border)", background: "rgba(248, 250, 252, 0.7)" }}>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  handleSendMessage();
                }}
                style={{ display: "flex", gap: 10, alignItems: "center" }}
              >
                <input
                  type="text"
                  placeholder="Ask the Brain: audit an institution, critique research blindspots, evaluate salinity resilience..."
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  disabled={streaming}
                  style={{
                    flex: 1,
                    padding: "12px 16px",
                    borderRadius: 12,
                    border: "1px solid var(--glass-border)",
                    background: "#fff",
                    color: "var(--ink)",
                    fontSize: "0.92rem",
                    outline: "none"
                  }}
                />
                <button
                  type="submit"
                  disabled={streaming || !input.trim()}
                  className="btn btn-primary"
                  style={{
                    padding: "12px 20px",
                    borderRadius: 12,
                    fontWeight: 600,
                    display: "flex",
                    alignItems: "center",
                    gap: 6
                  }}
                >
                  <Send size={16} />
                  <span>Send</span>
                </button>
              </form>
            </div>
          </div>

          {/* Right Sidebar: Strategic Inquiry Prompts */}
          <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
            <div style={{
              background: "var(--surface)",
              border: "1px solid var(--glass-border)",
              borderRadius: 16,
              padding: "1.25rem",
              boxShadow: "var(--shadow-sm)"
            }}>
              <h3 style={{ fontSize: "0.95rem", fontWeight: 700, color: "var(--ink)", marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
                <Sparkles size={16} color="var(--green-dark)" />
                Strategic Diagnostic Prompts
              </h3>
              <p style={{ fontSize: "0.8rem", color: "var(--slate)", marginBottom: "1rem" }}>
                Click any prompt to trigger a deep qualitative analysis across the national corpus:
              </p>

              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                {QUICK_PROMPTS.map((qp, idx) => {
                  const Icon = qp.icon;
                  return (
                    <button
                      key={idx}
                      onClick={() => handleSendMessage(qp.prompt)}
                      disabled={streaming}
                      style={{
                        padding: "10px 12px",
                        borderRadius: 10,
                        border: "1px solid var(--glass-border)",
                        background: "rgba(248, 250, 252, 0.6)",
                        textAlign: "left",
                        cursor: "pointer",
                        transition: "all 0.15s ease"
                      }}
                      onMouseEnter={(e) => (e.currentTarget.style.borderColor = "var(--green)")}
                      onMouseLeave={(e) => (e.currentTarget.style.borderColor = "var(--glass-border)")}
                    >
                      <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
                        <Icon size={14} color="var(--green-dark)" />
                        <span style={{ fontSize: "0.82rem", fontWeight: 700, color: "var(--ink)" }}>{qp.title}</span>
                      </div>
                      <p style={{ fontSize: "0.75rem", color: "var(--slate)", lineHeight: 1.4, margin: 0 }}>
                        {qp.prompt.length > 80 ? qp.prompt.slice(0, 80) + "..." : qp.prompt}
                      </p>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Brain Status Card */}
            <div style={{
              background: "linear-gradient(135deg, rgba(16, 185, 129, 0.08) 0%, rgba(5, 150, 105, 0.04) 100%)",
              border: "1px solid rgba(16, 185, 129, 0.2)",
              borderRadius: 16,
              padding: "1.25rem"
            }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
                <span style={{ width: 8, height: 8, borderRadius: "50%", background: "#10b981", boxShadow: "0 0 8px #10b981" }} />
                <h4 style={{ fontSize: "0.88rem", fontWeight: 700, color: "var(--green-dark)", margin: 0 }}>
                  Brain Operational
                </h4>
              </div>
              <p style={{ fontSize: "0.8rem", color: "var(--slate)", lineHeight: 1.5, margin: 0 }}>
                Powered by <strong>DeepSeek v4 Flash</strong> with chain-of-thought verification. Real-time context grounded in SQLite WAL database.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* ─── TAB 2: NATIONAL SOVEREIGN AUDIT ─── */}
      {activeTab === "national" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
          {/* Header Action */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div>
              <h2 style={{ fontSize: "1.3rem", fontWeight: 800, color: "var(--ink)" }}>
                Bangladesh Sovereign Agro-Research Posture
              </h2>
              <p style={{ fontSize: "0.88rem", color: "var(--slate)" }}>
                Macroeconomic synthesis across {paperLabel} peer-reviewed outputs, national delta priorities, and food sovereignty.
              </p>
            </div>
            <button
              onClick={() => fetchNationalAudit(true)}
              disabled={auditLoading}
              className="btn btn-secondary"
              style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.85rem" }}
            >
              <RefreshCw size={14} className={auditLoading ? "animate-spin" : ""} />
              Re-Synthesize National Audit
            </button>
          </div>

          {auditLoading ? (
            <div style={{ padding: "4rem", textAlign: "center", color: "var(--slate)" }}>
              <Cpu size={32} className="animate-spin" style={{ margin: "0 auto 12px" }} />
              <p>DeepSeek v4 Flash is synthesizing the National Sovereign Audit...</p>
            </div>
          ) : nationalAudit ? (
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1.5rem" }}>
              {/* Sovereign Strengths */}
              <div style={{
                background: "#fff",
                border: "1px solid rgba(16, 185, 129, 0.3)",
                borderRadius: 16,
                padding: "1.5rem",
                boxShadow: "var(--shadow-xs)"
              }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
                  <ShieldCheck size={20} color="#059669" />
                  <h3 style={{ fontSize: "1.05rem", fontWeight: 700, color: "#065f46", margin: 0 }}>
                    Sovereign Scientific Pillars
                  </h3>
                </div>
                <div className="markdown-content" style={{ fontSize: "0.9rem", lineHeight: 1.6, color: "var(--ink)" }}>
                  <ReactMarkdown>{nationalAudit.sovereign_strengths}</ReactMarkdown>
                </div>
              </div>

              {/* Systemic Vulnerabilities */}
              <div style={{
                background: "#fff",
                border: "1px solid rgba(239, 68, 68, 0.3)",
                borderRadius: 16,
                padding: "1.5rem",
                boxShadow: "var(--shadow-xs)"
              }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
                  <AlertTriangle size={20} color="#dc2626" />
                  <h3 style={{ fontSize: "1.05rem", fontWeight: 700, color: "#991b1b", margin: 0 }}>
                    Systemic Vulnerabilities & Vassalage
                  </h3>
                </div>
                <div className="markdown-content" style={{ fontSize: "0.9rem", lineHeight: 1.6, color: "var(--ink)" }}>
                  <ReactMarkdown>{nationalAudit.systemic_vulnerabilities}</ReactMarkdown>
                </div>
              </div>

              {/* Delta 2100 & Yield Gap */}
              <div style={{
                background: "#fff",
                border: "1px solid rgba(245, 158, 11, 0.3)",
                borderRadius: 16,
                padding: "1.5rem",
                boxShadow: "var(--shadow-xs)"
              }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
                  <TrendingUp size={20} color="#d97706" />
                  <h3 style={{ fontSize: "1.05rem", fontWeight: 700, color: "#92400e", margin: 0 }}>
                    Delta Plan 2100 & Climate Salinity Threats
                  </h3>
                </div>
                <div className="markdown-content" style={{ fontSize: "0.9rem", lineHeight: 1.6, color: "var(--ink)" }}>
                  <ReactMarkdown>{nationalAudit.yield_gap_threats}</ReactMarkdown>
                </div>
              </div>

              {/* The Commercialization Chasm */}
              <div style={{
                background: "#fff",
                border: "1px solid rgba(139, 92, 246, 0.3)",
                borderRadius: 16,
                padding: "1.5rem",
                boxShadow: "var(--shadow-xs)"
              }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
                  <Lightbulb size={20} color="#7c3aed" />
                  <h3 style={{ fontSize: "1.05rem", fontWeight: 700, color: "#5b21b6", margin: 0 }}>
                    The Academic-Commercialization Chasm
                  </h3>
                </div>
                <div className="markdown-content" style={{ fontSize: "0.9rem", lineHeight: 1.6, color: "var(--ink)" }}>
                  <ReactMarkdown>{nationalAudit.commercialization_chasm}</ReactMarkdown>
                </div>
              </div>

              {/* 5 Sovereign Strategic Directives */}
              <div style={{
                gridColumn: "1 / -1",
                background: "linear-gradient(135deg, rgba(16, 185, 129, 0.06) 0%, rgba(5, 150, 105, 0.02) 100%)",
                border: "1px solid rgba(16, 185, 129, 0.3)",
                borderRadius: 16,
                padding: "1.75rem",
                boxShadow: "var(--shadow-sm)"
              }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
                  <Sparkles size={22} color="var(--green-dark)" />
                  <h3 style={{ fontSize: "1.15rem", fontWeight: 800, color: "var(--green-dark)", margin: 0 }}>
                    5 Sovereign Directives for Bangladesh AgTech Leadership (2030-2035)
                  </h3>
                </div>
                <div className="markdown-content" style={{ fontSize: "0.92rem", lineHeight: 1.7, color: "var(--ink)" }}>
                  <ReactMarkdown>{nationalAudit.strategic_recommendations}</ReactMarkdown>
                </div>
              </div>
            </div>
          ) : (
            <div style={{ padding: "4rem", textAlign: "center", color: "var(--slate)" }}>
              No National Audit loaded. Click above to generate.
            </div>
          )}
        </div>
      )}

      {/* ─── TAB 3: BRAIN SELF-DIAGNOSTICS & SCANNER ─── */}
      {activeTab === "scanner" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
          <div>
            <h2 style={{ fontSize: "1.3rem", fontWeight: 800, color: "var(--ink)" }}>
              Brain Self-Diagnostics & Knowledge Coverage Scanner
            </h2>
            <p style={{ fontSize: "0.88rem", color: "var(--slate)" }}>
              The brain inspects its own knowledge corpus, tracks continuous AI processing, and diagnoses unaddressed literature gaps.
            </p>
          </div>

          {/* Metric Cards */}
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: "1rem" }}>
            <div style={{ background: "#fff", padding: "1.25rem", borderRadius: 14, border: "1px solid var(--glass-border)", boxShadow: "var(--shadow-xs)" }}>
              <span style={{ fontSize: "0.8rem", color: "var(--slate)", fontWeight: 600 }}>Total Corpus Papers</span>
              <p style={{ fontSize: "1.75rem", fontWeight: 800, color: "var(--ink)", margin: "4px 0 0" }}>
                {systemHealth?.total_papers?.toLocaleString() || "—"}
              </p>
            </div>
            <div style={{ background: "#fff", padding: "1.25rem", borderRadius: 14, border: "1px solid var(--glass-border)", boxShadow: "var(--shadow-xs)" }}>
              <span style={{ fontSize: "0.8rem", color: "var(--slate)", fontWeight: 600 }}>Analyzed & Synthesized</span>
              <p style={{ fontSize: "1.75rem", fontWeight: 800, color: "var(--green-dark)", margin: "4px 0 0" }}>
                {systemHealth?.analyzed_papers?.toLocaleString() || "—"}
              </p>
            </div>
            <div style={{ background: "#fff", padding: "1.25rem", borderRadius: 14, border: "1px solid var(--glass-border)", boxShadow: "var(--shadow-xs)" }}>
              <span style={{ fontSize: "0.8rem", color: "var(--slate)", fontWeight: 600 }}>Commercial Opportunities</span>
              <p style={{ fontSize: "1.75rem", fontWeight: 800, color: "#7c3aed", margin: "4px 0 0" }}>
                {systemHealth?.table_stats?.find((t: any) => t.name === "commercialization_opps")?.count?.toLocaleString() || "—"}
              </p>
            </div>
            <div style={{ background: "#fff", padding: "1.25rem", borderRadius: 14, border: "1px solid var(--glass-border)", boxShadow: "var(--shadow-xs)" }}>
              <span style={{ fontSize: "0.8rem", color: "var(--slate)", fontWeight: 600 }}>Methodological Extracts</span>
              <p style={{ fontSize: "1.75rem", fontWeight: 800, color: "#0284c7", margin: "4px 0 0" }}>
                {systemHealth?.table_stats?.find((t: any) => t.name === "statistical_methods")?.count?.toLocaleString() || "—"}
              </p>
            </div>
          </div>

          {/* Self-Aware Gap Scanner */}
          <div style={{
            background: "#fff",
            border: "1px solid var(--glass-border)",
            borderRadius: 16,
            padding: "1.75rem",
            boxShadow: "var(--shadow-sm)"
          }}>
            <h3 style={{ fontSize: "1.05rem", fontWeight: 700, color: "var(--ink)", marginBottom: 12, display: "flex", alignItems: "center", gap: 8 }}>
              <Layers size={18} color="var(--green-dark)" />
              Corpus Self-Awareness: What the Brain Knows vs. What is Missing in Bangladesh
            </h3>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1.25rem" }}>
              <div style={{ background: "rgba(16, 185, 129, 0.04)", border: "1px solid rgba(16, 185, 129, 0.2)", borderRadius: 12, padding: "1.25rem" }}>
                <h4 style={{ fontSize: "0.9rem", fontWeight: 700, color: "var(--green-dark)", marginBottom: 8 }}>
                  ✅ Saturating Knowledge Zones (High Research Density)
                </h4>
                <ul style={{ fontSize: "0.85rem", color: "var(--slate)", lineHeight: 1.6, paddingLeft: 18 }}>
                  <li><strong>Rice Agronomy & NPK Dosing:</strong> Heavily over-studied (&gt;4,200 papers). High saturation of empirical trials.</li>
                  <li><strong>Inland Carp & Tilapia Polyculture:</strong> Dense publication record across Mymensingh, Khulna, and Rangpur.</li>
                  <li><strong>Arsenic Hydrogeology:</strong> Extensive historical groundwater surveying (&gt;1,800 papers).</li>
                </ul>
              </div>

              <div style={{ background: "rgba(239, 68, 68, 0.04)", border: "1px solid rgba(239, 68, 68, 0.2)", borderRadius: 12, padding: "1.25rem" }}>
                <h4 style={{ fontSize: "0.9rem", fontWeight: 700, color: "#dc2626", marginBottom: 8 }}>
                  🚨 Acute Blindspots in Bangladesh Research (Missing Science)
                </h4>
                <ul style={{ fontSize: "0.85rem", color: "var(--slate)", lineHeight: 1.6, paddingLeft: 18 }}>
                  <li><strong>CRISPR/Cas9 Targeted Gene Editing:</strong> Less than 0.2% of national publications utilize modern gene editing.</li>
                  <li><strong>Agri-Robotics & Autonomous Field Mechanization:</strong> Almost completely absent; research remains manual or tractor-level.</li>
                  <li><strong>Soil Microbiome Metagenomics:</strong> Disproportionately low; reliant on classical culture plating over next-gen sequencing.</li>
                  <li><strong>Cold-Chain Post-Harvest Tech:</strong> Acute gap causing 25-35% harvest loss across perishable horticulture.</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
