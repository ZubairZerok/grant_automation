import re
with open('app/src/app/funding/page.tsx', 'r', encoding='utf-8') as f:
    code = f.read()

table_start = '<div className="scroll-x">'
table_end = '        </div>\n      </motion.div>'

pattern = re.compile(re.escape(table_start) + r'.*?' + r'\s*</motion\.div>', re.DOTALL)

grid_new = '''<div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: "1rem" }}>
          {loading ? (
            Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="skeleton" style={{ height: 110, borderRadius: 12 }} />
            ))
          ) : (data?.funders?.length === 0) ? (
            <div style={{ gridColumn: "1 / -1", textAlign: "center", padding: "3rem", color: "var(--gray)", background: "rgba(0,0,0,0.01)", borderRadius: 12 }}>
              No funders found matching "{search}"
            </div>
          ) : (
            (data?.funders || []).map((f: any, i: number) => (
              <motion.div
                key={i}
                className="glass paper-card"
                style={{ padding: "1.2rem", display: "flex", flexDirection: "column", gap: 10, cursor: "pointer", position: "relative", overflow: "hidden" }}
                whileHover={{ y: -3, boxShadow: "var(--shadow-md)" }}
              >
                <div style={{
                  position: "absolute", top: -10, right: -10, 
                  fontSize: "4rem", fontWeight: 900, color: "var(--green-mid)", opacity: 0.05,
                  pointerEvents: "none", userSelect: "none"
                }}>
                  {i + 1}
                </div>
                
                <div style={{ display: "flex", alignItems: "flex-start", gap: 10 }}>
                  <div style={{
                    width: 32, height: 32, borderRadius: 8, flexShrink: 0,
                    background: i < 3 ? "var(--green-dark)" : "var(--green-light)",
                    display: "flex", alignItems: "center", justifyContent: "center",
                    color: i < 3 ? "white" : "var(--green-dark)", fontWeight: 800, fontSize: "0.8rem"
                  }}>
                    {i + 1}
                  </div>
                  <div style={{ fontWeight: 700, fontSize: "0.95rem", color: "var(--ink)", lineHeight: 1.25, paddingRight: 20 }}>
                    {f.funder_name}
                  </div>
                </div>

                <div style={{ marginTop: "auto", paddingTop: "0.5rem", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, flex: 1 }}>
                    <div className="progress-bar" style={{ flex: 1, maxWidth: 120, height: 6 }}>
                      <div className="progress-fill" style={{ width: `${Math.min((f.paper_count / (data?.top_funders_chart?.[0]?.count || 1)) * 100, 100)}%` }} />
                    </div>
                  </div>
                  <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
                    <FileText size={14} color="var(--gray-mid)" />
                    <span style={{ fontSize: "0.8rem", fontWeight: 700, color: "var(--gray-dark)" }}>{f.paper_count}</span>
                  </div>
                </div>
              </motion.div>
            ))
          )}
        </div>
      </motion.div>'''

if table_start in code:
    code = pattern.sub(grid_new, code)
    with open('app/src/app/funding/page.tsx', 'w', encoding='utf-8') as f:
        f.write(code)
    print('Updated funding page')
else:
    print('Could not find table block')
