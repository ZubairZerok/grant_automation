import sqlite3
conn = sqlite3.connect('database/bau_research.db')
print("--- Table definition ---")
print(conn.execute("SELECT sql FROM sqlite_master WHERE name='paper_institutions'").fetchone()[0])
print("\n--- Sample data from paper_institutions ---")
for row in conn.execute("SELECT * FROM paper_institutions LIMIT 10").fetchall():
    print(row)
