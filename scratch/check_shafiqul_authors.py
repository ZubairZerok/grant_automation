import sqlite3

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

print("Authors matching Shafiqul Islam:")
rows = c.execute("""
    SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index
    FROM authors a
    JOIN scholar_stats ss ON a.id = ss.author_id
    WHERE a.name LIKE '%Shafiqul Islam%'
    ORDER BY ss.total_citations DESC
""").fetchall()

for r in rows:
    aid = r[0]
    papers = c.execute("""
        SELECT p.title, p.journal, p.year FROM papers p
        JOIN paper_authors pa ON p.id = pa.paper_id
        WHERE pa.author_id = ?
        LIMIT 2
    """, (aid,)).fetchall()
    print(f"ID {aid}: {r[1]} ({r[2]} papers, {r[3]} cit, h={r[4]})")
    for p in papers:
        print(f"   - {p[0][:70]} | {p[1]}")

conn.close()
