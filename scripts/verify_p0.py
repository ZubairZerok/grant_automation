import sqlite3

conn = sqlite3.connect('database/bau_research.db')

# Test 1: Institution stats
print('=== Institution Stats (sample) ===')
rows = conn.execute("""
    SELECT i.slug, i.name, COUNT(DISTINCT pi.paper_id) as total_papers, COALESCE(SUM(p.citations),0) as total_cites
    FROM institutions i
    LEFT JOIN paper_institutions pi ON i.slug = pi.institution_slug
    LEFT JOIN papers p ON pi.paper_id = p.id
    GROUP BY i.slug
    ORDER BY total_papers DESC
    LIMIT 10
""").fetchall()
for r in rows:
    print(f'  {r[1][:40]}: {r[2]} papers, {r[3]:,} citations')

print()
print('=== Scholar velocity (top 5) ===')
rows = conn.execute("""
    SELECT a.name, ss.velocity_score, ss.h_index, ss.h_index_5yr, ss.i10_index
    FROM scholar_stats ss
    JOIN authors a ON ss.author_id = a.id
    ORDER BY ss.velocity_score DESC
    LIMIT 5
""").fetchall()
for r in rows:
    print(f'  {r[0][:40]}: vel={r[1]}, h={r[2]}, h5yr={r[3]}, i10={r[4]}')

print()
print('=== HTML title check ===')
row = conn.execute("SELECT COUNT(*) FROM papers WHERE title LIKE '%<%'").fetchone()
print(f'  Titles still containing html tags: {row[0]}')

print()
print('=== paper_institutions total ===')
row = conn.execute("SELECT COUNT(*) FROM paper_institutions").fetchone()
print(f'  Total rows: {row[0]}')

conn.close()
