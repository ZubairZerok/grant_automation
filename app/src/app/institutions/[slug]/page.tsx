"use client";
import { useEffect, useState } from "react";
import { api, apiFetch } from "../../../lib/api";
import { useParams, useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { ArrowLeft, BookOpen, Quote, FileText, Users, Beaker, Activity } from "lucide-react";
import DataTable, { Column } from "../../../components/DataTable";
import { INSTITUTE_LOGOS } from "../../../lib/logos";

export default function InstitutionDetailPage() {
  const { slug } = useParams();
  const router = useRouter();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  const [intel, setIntel] = useState<any>(null);
  const [intelLoading, setIntelLoading] = useState(true);

  useEffect(() => {
    if (slug) {
      apiFetch(`/api/institutions/${slug}`).then((res: any) => {
        setData(res);
        setLoading(false);
      }).catch((err: any) => {
        console.error(err);
        setLoading(false);
      });

      api.getInstitutionIntelligence(slug as string).then((res: any) => {
        setIntel(res);
      }).catch((err: any) => {
        console.warn("Institution intelligence note:", err);
      }).finally(() => {
        setIntelLoading(false);
      });
    }
  }, [slug]);

  if (loading) return (
    <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "50vh" }}>
      <Activity size={32} color="var(--green-mid)" className="animate-spin" />
    </div>
  );

  if (!data) return <div style={{ padding: "4rem", textAlign: "center", color: "var(--gray)" }}>Institution Not Found</div>;

  const paperColumns: Column<any>[] = [
    {
      key: "title",
      label: "Paper",
      render: (row) => (
        <div>
          <h4 style={{ fontSize: "0.95rem", fontWeight: 700, color: "var(--green-dark)", marginBottom: 4 }}>{row.title}</h4>
          <p style={{ fontSize: "0.8rem", color: "var(--gray)", display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical", overflow: "hidden" }}>{row.summary || row.authors}</p>
        </div>
      )
    },
    { key: "year", label: "Year", width: "80px" },
    { key: "citations", label: "Citations", width: "100px" },
    {
      key: "actions",
      label: "Action",
      sortable: false,
      width: "100px",
      render: (row) => (
        <button
          className="btn btn-green"
          style={{ width: "100%", padding: "6px 0", display: "flex", justifyContent: "center", fontSize: "0.8rem" }}
          onClick={(e) => { e.stopPropagation(); router.push(`/papers/${encodeURIComponent(row.id)}`); }}
        >
          View
        </button>
      )
    }
  ];

  const logo = INSTITUTE_LOGOS[data.slug] || `https://ui-avatars.com/api/?name=${encodeURIComponent(data.name)}&background=0D8B66&color=fff`;

  return (
    <motion.div className="fade-in" initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} style={{ paddingBottom: "4rem" }}>
      <button
        onClick={() => router.back()}
        className="btn btn-slate"
        style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: "2rem" }}
      >
        <ArrowLeft size={16} /> Back
      </button>

      <header style={{ marginBottom: "2rem" }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 20, marginBottom: "1.5rem" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "20px" }}>
            <img
              src={logo}
              alt={data.name}
              style={{
                width: 80,
                height: 80,
                borderRadius: "50%",
                objectFit: "cover",
                border: "2px solid var(--green-mid)",
                backgroundColor: "#fff"
              }}
            />
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 4 }}>
                <h1 style={{ fontSize: "2.3rem", fontWeight: 800, color: "var(--ink)", margin: 0 }}>{data.name}</h1>
                {intel?.innovation_index && (
                  <span className="badge" style={{ background: "rgba(16, 185, 129, 0.15)", color: "var(--green-dark)", fontWeight: 700, padding: "4px 10px" }}>
                    ⭐ {intel.innovation_index}
                  </span>
                )}
              </div>
              {data.ror && <p style={{ color: "var(--gray)", fontSize: "0.95rem" }}>ROR: <code>{data.ror}</code></p>}
            </div>
          </div>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: "1.5rem", marginBottom: "2rem" }}>
          <div className="glass" style={{ padding: "1.5rem", borderLeft: "4px solid var(--green-mid)" }}>
            <div style={{ color: "var(--gray)", fontSize: "0.9rem", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
              <FileText size={16} color="var(--green-mid)" /> Joint Papers
            </div>
            <div style={{ fontSize: "2rem", fontWeight: 800, color: "var(--ink)" }}>{data.total_papers}</div>
          </div>
          <div className="glass" style={{ padding: "1.5rem", borderLeft: "4px solid var(--green-glow)" }}>
            <div style={{ color: "var(--gray)", fontSize: "0.9rem", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
              <Quote size={16} color="var(--green-glow)" /> Total Citations
            </div>
            <div style={{ fontSize: "2rem", fontWeight: 800, color: "var(--ink)" }}>{data.total_citations}</div>
          </div>
          <div className="glass" style={{ padding: "1.5rem", borderLeft: "4px solid var(--slate)" }}>
            <div style={{ color: "var(--gray)", fontSize: "0.9rem", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
              <Beaker size={16} color="var(--slate)" /> Research Topics
            </div>
            <div style={{ fontSize: "2rem", fontWeight: 800, color: "var(--ink)" }}>{data.topics?.length || 0}</div>
          </div>
        </div>

        {/* ─── Strategic Institutional Audit (Deep Qualitative Intelligence) ─── */}
        {intel && (
          <div style={{
            background: "#fff",
            border: "1px solid var(--glass-border)",
            borderRadius: 16,
            padding: "2rem",
            marginBottom: "2rem",
            boxShadow: "var(--shadow-sm)"
          }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: "1rem" }}>
              <span className="badge" style={{ background: "linear-gradient(135deg, #10b981 0%, #059669 100%)", color: "#fff", fontWeight: 700 }}>
                Deep Diagnostic Audit
              </span>
              <h3 style={{ fontSize: "1.3rem", fontWeight: 800, color: "var(--ink)", margin: 0 }}>
                Institutional Strategic Diagnostic & Trajectory
              </h3>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1.5rem", marginTop: "1.25rem" }}>
              {/* Strategic Diagnostic */}
              <div style={{ gridColumn: "1 / -1", background: "rgba(248, 250, 252, 0.7)", padding: "1.25rem", borderRadius: 12, border: "1px solid var(--glass-border)" }}>
                <h4 style={{ fontSize: "0.95rem", fontWeight: 700, color: "var(--ink)", marginBottom: 8 }}>
                  🔬 Scientific Leadership & Research Posture
                </h4>
                <p style={{ fontSize: "0.92rem", color: "var(--slate)", lineHeight: 1.6, margin: 0 }}>
                  {intel.strategic_diagnostic}
                </p>
              </div>

              {/* Pillars of Strength */}
              <div style={{ background: "rgba(16, 185, 129, 0.04)", border: "1px solid rgba(16, 185, 129, 0.25)", padding: "1.25rem", borderRadius: 12 }}>
                <h4 style={{ fontSize: "0.95rem", fontWeight: 700, color: "#065f46", marginBottom: 8 }}>
                  🛡️ Genuine Scientific Strengths
                </h4>
                <p style={{ fontSize: "0.88rem", color: "var(--slate)", lineHeight: 1.6, margin: 0 }}>
                  {intel.top_strengths}
                </p>
              </div>

              {/* Critical Blindspots & Obsolescence Warnings */}
              <div style={{ background: "rgba(239, 68, 68, 0.04)", border: "1px solid rgba(239, 68, 68, 0.25)", padding: "1.25rem", borderRadius: 12 }}>
                <h4 style={{ fontSize: "0.95rem", fontWeight: 700, color: "#991b1b", marginBottom: 8 }}>
                  🚨 Critical Blindspots & Obsolescence Traps
                </h4>
                <p style={{ fontSize: "0.88rem", color: "var(--slate)", lineHeight: 1.6, margin: 0 }}>
                  {intel.critical_blindspots}
                </p>
              </div>

              {/* Modernization Roadmap */}
              <div style={{ gridColumn: "1 / -1", background: "linear-gradient(135deg, rgba(16, 185, 129, 0.05) 0%, rgba(5, 150, 105, 0.02) 100%)", border: "1px solid rgba(16, 185, 129, 0.25)", padding: "1.5rem", borderRadius: 12 }}>
                <h4 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--green-dark)", marginBottom: 8 }}>
                  🛠️ 5-Step Modernization & Upgrade Roadmap
                </h4>
                <p style={{ fontSize: "0.9rem", color: "var(--ink)", lineHeight: 1.7, margin: 0 }}>
                  {intel.modernization_roadmap}
                </p>
              </div>
            </div>
          </div>
        )}
      </header>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "2rem", marginBottom: "3rem" }}>
        {/* Top Topics */}
        <div className="glass" style={{ padding: "2rem" }}>
          <h3 style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--ink)", marginBottom: "1.5rem", display: "flex", alignItems: "center", gap: 8 }}>
            <Beaker size={20} color="var(--green-mid)" /> Top Fields of Study
          </h3>

          <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
            {data.topics?.map((topic: any, idx: number) => (
              <div
                key={topic.slug}
                style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0.8rem", borderRadius: "8px", backgroundColor: "var(--bg)", border: "1px solid var(--slate)", cursor: "pointer", transition: "all 0.2s ease" }}
                onClick={() => router.push(`/topics/${topic.slug}`)}
              >
                <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
                  <div style={{ fontWeight: 700, color: "var(--gray)", width: "20px", textAlign: "right" }}>{idx + 1}.</div>
                  <span style={{ fontWeight: 600, color: "var(--green-dark)" }}>{topic.name}</span>
                </div>
                <div style={{ fontSize: "0.85rem", color: "var(--gray)", textAlign: "right", whiteSpace: "nowrap", marginLeft: "10px" }}>
                  <span style={{ fontWeight: 700, color: "var(--green-mid)" }}>{topic.total_papers}</span> papers
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Key Scholars */}
        <div className="glass" style={{ padding: "2rem" }}>
          <h3 style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--ink)", marginBottom: "1.5rem", display: "flex", alignItems: "center", gap: 8 }}>
            <Users size={20} color="var(--green-glow)" /> Key Scholars
          </h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
            {data.top_scholars?.map((scholar: any, idx: number) => (
              <div
                key={scholar.id}
                style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0.8rem", borderRadius: "8px", backgroundColor: "var(--bg)", border: "1px solid var(--slate)", cursor: "pointer", transition: "all 0.2s ease" }}
                onClick={() => router.push(`/scholars/${scholar.id}`)}
              >
                <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
                  <div style={{ width: 24, height: 24, borderRadius: "50%", backgroundColor: "var(--slate)", color: "var(--white)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: "0.75rem", fontWeight: 700 }}>
                    {idx + 1}
                  </div>
                  <span style={{ fontWeight: 600, color: "var(--green-dark)" }}>{scholar.name}</span>
                </div>
                <div style={{ fontSize: "0.8rem", color: "var(--gray)", textAlign: "right" }}>
                  <span style={{ fontWeight: 700, color: "var(--ink)" }}>{scholar.inst_papers}</span> papers
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Full Research Corpus */}
      <div className="glass" style={{ padding: "2rem" }}>
        <h3 style={{ fontSize: "1.4rem", fontWeight: 800, color: "var(--ink)", marginBottom: "1.5rem" }}>
          Research Corpus <span style={{ fontSize: "1rem", color: "var(--gray)", fontWeight: 500, marginLeft: 8 }}>({(data.papers?.length || 0).toLocaleString()} papers)</span>
        </h3>
        <DataTable
          data={data.papers || []}
          columns={paperColumns}
          pageSize={data.papers?.length || 1000}
          defaultSortKey="citations"
          defaultSortDir="desc"
          onRowClick={(row) => router.push(`/papers/${encodeURIComponent(row.id)}`)}
        />
      </div>

    </motion.div>
  );
}
