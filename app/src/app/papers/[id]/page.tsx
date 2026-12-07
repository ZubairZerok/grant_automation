"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { apiFetch } from "../../../lib/api";
import { motion } from "framer-motion";
import { 
  ArrowLeft, FileText, ExternalLink, Calendar, BookOpen, Quote, 
  Lightbulb, AlertTriangle, Users, MapPin, Zap, Building, Target, Terminal
} from "lucide-react";

export default function PaperProfilePage() {
  const { id } = useParams();
  const router = useRouter();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (id) {
      // id is usually URL encoded twice because of Next.js dynamic routing on URLs
      const decodedId = decodeURIComponent(id as string);
      apiFetch(`/api/papers/${encodeURIComponent(decodedId)}`)
        .then((res: any) => {
          setData(res);
          setLoading(false);
        })
        .catch((err: any) => {
          console.error(err);
          setLoading(false);
        });
    }
  }, [id]);

  if (loading) {
    return (
      <div style={{ padding: "4rem", display: "flex", justifyContent: "center", alignItems: "center" }}>
        <div style={{ color: "var(--slate)", fontSize: "1.2rem", display: "flex", alignItems: "center", gap: 12 }}>
          <div className="spinner"></div> Loading Deep Intelligence...
        </div>
      </div>
    );
  }

  if (!data || data.error) {
    return (
      <div style={{ padding: "4rem", textAlign: "center" }}>
        <h2 style={{ fontSize: "2rem", color: "var(--ink)" }}>Paper Not Found</h2>
        <p style={{ color: "var(--gray)", marginTop: "1rem" }}>This record may not exist or the link is invalid.</p>
        <button onClick={() => router.back()} className="btn" style={{ marginTop: "2rem" }}>
          Go Back
        </button>
      </div>
    );
  }

  return (
    <motion.div 
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      style={{ padding: "2rem", maxWidth: "1200px", margin: "0 auto", display: "flex", flexDirection: "column", gap: "2rem" }}
    >
      <button 
        onClick={() => router.back()} 
        className="btn-text" 
        style={{ alignSelf: "flex-start", display: "flex", alignItems: "center", gap: 8, padding: 0 }}
      >
        <ArrowLeft size={16} /> Back
      </button>

      {/* Header Section */}
      <header className="glass" style={{ padding: "2.5rem", borderTop: "6px solid var(--green-mid)" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: "1rem" }}>
          <div className="badge badge-green" style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <Calendar size={14} /> {data.year || "Unknown Year"}
          </div>
          {data.journal && (
            <div className="badge badge-gray" style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <BookOpen size={14} /> {data.journal}
            </div>
          )}
          <div className="badge badge-gray" style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <Quote size={14} /> {data.citations || 0} Citations
          </div>
        </div>

        <h1 style={{ fontSize: "2.5rem", fontWeight: 800, color: "var(--ink)", lineHeight: 1.2, marginBottom: "1.5rem" }}>
          {data.title}
        </h1>

        {data.authors && data.authors.length > 0 && (
          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", marginBottom: "2rem" }}>
            {data.authors.map((author: any, idx: number) => (
              <span key={idx} style={{ padding: "4px 10px", backgroundColor: "var(--gray-light)", borderRadius: "var(--radius-sm)", fontSize: "0.85rem", color: "var(--gray-mid)", display: "flex", alignItems: "center", gap: 6 }}>
                <Users size={12} /> {author.name}
              </span>
            ))}
          </div>
        )}

        <div style={{ display: "flex", gap: "1rem" }}>
          <a 
            href={data.id} 
            target="_blank" 
            rel="noreferrer"
            className="btn" 
            style={{ display: "flex", alignItems: "center", gap: 8, backgroundColor: "var(--black)", color: "white" }}
          >
            <ExternalLink size={16} /> View on OpenAlex
          </a>
        </div>
      </header>

      <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: "2rem", alignItems: "start" }}>
        
        {/* Main Content Column */}
        <div style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
          
          {(!data.findings?.length && !data.research_gaps?.length && !data.commercialization_opportunities?.length) && (
            <section className="glass" style={{ padding: "3rem", textAlign: "center", borderTop: "4px solid var(--gray)" }}>
              <Terminal size={40} color="var(--slate)" style={{ margin: "0 auto", marginBottom: "1rem" }} />
              <h2 style={{ fontSize: "1.5rem", fontWeight: 700, color: "var(--ink)", marginBottom: "0.5rem" }}>
                AI Intelligence Pending
              </h2>
              <p style={{ color: "var(--gray-mid)", fontSize: "1rem", maxWidth: "400px", margin: "0 auto" }}>
                This paper has been ingested from OpenAlex, but has not yet passed through the mass analysis pipeline. Run the AI worker script to extract SaaS ideas and research gaps!
              </p>
            </section>
          )}

          {/* Abstract / Findings */}
          {(data.findings && data.findings.length > 0) && (
            <section className="glass" style={{ padding: "2rem" }}>
              <h2 style={{ fontSize: "1.4rem", fontWeight: 700, color: "var(--ink)", marginBottom: "1.5rem", display: "flex", alignItems: "center", gap: 8 }}>
                <FileText size={20} color="var(--blue)" /> Key Findings & Syntheses
              </h2>
              <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                {data.findings.map((finding: string, idx: number) => (
                  <div key={idx} style={{ padding: "1rem", backgroundColor: "var(--gray-light)", borderRadius: "var(--radius-sm)", borderLeft: "3px solid var(--blue)", color: "var(--gray-mid)", lineHeight: 1.6 }}>
                    {finding}
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Research Gaps */}
          {(data.research_gaps && data.research_gaps.length > 0) && (
            <section className="glass" style={{ padding: "2rem", borderTop: "4px solid var(--orange)" }}>
              <h2 style={{ fontSize: "1.4rem", fontWeight: 700, color: "var(--ink)", marginBottom: "1.5rem", display: "flex", alignItems: "center", gap: 8 }}>
                <AlertTriangle size={20} color="var(--orange)" /> Identified Research Gaps
              </h2>
              <ul style={{ listStyleType: "none", padding: 0, margin: 0, display: "flex", flexDirection: "column", gap: "1rem" }}>
                {data.research_gaps.map((gap: string, idx: number) => (
                  <li key={idx} style={{ padding: "1rem", backgroundColor: "var(--orange-light, #FFF7ED)", borderRadius: "var(--radius-sm)", color: "var(--orange-dark, #9A3412)", lineHeight: 1.6, display: "flex", gap: "1rem", alignItems: "flex-start" }}>
                    <div style={{ marginTop: "4px" }}><AlertTriangle size={16} /></div>
                    <div>{gap}</div>
                  </li>
                ))}
              </ul>
            </section>
          )}

          {/* Commercialization / SaaS Opps */}
          {(data.commercialization_opportunities && data.commercialization_opportunities.length > 0) && (
            <section className="glass" style={{ padding: "2rem", borderTop: "4px solid var(--green-glow)" }}>
              <h2 style={{ fontSize: "1.4rem", fontWeight: 700, color: "var(--ink)", marginBottom: "1.5rem", display: "flex", alignItems: "center", gap: 8 }}>
                <Zap size={20} color="var(--green-glow)" /> Commercial & SaaS Viability
              </h2>
              <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
                {data.commercialization_opportunities.map((opp: any, idx: number) => (
                  <div key={idx} style={{ border: "1px solid var(--glass-border)", borderRadius: "var(--radius-md)", overflow: "hidden" }}>
                    <div style={{ padding: "1rem 1.5rem", backgroundColor: "var(--gray-dark)", borderBottom: "1px solid var(--glass-border)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <div style={{ display: "flex", alignItems: "center", gap: 8, fontWeight: 700, color: "var(--ink)" }}>
                        {opp.type.toLowerCase().includes("saas") || opp.idea.toLowerCase().includes("saas") ? (
                          <Terminal size={16} color="var(--blue)" />
                        ) : (
                          <Building size={16} color="var(--green-mid)" />
                        )}
                        {opp.type}
                      </div>
                      <div className={`badge ${opp.feasibility === 'High' ? 'badge-green' : 'badge-gray'}`}>
                        Feasibility: {opp.feasibility}
                      </div>
                    </div>
                    <div style={{ padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
                      <p style={{ fontSize: "1.05rem", color: "var(--gray-mid)", lineHeight: 1.6 }}>{opp.idea}</p>
                      
                      {opp.target_customers && (
                        <div style={{ display: "flex", gap: 8, fontSize: "0.9rem" }}>
                          <Target size={16} color="var(--slate)" style={{ flexShrink: 0, marginTop: 2 }} />
                          <div><strong style={{ color: "var(--ink)" }}>Target Customers:</strong> <span style={{ color: "var(--gray)" }}>{opp.target_customers}</span></div>
                        </div>
                      )}
                      
                      {opp.revenue_model && (
                        <div style={{ display: "flex", gap: 8, fontSize: "0.9rem" }}>
                          <BookOpen size={16} color="var(--slate)" style={{ flexShrink: 0, marginTop: 2 }} />
                          <div><strong style={{ color: "var(--ink)" }}>Revenue Model:</strong> <span style={{ color: "var(--gray)" }}>{opp.revenue_model}</span></div>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

        </div>

        {/* Sidebar Column */}
        <div style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
          
          {/* Bangladesh Context */}
          {data.bangladesh_context && (
            <div className="glass" style={{ padding: "1.5rem", borderLeft: "4px solid var(--slate)" }}>
              <h3 style={{ fontSize: "1.1rem", fontWeight: 700, color: "var(--ink)", marginBottom: "1rem", display: "flex", alignItems: "center", gap: 8 }}>
                <MapPin size={18} color="var(--slate)" /> Bangladesh Context
              </h3>
              <p style={{ color: "var(--gray-mid)", fontSize: "0.95rem", lineHeight: 1.6 }}>
                {data.bangladesh_context}
              </p>
            </div>
          )}

          {/* Research to Product Pathway */}
          {data.research_to_product_pathway && (
            <div className="glass" style={{ padding: "1.5rem", backgroundColor: "var(--gray-dark)" }}>
              <h3 style={{ fontSize: "1.1rem", fontWeight: 700, color: "var(--ink)", marginBottom: "1rem", display: "flex", alignItems: "center", gap: 8 }}>
                <Lightbulb size={18} color="var(--yellow)" /> R&D to Product Pathway
              </h3>
              <p style={{ color: "var(--gray-mid)", fontSize: "0.95rem", lineHeight: 1.6 }}>
                {data.research_to_product_pathway}
              </p>
            </div>
          )}

        </div>
      </div>
    </motion.div>
  );
}
