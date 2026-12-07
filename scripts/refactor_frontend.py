import re

with open('app/src/app/business/page.tsx', 'r') as f:
    content = f.read()

# 1. Add sort states and totalPages state
content = content.replace('const [page, setPage] = useState(1);', 'const [page, setPage] = useState(1);\n  const [totalPages, setTotalPages] = useState(1);\n  const [sort, setSort] = useState("relevance");\n  const [dir, setDir] = useState("desc");')

# 2. Add sort/dir to deps and reset on filter change
content = content.replace('setPage(1);\n  }, [feasibility, oppType, impact, topic, yearMin]);', 'setPage(1);\n  }, [feasibility, oppType, impact, topic, yearMin, sort, dir]);')

content = content.replace('offset: String((page - 1) * pageSize)', 'offset: String((page - 1) * pageSize),\n      sort,\n      dir')

content = content.replace('setTotalCount(res.total || 0);', 'setTotalCount(res.total || 0);\n        setTotalPages(res.total_pages || 1);')

# Change append to replace
content = content.replace('setResults(prev => [...prev, ...(res.results || [])]);', 'setResults(res.results || []);\n          window.scrollTo({ top: 0, behavior: "smooth" });')

# 3. Add Sort Dropdown to UI
sort_ui = """
                {/* Sort Filter */}
                <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                  <label style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                    Sort By
                  </label>
                  <select
                    value={sort}
                    onChange={(e) => { setSort(e.target.value); setPage(1); }}
                    style={{
                      width: "100%",
                      padding: "10px 12px",
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--glass-border)",
                      background: "var(--surface)",
                      color: "var(--ink)",
                      fontWeight: 600,
                      fontSize: "0.85rem",
                      outline: "none"
                    }}
                  >
                    <option value="relevance">Relevance</option>
                    <option value="feasibility">Highest Feasibility</option>
                    <option value="impact">Highest Impact</option>
                    <option value="papers">Most Linked Papers</option>
                  </select>
                </div>
"""
content = content.replace('</AnimatePresence>', sort_ui + '\n              </div>\n            </motion.div>\n          )}\n        </AnimatePresence>')
# Wait, I need to place sort_ui inside the grid.
content = content.replace('</select>\n                </div>\n\n              </div>', '</select>\n                </div>\n' + sort_ui + '\n              </div>')


# 4. Display Paper Count on Idea Cards
# Replace the BookOpen line
book_open_repl = """
                  <div style={{ fontSize: "0.8rem", color: "var(--slate)", display: "flex", alignItems: "flex-start", gap: 8, borderTop: "1px solid var(--glass-border)", paddingTop: "1rem" }}>
                    <BookOpen size={16} style={{ flexShrink: 0, marginTop: 2, color: "var(--gray)" }} />
                    <Link href={`/business/${opp.id}`} style={{ textDecoration: "none" }}>
                      <span 
                        style={{ fontStyle: "italic", lineHeight: 1.4, color: "var(--slate)", transition: "color 0.2s" }} 
                        className="hover-green"
                        onMouseEnter={(e) => (e.currentTarget.style.color = "var(--green-mid)")}
                        onMouseLeave={(e) => (e.currentTarget.style.color = "var(--slate)")}
                      >
                        Derived from <strong>{opp.paper_count || 1}</strong> source paper{(opp.paper_count || 1) !== 1 ? 's' : ''} in the research corpus
                      </span>
                    </Link>
                  </div>
"""
content = re.sub(r'<div style={{ fontSize: "0\.8rem", color: "var\(--slate\)", display: "flex", alignItems: "flex-start", gap: 8, borderTop: "1px solid var\(--glass-border\)", paddingTop: "1rem" }}>.*?</div>', book_open_repl, content, flags=re.DOTALL)

# 5. Pagination Footer
pagination = """
        {/* Pagination Footer */}
        {!loading && totalPages > 1 && (
          <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: "0.5rem", marginTop: "2rem" }}>
            <button
              onClick={() => setPage(1)}
              disabled={page === 1}
              className="btn btn-ghost"
            >
              First
            </button>
            <button
              onClick={() => setPage(prev => Math.max(1, prev - 1))}
              disabled={page === 1}
              className="btn btn-ghost"
            >
              Prev
            </button>
            
            <div style={{ display: "flex", gap: "0.25rem", margin: "0 0.5rem" }}>
              {Array.from({ length: Math.min(5, totalPages) }).map((_, i) => {
                let p = page;
                if (page <= 3) p = i + 1;
                else if (page >= totalPages - 2) p = totalPages - 4 + i;
                else p = page - 2 + i;
                
                if (p < 1 || p > totalPages) return null;
                
                return (
                  <button
                    key={p}
                    onClick={() => setPage(p)}
                    className={`btn ${page === p ? "btn-green" : "btn-ghost"}`}
                    style={{ minWidth: "36px", padding: "0.5rem" }}
                  >
                    {p}
                  </button>
                );
              })}
            </div>

            <button
              onClick={() => setPage(prev => Math.min(totalPages, prev + 1))}
              disabled={page === totalPages}
              className="btn btn-ghost"
            >
              Next
            </button>
            <button
              onClick={() => setPage(totalPages)}
              disabled={page === totalPages}
              className="btn btn-ghost"
            >
              Last
            </button>
          </div>
        )}
"""

content = re.sub(r'\{/\* Progressive Loading Button instead of pagination \*/\}.*?\}\)}', pagination, content, flags=re.DOTALL)

with open('app/src/app/business/page.tsx', 'w') as f:
    f.write(content)
print("Frontend updated!")
