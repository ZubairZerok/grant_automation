"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowLeft, Lightbulb, CheckCircle2, Activity, Target, Cpu, BookOpen, FileText, Globe, ChevronDown } from "lucide-react";
import Link from "next/link";
import { api } from "@/lib/api";

const OPP_COLORS: Record<string, string> = {
  "SaaS platform": "#7ec98f",
  "Physical product": "#4caf6d",
  "Training program": "#a8d5b5",
  "Consulting service": "#2e7d4f",
  "Mobile app": "#81c995",
  "Hardware device": "#b2dfdb",
  "Aquaculture/Agriculture product": "#c8e6c9",
};

export default function BusinessDetailPage() {
  const { slug } = useParams();
  const router = useRouter();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [isSummaryOpen, setIsSummaryOpen] = useState(false);

  useEffect(() => {
    if (slug) {
      setLoading(true);
      api.businessDetail(String(slug))
        .then(setData)
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [slug]);

  if (loading) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "60vh" }}>
        <Activity size={32} color="var(--green-mid)" className="animate-spin" />
      </div>
    );
  }

  if (!data) {
    return (
      <div style={{ padding: "4rem", textAlign: "center", color: "var(--gray)" }}>
        <h3>Opportunity Not Found</h3>
        <p>The requested business intelligence opportunity could not be resolved.</p>
        <button className="btn btn-green" onClick={() => router.push("/business")} style={{ marginTop: "1rem" }}>
          Back to Business Intelligence
        </button>
      </div>
    );
  }

  const FeasibilityMeter = ({ value }: { value: string }) => {
    const color = value === "High" ? "var(--green-mid)" : value === "Medium" ? "#f59e0b" : "#ef4444";
    const bg = value === "High" ? "rgba(16, 185, 129, 0.08)" : value === "Medium" ? "rgba(245, 158, 11, 0.08)" : "rgba(239, 68, 68, 0.08)";
    const border = value === "High" ? "rgba(16, 185, 129, 0.25)" : value === "Medium" ? "rgba(245, 158, 11, 0.25)" : "rgba(239, 68, 68, 0.25)";
    return (
      <div style={{ padding: "1.25rem", borderRadius: "12px", background: bg, border: `1px solid ${border}`, display: "flex", alignItems: "center", gap: "12px", flex: 1 }}>
        <div style={{ width: "14px", height: "14px", borderRadius: "50%", background: color, boxShadow: `0 0 10px ${color}` }} />
        <div>
          <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>Market Feasibility</div>
          <div style={{ fontSize: "1.25rem", fontWeight: 800, color: color }}>{value}</div>
        </div>
      </div>
    );
  };

  const ImpactMeter = ({ value }: { value: string }) => {
    const color = value === "High" ? "var(--green-mid)" : value === "Medium" ? "#f59e0b" : "#ef4444";
    const bg = value === "High" ? "rgba(16, 185, 129, 0.08)" : value === "Medium" ? "rgba(245, 158, 11, 0.08)" : "rgba(239, 68, 68, 0.08)";
    const border = value === "High" ? "rgba(16, 185, 129, 0.25)" : value === "Medium" ? "rgba(245, 158, 11, 0.25)" : "rgba(239, 68, 68, 0.25)";
    return (
      <div style={{ padding: "1.25rem", borderRadius: "12px", background: bg, border: `1px solid ${border}`, display: "flex", alignItems: "center", gap: "12px", flex: 1 }}>
        <div style={{ width: "14px", height: "14px", borderRadius: "50%", background: color, boxShadow: `0 0 10px ${color}` }} />
        <div>
          <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>Commercial Impact</div>
          <div style={{ fontSize: "1.25rem", fontWeight: 800, color: color }}>{value}</div>
        </div>
      </div>
    );
  };

  const renderRoadmapSteps = (text: string) => {
    if (!text) return null;
    const steps = text.split(". ").map(s => s.trim()).filter(s => s.length > 5);
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem", position: "relative", paddingLeft: "1.75rem", borderLeft: "2px dashed var(--glass-border)", marginTop: "1rem", marginLeft: "0.5rem" }}>
        {steps.map((step, idx) => (
          <div key={idx} style={{ position: "relative" }}>
            <div style={{
              position: "absolute",
              left: "-2.4rem",
              top: "4px",
              width: "18px",
              height: "18px",
              borderRadius: "50%",
              background: "var(--green-mid)",
              border: "4px solid var(--surface)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              boxShadow: "var(--shadow-sm)"
            }} />
            <div className="glass" style={{ padding: "1rem", borderRadius: "8px", background: "rgba(255,255,255,0.4)" }}>
              <span style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--green-dark)", textTransform: "uppercase", display: "block", marginBottom: "4px" }}>
                Phase {idx + 1}
              </span>
              <p style={{ margin: 0, fontSize: "0.9rem", color: "var(--ink)", lineHeight: 1.4 }}>
                {step.endsWith('.') ? step : step + '.'}
              </p>
            </div>
          </div>
        ))}
      </div>
    );
  };

  return (
    <motion.div 
      className="fade-in" 
      initial={{ opacity: 0, y: -10 }} 
      animate={{ opacity: 1, y: 0 }} 
      transition={{ duration: 0.3 }}
      style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}
    >
      {/* Breadcrumbs & Back */}
      <div>
        <button 
          onClick={() => router.push("/business")}
          className="btn btn-ghost"
          style={{ display: "flex", alignItems: "center", gap: 6, padding: "8px 12px", fontSize: "0.85rem", marginBottom: "0.5rem" }}
        >
          <ArrowLeft size={16} /> Back to Pipeline
        </button>
        <div style={{ fontSize: "0.82rem", color: "var(--gray)" }}>
          Business Intelligence / <strong style={{ color: "var(--slate)" }}>Opportunity #{data.id}</strong>
        </div>
      </div>

      {/* Main Header / Badges */}
      <div className="glass" style={{ padding: "2rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div style={{ display: "flex", gap: "8px", alignItems: "center", flexWrap: "wrap" }}>
          <span className="badge" style={{
            background: OPP_COLORS[data.type] ? OPP_COLORS[data.type] + "30" : "var(--green-light)",
            color: OPP_COLORS[data.type] || "var(--green-mid)",
            fontSize: "0.8rem", padding: "6px 14px"
          }}>
            <Lightbulb size={14} style={{ marginRight: 6 }} /> {data.type}
          </span>
          {data.topic_slug && (
            <Link href={`/topics/${data.topic_slug}`} style={{ textDecoration: "none" }}>
              <span className="badge badge-gray hover-green" style={{ fontSize: "0.8rem", padding: "6px 14px", cursor: "pointer" }}>
                Domain: {data.topic_name}
              </span>
            </Link>
          )}
        </div>

        <h1 style={{ fontSize: "2rem", fontWeight: 800, color: "var(--ink)", lineHeight: 1.3, margin: 0 }}>
          {data.idea}
        </h1>

        <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap", width: "100%", marginTop: "0.5rem" }}>
          <FeasibilityMeter value={data.feasibility} />
          <ImpactMeter value={data.impact} />
        </div>
      </div>

      {/* Grid: Specifications & Local Context */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr", gap: "1.5rem" }}>
        
        {/* Local Context Callout */}
        {data.bangladesh_context && (
          <div style={{
            padding: "1.25rem 1.5rem",
            borderRadius: "var(--radius)",
            background: "linear-gradient(135deg, rgba(76, 175, 109, 0.08), rgba(245, 158, 11, 0.08))",
            border: "1px solid rgba(76, 175, 109, 0.25)",
            display: "flex",
            gap: "12px",
            alignItems: "flex-start",
            boxShadow: "var(--shadow-sm)"
          }}>
            <Globe size={22} color="var(--green-mid)" style={{ flexShrink: 0, marginTop: "2px" }} />
            <div>
              <h4 style={{ margin: "0 0 4px", fontSize: "1rem", fontWeight: 700, color: "var(--green-dark)" }}>Bangladesh Market Context</h4>
              <p style={{ margin: 0, fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.5 }}>{data.bangladesh_context}</p>
            </div>
          </div>
        )}

        {/* Specs Grid */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: "1.5rem" }}>
          {data.target_customers && (
            <div className="glass" style={{ padding: "1.5rem" }}>
              <h3 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--ink)", display: "flex", alignItems: "center", gap: 8, marginBottom: "0.75rem" }}>
                <Target size={18} color="var(--green-mid)" /> Target Customers
              </h3>
              <p style={{ margin: 0, fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.5 }}>
                {data.target_customers}
              </p>
            </div>
          )}

          {data.revenue_model && (
            <div className="glass" style={{ padding: "1.5rem" }}>
              <h3 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--ink)", display: "flex", alignItems: "center", gap: 8, marginBottom: "0.75rem" }}>
                <Globe size={18} color="var(--green-mid)" /> Revenue Model
              </h3>
              <p style={{ margin: 0, fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.5 }}>
                {data.revenue_model}
              </p>
            </div>
          )}

          {data.tech_stack && (
            <div className="glass" style={{ padding: "1.5rem" }}>
              <h3 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--ink)", display: "flex", alignItems: "center", gap: 8, marginBottom: "0.75rem" }}>
                <Cpu size={18} color="var(--green-mid)" /> Technology Stack
              </h3>
              <p style={{ margin: 0, fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.5 }}>
                {data.tech_stack}
              </p>
            </div>
          )}
        </div>

      </div>

      {/* Pathway / Commercialization Roadmap */}
      {data.research_to_product_pathway && (
        <div className="glass" style={{ padding: "2rem" }}>
          <h2 style={{ fontSize: "1.25rem", fontWeight: 800, color: "var(--ink)", margin: 0, display: "flex", alignItems: "center", gap: 8 }}>
            <Lightbulb size={20} color="var(--green-mid)" /> Research-to-Product Commercialization Roadmap
          </h2>
          <p style={{ color: "var(--gray)", fontSize: "0.85rem", marginTop: 4, marginBottom: "1rem" }}>
            AI-extracted roadmap showing the practical steps required to bring this academic research to market.
          </p>
          {renderRoadmapSteps(data.research_to_product_pathway)}
        </div>
      )}

      {/* Academic Foundation (Paper Card) */}
      <div className="glass" style={{ padding: "2rem" }}>
        <h2 style={{ fontSize: "1.25rem", fontWeight: 800, color: "var(--ink)", margin: "0 0 0.5rem" }}>
          Academic Foundation
        </h2>
        <p style={{ color: "var(--gray)", fontSize: "0.85rem", margin: "0 0 1rem" }}>
          This commercial opportunity was derived from the following peer-reviewed agricultural research publication:
        </p>

        <div style={{ border: "1px solid var(--glass-border)", borderRadius: "8px", padding: "1.25rem", background: "rgba(0,0,0,0.01)" }}>
          <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginBottom: "8px" }}>
            <span className="badge badge-gray">{data.paper_year}</span>
            <span className="badge badge-gray">{data.paper_journal || "Unspecified Journal"}</span>
            <span className="badge badge-green">{data.paper_citations || 0} Citations</span>
          </div>
          
          <h3 style={{ fontSize: "1.1rem", fontWeight: 700, margin: "0 0 10px", lineHeight: 1.4 }}>
            <Link href={`/papers/${encodeURIComponent(data.paper_id)}`} className="hover-green" style={{ color: "var(--ink)", textDecoration: "none" }}>
              {data.paper_title}
            </Link>
          </h3>

          {data.paper_doi && (
            <div style={{ fontSize: "0.8rem", color: "var(--gray)", marginBottom: "12px" }}>
              DOI: <a href={`https://doi.org/${data.paper_doi}`} target="_blank" rel="noopener noreferrer" style={{ color: "var(--green-dark)", textDecoration: "none" }}>{data.paper_doi}</a>
            </div>
          )}

          {data.paper_summary && (
            <>
              <button 
                onClick={() => setIsSummaryOpen(!isSummaryOpen)}
                className="btn btn-ghost"
                style={{ display: "flex", alignItems: "center", gap: "6px", padding: "8px 12px", fontSize: "0.8rem", width: "100%", justifyContent: "center", border: "1px dashed var(--glass-border)", marginTop: "12px" }}
              >
                {isSummaryOpen ? "Hide Paper Summary" : "Show AI Research Summary"} <ChevronDown size={14} style={{ transform: isSummaryOpen ? "rotate(180deg)" : "none", transition: "transform 0.2s" }} />
              </button>
              <AnimatePresence>
                {isSummaryOpen && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    style={{ overflow: "hidden" }}
                  >
                    <div style={{ padding: "12px 0 0", borderTop: "1px solid var(--glass-border)", marginTop: "12px", fontSize: "0.9rem", color: "var(--slate)", lineHeight: 1.5 }}>
                      {data.paper_summary}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </>
          )}
        </div>
      </div>

      {/* Explore Related Ideas Panel */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: "1.5rem" }}>
        
        {/* Same Paper */}
        <div className="glass" style={{ padding: "1.5rem" }}>
          <h3 style={{ fontSize: "1.1rem", fontWeight: 700, marginBottom: "1rem", display: "flex", alignItems: "center", gap: "8px" }}>
            <FileText size={18} color="var(--green-mid)" /> From the Same Research Paper
          </h3>
          {data.related_paper_opps?.length === 0 ? (
            <p style={{ color: "var(--slate)", fontSize: "0.85rem", fontStyle: "italic" }}>No other ideas extracted from this paper.</p>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
              {data.related_paper_opps.map((ropp: any) => (
                <div key={ropp.id} style={{ borderBottom: "1px solid var(--glass-border)", paddingBottom: "10px" }}>
                  <div style={{ display: "flex", gap: "6px", marginBottom: "4px" }}>
                    <span className="badge" style={{ fontSize: "0.65rem", padding: "2px 6px" }}>{ropp.type}</span>
                    <span className="badge badge-gray" style={{ fontSize: "0.65rem", padding: "2px 6px" }}>{ropp.feasibility} Feasibility</span>
                  </div>
                  <Link href={`/business/${ropp.id}`} style={{ textDecoration: "none" }}>
                    <p className="hover-green" style={{ fontSize: "0.88rem", margin: 0, color: "var(--ink)", fontWeight: 600, lineHeight: 1.3 }}>
                      {ropp.idea}
                    </p>
                  </Link>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Same Topic */}
        <div className="glass" style={{ padding: "1.5rem" }}>
          <h3 style={{ fontSize: "1.1rem", fontWeight: 700, marginBottom: "1rem", display: "flex", alignItems: "center", gap: "8px" }}>
            <BookOpen size={18} color="var(--green-mid)" /> Similar Opportunities in Domain
          </h3>
          {data.related_topic_opps?.length === 0 ? (
            <p style={{ color: "var(--slate)", fontSize: "0.85rem", fontStyle: "italic" }}>No similar ideas in this topic area.</p>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
              {data.related_topic_opps.map((ropp: any) => (
                <div key={ropp.id} style={{ borderBottom: "1px solid var(--glass-border)", paddingBottom: "10px" }}>
                  <div style={{ display: "flex", gap: "6px", marginBottom: "4px" }}>
                    <span className="badge" style={{ fontSize: "0.65rem", padding: "2px 6px" }}>{ropp.type}</span>
                    <span className="badge badge-gray" style={{ fontSize: "0.65rem", padding: "2px 6px" }}>{ropp.feasibility} Feasibility</span>
                  </div>
                  <Link href={`/business/${ropp.id}`} style={{ textDecoration: "none" }}>
                    <p className="hover-green" style={{ fontSize: "0.88rem", margin: 0, color: "var(--ink)", fontWeight: 600, lineHeight: 1.3 }}>
                      {ropp.idea}
                    </p>
                  </Link>
                  <span style={{ fontSize: "0.7rem", color: "var(--gray)", display: "block", marginTop: "4px", textOverflow: "ellipsis", overflow: "hidden", whiteSpace: "nowrap" }}>
                    Paper: {ropp.paper_title}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

      </div>
    </motion.div>
  );
}
