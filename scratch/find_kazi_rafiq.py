import sqlite3

conn = sqlite3.connect('database/bau_research.db')
c = conn.cursor()

print("Searching for Kazi Rafiq:")
for r in c.execute("SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index FROM authors a LEFT JOIN scholar_stats ss ON a.id = ss.author_id WHERE a.name LIKE '%Kazi%Rafiq%' OR a.name LIKE '%K. R. Islam%'").fetchall():
    print(r)

conn.close()
