import re

with open('app/src/app/business/[slug]/page.tsx', 'r') as f:
    content = f.read()

repl = '''
      {/* Source Papers Section */}
      <div className="glass" style={{ padding: "2rem", marginBottom: "3rem" }}>
        <h3 style={{ fontSize: "1.4rem", fontWeight: 800, color: "var(--ink)", marginBottom: "1.5rem", display: "flex", alignItems: "center", gap: 8 }}>
          <BookOpen size={24} color="var(--green-mid)" /> Source Documents
        </h3>
        <p style={{ color: "var(--slate)", marginBottom: "1rem" }}>This business idea was synthesized from {data.papers?.length || 0} foundational research paper{(data.papers?.length !== 1) ? 's' : ''}:</p>
        
        <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          {data.papers?.map((p: any, idx: number) => (
            <div key={idx} style={{ padding: "1.5rem", borderRadius: "var(--radius)", background: "var(--bg)", border: "1px solid var(--glass-border)" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "0.5rem" }}>
                <Link href={`/papers/${encodeURIComponent(p.paper_id)}`} style={{ textDecoration: "none" }}>
                  <h4 className="hover-green" style={{ fontSize: "1.1rem", fontWeight: 700, color: "var(--ink)", lineHeight: 1.4, transition: "color 0.2s" }} dangerouslySetInnerHTML={{ __html: p.paper_title }} />
                </Link>
                <div className="badge badge-gray" style={{ flexShrink: 0, padding: "4px 8px" }}>{p.paper_year}</div>
              </div>
              
              <div style={{ display: "flex", gap: "1rem", color: "var(--gray)", fontSize: "0.85rem", marginBottom: "1rem", flexWrap: "wrap" }}>
                {p.topic_name && <span><strong style={{ color: "var(--slate)" }}>Domain:</strong> {p.topic_name}</span>}
                {p.paper_journal && <span><strong style={{ color: "var(--slate)" }}>Journal:</strong> {p.paper_journal}</span>}
                <span><strong style={{ color: "var(--slate)" }}>Citations:</strong> {p.paper_citations}</span>
              </div>
              
              <p style={{ fontSize: "0.9rem", color: "var(--slate)", lineHeight: 1.6, display: "-webkit-box", WebkitLineClamp: 3, WebkitBoxOrient: "vertical", overflow: "hidden" }} dangerouslySetInnerHTML={{ __html: p.paper_summary }} />
            </div>
          ))}
        </div>
      </div>
'''

content = re.sub(r'\{/\* Paper Foundation \*/\}.*?\{/\* Related Opportunities \*/\}', repl + '\n\n      {/* Related Opportunities */}', content, flags=re.DOTALL)

with open('app/src/app/business/[slug]/page.tsx', 'w') as f:
    f.write(content)
print("Detail page updated")
