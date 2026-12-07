import sqlite3

conn = sqlite3.connect('database/bau_research.db')

print("=" * 60)
print("FINAL VERIFICATION - Dashboard vs Institutions Match")
print("=" * 60)

# Dashboard numbers
total_papers = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
total_citations = conn.execute("SELECT SUM(citations) FROM papers").fetchone()[0] or 0
total_authors = conn.execute("SELECT COUNT(*) FROM authors").fetchone()[0]
total_institutions = conn.execute("SELECT COUNT(*) FROM institutions").fetchone()[0]

print(f"\n[Dashboard - /api/dashboard]")
print(f"  total_papers:      {total_papers:,}")
print(f"  total_citations:   {total_citations:,}")
print(f"  total_authors:     {total_authors:,}")
print(f"  total_institutions:{total_institutions}")

# BAU specific
bau_papers = conn.execute("SELECT COUNT(*) FROM paper_institutions WHERE institution_slug='bau'").fetchone()[0]
bau_cites = conn.execute("""
    SELECT COALESCE(SUM(p.citations), 0) 
    FROM paper_institutions pi 
    JOIN papers p ON pi.paper_id = p.id 
    WHERE pi.institution_slug = 'bau'
""").fetchone()[0]

print(f"\n[BAU Institution]")
print(f"  papers:    {bau_papers:,}")
print(f"  citations: {bau_cites:,}")

# All institutions
print(f"\n[All Institutions - /api/institutions top 5]")
rows = conn.execute("""
    WITH inst_papers AS (
        SELECT pi.institution_slug, p.id as paper_id, p.citations, p.topic_slug, p.year
        FROM paper_institutions pi JOIN papers p ON pi.paper_id = p.id
    ),
    inst_stats AS (
        SELECT institution_slug,
               COUNT(DISTINCT paper_id) as total_papers,
               SUM(citations) as total_citations,
               COUNT(DISTINCT topic_slug) as topic_count,
               SUM(CASE WHEN year >= 2021 THEN 1 ELSE 0 END) as recent_papers,
               SUM(CASE WHEN year >= 2016 AND year < 2021 THEN 1 ELSE 0 END) as prior_papers
        FROM (SELECT DISTINCT institution_slug, paper_id, citations, topic_slug, year FROM inst_papers)
        GROUP BY institution_slug
    )
    SELECT i.slug, i.name, COALESCE(s.total_papers, 0) as total_papers, COALESCE(s.total_citations, 0) as total_citations
    FROM institutions i
    LEFT JOIN inst_stats s ON i.slug = s.institution_slug
    ORDER BY total_papers DESC
    LIMIT 5
""").fetchall()
for r in rows:
    print(f"  {r[1][:45]}: {r[2]:,} papers, {r[3]:,} citations")

# Check paper_institutions
total_links = conn.execute("SELECT COUNT(*) FROM paper_institutions").fetchone()[0]
no_inst = conn.execute("""
    SELECT COUNT(*) FROM papers p
    WHERE NOT EXISTS (SELECT 1 FROM paper_institutions pi WHERE pi.paper_id = p.id)
""").fetchone()[0]
print(f"\n[Linkage Health]")
print(f"  Total paper_institution links: {total_links:,}")
print(f"  Papers with no institution:    {no_inst}")
print(f"\n  NOTE: institutions page 'Total Publications' now shows dashboard total_papers")
print(f"  NOTE: Per-institution papers sum to more due to multi-institution papers")

conn.close()
