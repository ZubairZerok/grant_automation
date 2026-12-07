import sqlite3
conn = sqlite3.connect('database/bau_research.db')
total = conn.execute('SELECT COUNT(*) FROM papers').fetchone()[0]
enriched = conn.execute("SELECT COUNT(*) FROM papers WHERE research_gaps IS NOT NULL AND research_gaps != '[]'").fetchone()[0]
blank = conn.execute("SELECT COUNT(*) FROM papers WHERE research_gaps IS NULL OR research_gaps = '[]'").fetchone()[0]

print(f"Total Papers: {total}")
print(f"Enriched Papers: {enriched}")
print(f"Blank Papers: {blank}")
