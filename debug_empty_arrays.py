import sqlite3
conn = sqlite3.connect('database/bau_research.db')
c1 = conn.execute("SELECT COUNT(*) FROM papers WHERE research_gaps = '[]'").fetchone()[0]
c2 = conn.execute("SELECT COUNT(*) FROM papers WHERE research_gaps IS NULL").fetchone()[0]
print(f"Empty array: {c1}")
print(f"NULL: {c2}")
