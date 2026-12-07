"use client";
import SafeImg from "@/components/SafeImg";
import { useEffect, useState, useMemo } from "react";
import { apiFetch } from "../../lib/api";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Activity, Search, X, Filter } from "lucide-react";
import DataTable, { Column } from "../../components/DataTable";
import { INSTITUTE_LOGOS } from "../../lib/logos";

const GROUP_LABELS: Record<string, string> = {
  aqua: "Aquaculture & Fisheries",
  A: "Economics & Social Sciences",
  B: "Agri-Engineering & Environment",
  C: "Livestock (Core)",
  D: "Livestock (General)",
  E: "Food Engineering",
  F: "Food Safety Management",
  G: "Bioinformatics Engineering",
  H: "Veterinary & Microbiology",
  I: "Plant & Environmental Sciences",
};

const GROUP_COLORS: Record<string, string> = {
  aqua: "#00d4ff",
  A: "#4caf6d",
  B: "#f59e0b",
  C: "#ec4899",
  D: "#8b5cf6",
  E: "#14b8a6",
  F: "#f43f5e",
  G: "#3b82f6",
  H: "#84cc16",
  I: "#eab308",
};

export default function TopicsPage() {
  const [topics, setTopics] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [globalStats, setGlobalStats] = useState<any>({});
  const [searchQuery, setSearchQuery] = useState("");
  const router = useRouter();

  useEffect(() => {
    apiFetch("/api/stats/global").then(setGlobalStats).catch(console.error);
  }, []);

  useEffect(() => {
    apiFetch("/api/topics")
      .then((res) => { setTopics(res || []); setLoading(false); })
      .catch(console.error);
  }, []);

  // Derive unique groups from topic data
  const groups = useMemo(() => {
    const seen = new Set<string>();
    topics.forEach((t) => { if (t.group_code) seen.add(t.group_code); });
    return Array.from(seen).sort();
  }, [topics]);

  // Filter topics by search query
  const filteredTopics = useMemo(() => {
    return topics.filter((t) => {
      const matchesSearch =
        !searchQuery ||
        t.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        t.slug?.toLowerCase().includes(searchQuery.toLowerCase());
      return matchesSearch;
    });
  }, [topics, searchQuery]);

  const columns: Column<any>[] = [
    {
      key: "name",
      label: "Topic Name",
      render: (row) => (
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          {row.group_code && (
            <span
              style={{
                display: "inline-block",
                width: 8,
                height: 8,
                borderRadius: "50%",
                background: GROUP_COLORS[row.group_code] || "var(--green-mid)",
                flexShrink: 0,
              }}
            />
          )}
          <div>
            <div style={{ fontWeight: 700, color: "var(--ink)", fontSize: "0.9rem" }}>
              {row.name || row.slug?.replace(/_/g, " ")}
            </div>
            {row.group_code && (
              <div style={{ fontSize: "0.72rem", color: "var(--slate)", marginTop: 2 }}>
                {GROUP_LABELS[row.group_code] || row.group_code}
              </div>
            )}
          </div>
        </div>
      ),
    },
    {
      key: "total_papers",
      label: "Papers",
      width: "100px",
      render: (row) => (
        <span style={{ fontWeight: 700, color: "var(--ink)" }}>
          {(row.total_papers || 0).toLocaleString()}
        </span>
      ),
    },
    {
      key: "total_citations",
      label: "Citations",
      width: "110px",
      render: (row) => (
        <span style={{ color: "var(--green-dark)", fontWeight: 600 }}>
          {(row.total_citations || 0).toLocaleString()}
        </span>
      ),
    },
    {
      key: "top_institutions",
      label: "Top Institutes",
      sortable: false,
      width: "140px",
      render: (row) => (
        <div style={{ display: "flex", alignItems: "center" }}>
          {row.top_institutions?.map((inst: any, idx: number) => {
            const logo =
              INSTITUTE_LOGOS[inst.slug] ||
              `https://ui-avatars.com/api/?name=${encodeURIComponent(inst.name)}&background=0D8B66&color=fff`;
            return (
              <SafeImg
                key={inst.slug}
                src={logo}
                alt={inst.name}
                title={`${inst.name} (${inst.count} papers)`}
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: "50%",
                  objectFit: "cover",
                  marginLeft: idx === 0 ? 0 : -8,
                  boxShadow: "0 2px 6px rgba(6, 78, 59, 0.35)",
                  backgroundColor: "#fff",
                  position: "relative",
                  zIndex: row.top_institutions.length - idx,
                }}
              />
            );
          })}
        </div>
      ),
    },
    {
      key: "gap_count",
      label: "Gaps",
      width: "80px",
      render: (row) => (
        <span style={{ fontWeight: 600, color: row.gap_count > 0 ? "#f43f5e" : "var(--slate)" }}>
          {(row.gap_count || 0).toLocaleString()}
        </span>
      ),
    },
    {
      key: "biz_idea_count",
      label: "Biz Ideas",
      width: "95px",
      render: (row) => (
        <span style={{ fontWeight: 600, color: row.biz_idea_count > 0 ? "#10b981" : "var(--slate)" }}>
          {(row.biz_idea_count || 0).toLocaleString()}
        </span>
      ),
    },
    {
      key: "avg_citations",
      label: "Avg Cites",
      width: "95px",
      render: (row) => (
        <span style={{ color: "var(--slate)", fontWeight: 500 }}>
          {Number(row.avg_citations || 0).toFixed(1)}
        </span>
      ),
    },
    {
      key: "viability",
      label: "Viability",
      sortable: false,
      width: "110px",
      render: (row) => {
        const ratio =
          row.total_papers > 0
            ? (row.saas_idea_count + row.biz_idea_count) / row.total_papers
            : 0;
        let badgeClass = "badge-gray";
        let label = "Low";
        if (ratio > 1.5) { badgeClass = "badge-live"; label = "High"; }
        else if (ratio > 0.5) { badgeClass = "badge-green"; label = "Med"; }
        return <span className={`badge ${badgeClass}`}>{label}</span>;
      },
    },
    {
      key: "actions",
      label: "Action",
      sortable: false,
      width: "90px",
      render: (row) => (
        <button
          className="btn btn-green"
          style={{ width: "100%", padding: "5px 0", display: "flex", justifyContent: "center", fontSize: "0.8rem" }}
          onClick={(e) => { e.stopPropagation(); router.push(`/topics/${row.slug}`); }}
        >
          View
        </button>
      ),
    },
  ];

  return (
    <motion.div className="fade-in" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <header style={{ marginBottom: "2rem" }}>
        <h1 style={{ fontSize: "2.2rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.4rem" }}>
          Research Topics Database
        </h1>
        <p style={{ color: "var(--slate)", fontSize: "1rem" }}>
          {topics.length} research clusters extracted across Bangladesh&apos;s agriculture universities.
        </p>
      </header>

      {/* Stats Dashboard — 6 real metrics */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(160px, 1fr))",
          gap: "1rem",
          marginBottom: "2rem",
        }}
      >
        {[
          { label: "Topics", value: globalStats.total_topics?.toLocaleString() },
          { label: "Papers", value: globalStats.total_papers?.toLocaleString() },
          { label: "Citations", value: globalStats.total_citations?.toLocaleString() },
          { label: "Research Gaps", value: globalStats.total_gaps?.toLocaleString() },
          { label: "Biz Ideas", value: globalStats.total_biz_ideas?.toLocaleString() },
          { label: "Institutions", value: globalStats.total_institutions?.toLocaleString() },
        ].map((s) => (
          <div
            key={s.label}
            className="stat-card"
            style={{
              background: "linear-gradient(135deg, #ffffff, #f8fafc)",
              border: "1px solid var(--glass-border)",
              padding: "1.2rem 1.5rem",
              borderRadius: "14px",
            }}
          >
            <div
              className="stat-label"
              style={{
                color: "var(--slate)",
                fontSize: "0.78rem",
                fontWeight: 700,
                textTransform: "uppercase",
                letterSpacing: "0.5px",
                marginBottom: "0.4rem",
              }}
            >
              {s.label}
            </div>
            <div
              className="stat-value"
              style={{ fontSize: "1.8rem", fontWeight: 900, color: "var(--ink)" }}
            >
              {s.value || "…"}
            </div>
          </div>
        ))}
      </div>

      {/* Search + Group Filter Row */}
      <div
        style={{
          display: "flex",
          gap: "1rem",
          marginBottom: "1.5rem",
          flexWrap: "wrap",
          alignItems: "center",
        }}
      >
        {/* Search bar */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            background: "var(--surface)",
            border: "1px solid var(--glass-border)",
            borderRadius: 10,
            padding: "0 14px",
            flex: "1 1 280px",
            minWidth: 200,
            maxWidth: 440,
            boxShadow: "var(--shadow-sm)",
          }}
        >
          <Search size={16} color="var(--slate)" />
          <input
            type="text"
            placeholder="Search topics by name…"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            style={{
              border: "none",
              outline: "none",
              background: "transparent",
              fontSize: "0.9rem",
              color: "var(--ink)",
              padding: "10px 0",
              flex: 1,
              fontFamily: "inherit",
            }}
          />
          {searchQuery && (
            <button
              onClick={() => setSearchQuery("")}
              style={{ background: "none", border: "none", cursor: "pointer", color: "var(--slate)", padding: 0 }}
            >
              <X size={14} />
            </button>
          )}
        </div>

        <span style={{ marginLeft: "auto", fontSize: "0.82rem", color: "var(--slate)", fontWeight: 500 }}>
          {filteredTopics.length} of {topics.length} topics
        </span>
      </div>

      {loading ? (
        <div style={{ display: "flex", justifyContent: "center", padding: "4rem" }}>
          <Activity size={32} color="var(--green-mid)" className="animate-spin" />
        </div>
      ) : (
        <DataTable
          data={filteredTopics}
          columns={columns}
          pageSize={20}
          defaultSortKey="total_papers"
          defaultSortDir="desc"
          onRowClick={(row) => router.push(`/topics/${row.slug}`)}
        />
      )}
    </motion.div>
  );
}
