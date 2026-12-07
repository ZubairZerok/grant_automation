"use client";
import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Search, ChevronRight, ChevronLeft, Library, Cpu, Settings, ChevronUp, ChevronDown, ChevronsUpDown, ArrowRight } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, LineChart, Line, Legend, CartesianGrid } from "recharts";
import { api } from "@/lib/api";

const COLORS = ["#4caf6d", "#7ec98f", "#a8d5b5", "#2e7d4f", "#81c995", "#b2dfdb", "#c8e6c9", "#1b5e20", "#388e3c", "#4db6ac"];

export default function MethodsPage() {
  const router = useRouter();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(0);
  const [group, setGroup] = useState("libraries"); // "libraries" | "software" | "methods"
  const [sort, setSort] = useState("count");
  const [dir, setDir] = useState("desc");
  const PAGE_SIZE = 50;

  useEffect(() => {
    setLoading(true);
    api.methods({ group, limit: PAGE_SIZE, offset: page * PAGE_SIZE, search, sort, dir })
      .then(setData)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [group, search, page, sort, dir]);

  // Format yearly usage for LineChart: { year: 2020, Python: 10, R: 20 }
  const yearlyChartData: any[] = [];
  const categoryData = (data?.by_category || []).map((c: any) => ({ 
    name: c.category.replace(/_/g, " "), 
    value: c.count 
  }));
  const topToolNames = new Set<string>();
  if (data?.yearly_usage) {
    const yearMap = new Map<number, any>();
    data.yearly_usage.forEach((row: any) => {
      if (!yearMap.has(row.year)) yearMap.set(row.year, { year: row.year });
      yearMap.get(row.year)[row.name] = row.count;
      topToolNames.add(row.name);
    });
    yearlyChartData.push(...Array.from(yearMap.values()).sort((a, b) => a.year - b.year));
  }

  const totalPages = data?.total_methods ? Math.ceil(data.total_methods / PAGE_SIZE) : 0;

  return (
    <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }}>
      <div style={{ marginBottom: "1.5rem" }}>
        <h1>Analytical Methods & Tools</h1>
        <p style={{ color: "var(--gray)", fontSize: "0.9rem", marginTop: 4 }}>
          Statistical methods, programming languages, and software libraries extracted from BAU research
        </p>
      </div>

      <div className="grid-2" style={{ marginBottom: "1.5rem" }}>
        {/* Top Methods Bar Chart */}
        <motion.div className="glass" style={{ padding: "1.5rem", gridColumn: "span 2" }}
          initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
          <div className="section-header">
            <h3>Most Used Technologies</h3>
          </div>
          {loading && !data?.top_methods ? <div className="skeleton" style={{ height: 300 }} /> : (
            <ResponsiveContainer width="100%" height={200} initialDimension={{ width: 600, height: 260 }}>
              <BarChart layout="vertical" data={categoryData || []} margin={{ top: 0, right: 20, left: 0, bottom: 0 }}>
                <XAxis type="number" hide />
                <YAxis dataKey="name" type="category" interval={0} axisLine={false} tickLine={false} tick={{ fontSize: 11, fill: "var(--gray)" }} width={130} tickFormatter={(val: any) => val.length > 20 ? val.substring(0, 20) + "..." : val} />
                <Tooltip cursor={{ fill: "rgba(0,0,0,0.02)" }} contentStyle={{ borderRadius: 8, border: "none", boxShadow: "var(--shadow-sm)" }} />
                <Bar dataKey="value" fill="var(--green-mid)" radius={[0, 4, 4, 0]} barSize={20} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </motion.div>

        {/* Yearly Trends Line Chart */}
        <motion.div className="glass" style={{ padding: "1.5rem" }}
          initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
          <h3 style={{ marginBottom: "1rem" }}>Usage Trends (Top 5)</h3>
          {loading && yearlyChartData.length === 0 ? <div className="skeleton" style={{ height: 250 }} /> : yearlyChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250} initialDimension={{ width: 600, height: 260 }}>
              <LineChart data={yearlyChartData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(0,0,0,0.05)" />
                <XAxis dataKey="year" tick={{ fontSize: 10, fill: "var(--gray)" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 10, fill: "var(--gray)" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ background: "rgba(255,255,255,0.95)", border: "none", borderRadius: 10, boxShadow: "0 4px 20px rgba(0,0,0,0.08)" }} />
                <Legend iconSize={8} wrapperStyle={{ fontSize: "0.75rem" }} />
                {Array.from(topToolNames).map((name, i) => (
                  <Line key={name} type="monotone" dataKey={name} stroke={COLORS[i % COLORS.length]} strokeWidth={3} dot={false} activeDot={{ r: 6 }} />
                ))}
              </LineChart>
            </ResponsiveContainer>
          ) : (
             <div className="empty-state" style={{ height: 250 }}><p>No trend data available</p></div>
          )}
        </motion.div>
      </div>

      {/* Comprehensive Tables split by Group */}
      <motion.div className="glass" style={{ overflow: "hidden" }}
        initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25 }}>
        
        {/* Table Header & Search bar & Tabs */}
        <div style={{ padding: "1.5rem", borderBottom: "1px solid rgba(0,0,0,0.06)", display: "flex", flexDirection: "column", gap: "1.2rem" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
            <div>
              <h3 style={{ fontSize: "1.1rem", fontWeight: 700, color: "var(--ink)", marginBottom: 2 }}>
                {group === "libraries" ? "Python & R Libraries" : group === "software" ? "Softwares (GIS & others)" : "Analytical Methods & Techniques"}
              </h3>
              <p style={{ fontSize: "0.8rem", color: "var(--gray)" }}>
                {loading ? "Loading..." : `${data?.total_methods?.toLocaleString() || 0} unique items found`}
              </p>
            </div>
            
            <div className="search-bar" style={{ width: 280 }}>
              <Search size={16} color="var(--gray)" />
              <input
                placeholder={
                  group === "libraries" 
                    ? "Search libraries (e.g. pandas, ggplot2)..." 
                    : group === "software" 
                      ? "Search software (e.g. SPSS, ArcGIS)..." 
                      : "Search methods (e.g. ANOVA, regression)..."
                }
                value={search}
                onChange={(e) => { setSearch(e.target.value); setPage(0); }}
              />
            </div>
          </div>

          {/* Premium Tab Bar */}
          <div style={{ display: "flex", gap: "8px" }}>
            {[
              { id: "libraries", label: "Python & R Libraries", icon: <Library size={15} /> },
              { id: "software", label: "Softwares (GIS & others)", icon: <Cpu size={15} /> },
              { id: "methods", label: "Methods & Techniques", icon: <Settings size={15} /> }
            ].map((t) => (
              <button
                key={t.id}
                onClick={() => { setGroup(t.id); setPage(0); setSearch(""); setSort("count"); setDir("desc"); }}
                className={`btn ${group === t.id ? 'btn-green' : 'btn-ghost'}`}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 6,
                  padding: "8px 16px",
                  borderRadius: "8px",
                  fontSize: "0.82rem",
                  fontWeight: 600,
                  transition: "all 0.2s ease"
                }}
              >
                {t.icon}
                {t.label}
              </button>
            ))}
          </div>
        </div>
        
        {/* Table Content */}
        <div className="scroll-x">
          <table className="data-table">
            <thead>
              <tr>
                <th style={{ width: 60 }}>Rank</th>
                <th 
                  style={{ cursor: "pointer", userSelect: "none" }}
                  onClick={() => {
                    if (sort === "name") {
                      setDir(d => d === "asc" ? "desc" : "asc");
                    } else {
                      setSort("name");
                      setDir("asc");
                    }
                    setPage(0);
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    {group === "libraries" 
                      ? "Library Name" 
                      : group === "software" 
                        ? "Software / Platform Name" 
                        : "Method / Technique Name"}
                    <span style={{ color: sort === "name" ? "var(--green-mid)" : "var(--slate)", display: "flex" }}>
                      {sort === "name" ? (dir === "asc" ? <ChevronUp size={14} /> : <ChevronDown size={14} />) : <ChevronsUpDown size={14} style={{ opacity: 0.3 }} />}
                    </span>
                  </div>
                </th>
                <th 
                  style={{ cursor: "pointer", userSelect: "none" }}
                  onClick={() => {
                    if (sort === "category") {
                      setDir(d => d === "asc" ? "desc" : "asc");
                    } else {
                      setSort("category");
                      setDir("asc");
                    }
                    setPage(0);
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    Category
                    <span style={{ color: sort === "category" ? "var(--green-mid)" : "var(--slate)", display: "flex" }}>
                      {sort === "category" ? (dir === "asc" ? <ChevronUp size={14} /> : <ChevronDown size={14} />) : <ChevronsUpDown size={14} style={{ opacity: 0.3 }} />}
                    </span>
                  </div>
                </th>
                <th 
                  style={{ width: 120, cursor: "pointer", userSelect: "none" }}
                  onClick={() => {
                    if (sort === "count") {
                      setDir(d => d === "asc" ? "desc" : "asc");
                    } else {
                      setSort("count");
                      setDir("desc");
                    }
                    setPage(0);
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    Mentions
                    <span style={{ color: sort === "count" ? "var(--green-mid)" : "var(--slate)", display: "flex" }}>
                      {sort === "count" ? (dir === "asc" ? <ChevronUp size={14} /> : <ChevronDown size={14} />) : <ChevronsUpDown size={14} style={{ opacity: 0.3 }} />}
                    </span>
                  </div>
                </th>
                <th style={{ width: 110 }}>Profile</th>
              </tr>
            </thead>
            <tbody>
              {loading && (!data || !data.all_methods) ? (
                Array.from({ length: 15 }).map((_, i) => (
                  <tr key={i}>
                    {Array.from({ length: 5 }).map((_, j) => (
                      <td key={j}><div className="skeleton" style={{ height: 16, borderRadius: 4 }} /></td>
                    ))}
                  </tr>
                ))
              ) : data?.all_methods?.length === 0 ? (
                <tr>
                  <td colSpan={5} style={{ textAlign: "center", padding: "3rem", color: "var(--gray)" }}>
                    No items found matching &quot;{search}&quot;
                  </td>
                </tr>
              ) : (
                data?.all_methods?.map((m: any, i: number) => {
                  const globalRank = page * PAGE_SIZE + i + 1;
                  const slug = m.slug || m.name?.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
                  return (
                    <tr key={i} style={{ cursor: "pointer" }}
                      onClick={() => router.push(`/methods/${slug}`)}
                      onMouseEnter={e => (e.currentTarget as HTMLElement).style.background = "rgba(5,150,105,0.04)"}
                      onMouseLeave={e => (e.currentTarget as HTMLElement).style.background = ""}>
                      <td>
                        <span style={{ fontSize: "0.8rem", color: "var(--gray)", fontWeight: 600 }}>{globalRank}</span>
                      </td>
                      <td style={{ fontWeight: 700, fontSize: "0.88rem", color: "var(--ink)" }}>{m.name}</td>
                      <td>
                        <span className="badge badge-gray" style={{ textTransform: "capitalize", fontSize: "0.72rem" }}>
                          {m.category?.replace(/_/g, " ")}
                        </span>
                      </td>
                      <td>
                        <span className="badge badge-green" style={{ fontSize: "0.75rem" }}>
                          {m.count?.toLocaleString()}
                        </span>
                      </td>
                      <td>
                        <button
                          onClick={e => { e.stopPropagation(); router.push(`/methods/${slug}`); }}
                          style={{
                            display: "inline-flex", alignItems: "center", gap: "4px",
                            padding: "5px 12px", borderRadius: "20px",
                            background: "linear-gradient(135deg, var(--green-light), rgba(16,185,129,0.1))",
                            color: "var(--green-dark)", border: "1px solid rgba(16,185,129,0.25)",
                            fontSize: "0.75rem", fontWeight: 700, cursor: "pointer",
                            transition: "all 0.2s", whiteSpace: "nowrap"
                          }}
                          onMouseEnter={e => { (e.currentTarget).style.background = "var(--green-mid)"; (e.currentTarget).style.color = "white"; }}
                          onMouseLeave={e => { (e.currentTarget).style.background = "linear-gradient(135deg, var(--green-light), rgba(16,185,129,0.1))"; (e.currentTarget).style.color = "var(--green-dark)"; }}
                        >
                          Profile <ArrowRight size={12} />
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {!loading && totalPages > 1 && (
          <div style={{ padding: "1rem 1.5rem", borderTop: "1px solid rgba(0,0,0,0.05)", display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
            <span style={{ fontSize: "0.82rem", color: "var(--gray)" }}>
              Page {page + 1} of {totalPages.toLocaleString()}
            </span>
            <div style={{ display: "flex", gap: 4 }}>
              <button className="btn btn-ghost" style={{ padding: "4px 10px" }} disabled={page === 0} onClick={() => setPage(0)}>First</button>
              <button className="btn btn-ghost" style={{ padding: "4px 10px" }} disabled={page === 0} onClick={() => setPage(p => p - 1)}>
                <ChevronLeft size={16} /> Prev
              </button>
              <button className="btn btn-ghost" style={{ padding: "4px 10px" }} disabled={page >= totalPages - 1} onClick={() => setPage(p => p + 1)}>
                Next <ChevronRight size={16} />
              </button>
            </div>
          </div>
        )}
      </motion.div>
    </motion.div>
  );
}
