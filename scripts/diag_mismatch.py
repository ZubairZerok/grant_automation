import sqlite3

conn = sqlite3.connect('database/bau_research.db')

# What dashboard shows (global stats)
total_papers = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
total_citations = conn.execute("SELECT SUM(citations) FROM papers").fetchone()[0] or 0
total_authors = conn.execute("SELECT COUNT(*) FROM authors").fetchone()[0]
total_institutions_global = conn.execute("SELECT COUNT(*) FROM institutions").fetchone()[0]

print("=== Dashboard Global Stats ===")
print(f"  total_papers: {total_papers:,}")
print(f"  total_citations: {total_citations:,}")
print(f"  total_authors: {total_authors:,}")
print(f"  total_institutions: {total_institutions_global}")

# What institutions page shows (sum of per-institution)
rows = conn.execute("""
    WITH inst_papers AS (
        SELECT pi.institution_slug, p.id as paper_id, p.citations, p.topic_slug, p.year
        FROM paper_institutions pi
        JOIN papers p ON pi.paper_id = p.id
    ),
    inst_stats AS (
        SELECT institution_slug,
               COUNT(DISTINCT paper_id) as total_papers,
               SUM(citations) as total_citations
        FROM (SELECT DISTINCT institution_slug, paper_id, citations, topic_slug, year FROM inst_papers)
        GROUP BY institution_slug
    )
    SELECT i.slug, i.name, COALESCE(s.total_papers, 0) as total_papers, COALESCE(s.total_citations, 0) as total_citations
    FROM institutions i
    LEFT JOIN inst_stats s ON i.slug = s.institution_slug
    ORDER BY total_papers DESC
    LIMIT 10
""").fetchall()

print("\n=== Institutions Page (top 10) ===")
sum_papers = 0
sum_cites = 0
for r in rows:
    sum_papers += r[2]
    sum_cites += r[3]
    print(f"  {r[1][:45]}: {r[2]:,} papers, {r[3]:,} citations")

print(f"\n  (Sum of top 10: {sum_papers:,} papers, {sum_cites:,} citations)")
print(f"\n  Note: Institutions SUM > global because papers can belong to multiple institutions")

# Check for a paper linked to multiple institutions
overlap = conn.execute("""
    SELECT paper_id, COUNT(*) as inst_count
    FROM paper_institutions
    GROUP BY paper_id
    HAVING inst_count > 1
    LIMIT 5
""").fetchall()
print(f"\n=== Papers with multiple institution links ===")
for r in overlap:
    insts = conn.execute("SELECT institution_slug FROM paper_institutions WHERE paper_id=?", (r[0],)).fetchall()
    print(f"  {r[0][:50]}: {[i[0] for i in insts]}")

conn.close()
