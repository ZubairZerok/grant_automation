import sqlite3
conn = sqlite3.connect('database/bau_research.db')
print(conn.execute("SELECT id, title, research_gaps FROM papers WHERE research_gaps IS NULL OR research_gaps = '[]' LIMIT 5").fetchall())
