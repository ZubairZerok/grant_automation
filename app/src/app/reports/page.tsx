"use client";

import { useEffect, useState, Suspense } from "react";
import { apiFetch } from "../../lib/api";
import { Activity, Printer, FileText, Download } from "lucide-react";

function ReportPageContent() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch("/api/dashboard")
      .then(res => {
        setData(res);
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to load dashboard data", err);
        setLoading(false);
      });
  }, []);

  const handlePrint = () => {
    window.print();
  };

  if (loading) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "60vh" }}>
        <Activity size={32} className="animate-spin" color="var(--green-mid)" />
      </div>
    );
  }

  if (!data) return <div className="empty-state">No report data available.</div>;

  const currentYear = new Date().getFullYear();

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "2rem", maxWidth: "900px", margin: "0 auto", paddingBottom: "4rem" }}>
      {/* Non-printable controls */}
      <div className="no-print" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h1 style={{ fontSize: "2.5rem", fontWeight: 800, color: "var(--ink)" }}>Report Generator</h1>
          <p style={{ color: "var(--slate)" }}>Print or save as PDF to share intelligence insights.</p>
        </div>
        <button className="btn btn-green" onClick={handlePrint} style={{ display: "flex", alignItems: "center", gap: "8px" }}>
          <Printer size={16} /> Print / Save PDF
        </button>
      </div>

      {/* Printable Report Container */}
      <div 
        className="print-container"
        style={{ 
          background: "white", 
          padding: "3rem", 
          borderRadius: "12px", 
          boxShadow: "0 4px 20px rgba(0,0,0,0.05)",
          color: "black",
          border: "1px solid #e2e8f0"
        }}
      >
        <div style={{ textAlign: "center", marginBottom: "3rem", borderBottom: "2px solid #10b981", paddingBottom: "2rem" }}>
          <h1 style={{ fontSize: "2.5rem", fontWeight: 900, color: "#064e3b", margin: 0, textTransform: "uppercase", letterSpacing: "1px" }}>ScholarInsyt Report</h1>
          <h2 style={{ fontSize: "1.2rem", fontWeight: 500, color: "#475569", marginTop: "0.5rem" }}>Bangladesh Agriculture Research Intelligence</h2>
          <p style={{ fontSize: "0.9rem", color: "#64748b", marginTop: "1rem" }}>Generated: {new Date().toLocaleDateString()}</p>
        </div>

        {/* Global Stats */}
        <section style={{ marginBottom: "3rem" }}>
          <h3 style={{ fontSize: "1.5rem", fontWeight: 800, color: "#0f172a", marginBottom: "1.5rem", borderBottom: "1px solid #cbd5e1", paddingBottom: "0.5rem" }}>Executive Summary</h3>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: "1rem" }}>
            <div style={{ padding: "1.5rem", background: "#f8fafc", borderRadius: "8px", border: "1px solid #e2e8f0", textAlign: "center" }}>
              <div style={{ fontSize: "2rem", fontWeight: 900, color: "#059669" }}>{data.stats?.total_papers?.toLocaleString()}</div>
              <div style={{ fontSize: "0.8rem", fontWeight: 700, color: "#64748b", textTransform: "uppercase" }}>Total Papers</div>
            </div>
            <div style={{ padding: "1.5rem", background: "#f8fafc", borderRadius: "8px", border: "1px solid #e2e8f0", textAlign: "center" }}>
              <div style={{ fontSize: "2rem", fontWeight: 900, color: "#059669" }}>{data.stats?.total_citations?.toLocaleString()}</div>
              <div style={{ fontSize: "0.8rem", fontWeight: 700, color: "#64748b", textTransform: "uppercase" }}>Total Citations</div>
            </div>
            <div style={{ padding: "1.5rem", background: "#f8fafc", borderRadius: "8px", border: "1px solid #e2e8f0", textAlign: "center" }}>
              <div style={{ fontSize: "2rem", fontWeight: 900, color: "#059669" }}>{data.stats?.total_institutions?.toLocaleString()}</div>
              <div style={{ fontSize: "0.8rem", fontWeight: 700, color: "#64748b", textTransform: "uppercase" }}>Institutions</div>
            </div>
            <div style={{ padding: "1.5rem", background: "#f8fafc", borderRadius: "8px", border: "1px solid #e2e8f0", textAlign: "center" }}>
              <div style={{ fontSize: "2rem", fontWeight: 900, color: "#059669" }}>{data.stats?.total_biz_ideas?.toLocaleString()}</div>
              <div style={{ fontSize: "0.8rem", fontWeight: 700, color: "#64748b", textTransform: "uppercase" }}>Biz/Tech Ideas</div>
            </div>
          </div>
        </section>

        {/* Top Topics */}
        <section style={{ marginBottom: "3rem" }}>
          <h3 style={{ fontSize: "1.5rem", fontWeight: 800, color: "#0f172a", marginBottom: "1.5rem", borderBottom: "1px solid #cbd5e1", paddingBottom: "0.5rem" }}>Top Research Areas</h3>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.95rem" }}>
            <thead>
              <tr style={{ background: "#f1f5f9", textAlign: "left", borderBottom: "2px solid #cbd5e1" }}>
                <th style={{ padding: "12px", color: "#334155", fontWeight: 700 }}>Topic Name</th>
                <th style={{ padding: "12px", color: "#334155", fontWeight: 700, textAlign: "right" }}>Papers</th>
                <th style={{ padding: "12px", color: "#334155", fontWeight: 700, textAlign: "right" }}>Avg. Citations</th>
              </tr>
            </thead>
            <tbody>
              {data.top_topics?.slice(0, 8).map((t: any, i: number) => (
                <tr key={i} style={{ borderBottom: "1px solid #e2e8f0" }}>
                  <td style={{ padding: "12px", fontWeight: 600, color: "#0f172a" }}>{t.name}</td>
                  <td style={{ padding: "12px", textAlign: "right", color: "#475569" }}>{t.total_papers?.toLocaleString()}</td>
                  <td style={{ padding: "12px", textAlign: "right", color: "#475569" }}>{t.avg_citations?.toFixed(1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        {/* Top Institutions */}
        <section style={{ marginBottom: "3rem", pageBreakInside: "avoid" }}>
          <h3 style={{ fontSize: "1.5rem", fontWeight: 800, color: "#0f172a", marginBottom: "1.5rem", borderBottom: "1px solid #cbd5e1", paddingBottom: "0.5rem" }}>Key Collaborating Institutions</h3>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.95rem" }}>
            <thead>
              <tr style={{ background: "#f1f5f9", textAlign: "left", borderBottom: "2px solid #cbd5e1" }}>
                <th style={{ padding: "12px", color: "#334155", fontWeight: 700 }}>Institution</th>
                <th style={{ padding: "12px", color: "#334155", fontWeight: 700, textAlign: "right" }}>Co-Authored Papers</th>
              </tr>
            </thead>
            <tbody>
              {data.top_institutions?.slice(0, 8).map((t: any, i: number) => (
                <tr key={i} style={{ borderBottom: "1px solid #e2e8f0" }}>
                  <td style={{ padding: "12px", fontWeight: 600, color: "#0f172a" }}>{t.name}</td>
                  <td style={{ padding: "12px", textAlign: "right", color: "#475569" }}>{t.total_papers?.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
        
        {/* Top Scholars */}
        <section style={{ marginBottom: "3rem", pageBreakInside: "avoid" }}>
          <h3 style={{ fontSize: "1.5rem", fontWeight: 800, color: "#0f172a", marginBottom: "1.5rem", borderBottom: "1px solid #cbd5e1", paddingBottom: "0.5rem" }}>Leading Scholars (by Citations)</h3>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.95rem" }}>
            <thead>
              <tr style={{ background: "#f1f5f9", textAlign: "left", borderBottom: "2px solid #cbd5e1" }}>
                <th style={{ padding: "12px", color: "#334155", fontWeight: 700 }}>Scholar Name</th>
                <th style={{ padding: "12px", color: "#334155", fontWeight: 700, textAlign: "right" }}>Papers</th>
                <th style={{ padding: "12px", color: "#334155", fontWeight: 700, textAlign: "right" }}>Citations</th>
              </tr>
            </thead>
            <tbody>
              {data.top_scholars?.slice(0, 8).map((t: any, i: number) => (
                <tr key={i} style={{ borderBottom: "1px solid #e2e8f0" }}>
                  <td style={{ padding: "12px", fontWeight: 600, color: "#0f172a" }}>{t.name}</td>
                  <td style={{ padding: "12px", textAlign: "right", color: "#475569" }}>{t.total_papers?.toLocaleString()}</td>
                  <td style={{ padding: "12px", textAlign: "right", color: "#475569" }}>{t.total_citations?.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </div>

      <style dangerouslySetInnerHTML={{__html: `
        @media print {
          body {
            background: white !important;
          }
          .no-print, .sidebar, .mobile-nav {
            display: none !important;
          }
          .print-container {
            box-shadow: none !important;
            padding: 0 !important;
            border: none !important;
            width: 100% !important;
            margin: 0 !important;
          }
          /* Override layout constraints for print */
          main {
            padding: 0 !important;
            margin: 0 !important;
          }
        }
      `}} />
    </div>
  );
}

export default function ReportPage() {
  return (
    <Suspense fallback={
      <div style={{ display: "flex", justifyContent: "center", padding: "4rem", color: "var(--green-mid)" }}>
        <Activity size={32} className="animate-spin" />
      </div>
    }>
      <ReportPageContent />
    </Suspense>
  );
}
