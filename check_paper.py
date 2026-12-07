import sqlite3
conn = sqlite3.connect('database/bau_research.db')
print(conn.execute("SELECT id, research_gaps FROM papers WHERE id='https://openalex.org/W2048736863'").fetchone())
