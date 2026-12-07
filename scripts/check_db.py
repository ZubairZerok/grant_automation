import sqlite3
conn = sqlite3.connect('database/bau_research.db')
c = conn.cursor()
print('Authors:', c.execute('SELECT COUNT(*) FROM authors').fetchone()[0])
print('Scholars w/stats:', c.execute('SELECT COUNT(*) FROM scholar_stats').fetchone()[0])
rows = c.execute('SELECT a.id, a.name, ss.total_citations, ss.total_papers FROM authors a JOIN scholar_stats ss ON a.id=ss.author_id ORDER BY ss.total_citations DESC LIMIT 15').fetchall()
for r in rows:
    print(r)
tables = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print('Tables:', tables)
conn.close()
