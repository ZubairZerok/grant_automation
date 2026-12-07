import sqlite3
conn = sqlite3.connect('database/bau_research.db')
rows = conn.execute("SELECT id, title FROM papers WHERE title LIKE '%<%'").fetchall()
for r in rows:
    print(r)
conn.close()
