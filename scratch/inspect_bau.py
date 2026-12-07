import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# How many in bau_faculty table?
print("bau_faculty count:", cur.execute("SELECT COUNT(*) FROM bau_faculty").fetchone()[0])

# Schema of bau_faculty
print("\n--- bau_faculty schema ---")
cur.execute("PRAGMA table_info(bau_faculty)")
for row in cur.fetchall():
    print(row)

# Sample rows
print("\n--- Sample bau_faculty rows ---")
cur.execute("SELECT * FROM bau_faculty LIMIT 5")
for row in cur.fetchall():
    print(dict(row))

# How many authors are tagged is_bau_faculty?
print("\nbau_faculty authors:", cur.execute("SELECT COUNT(*) FROM authors WHERE is_bau_faculty=1").fetchone()[0])

# How many in scholar_stats?
print("scholar_stats count:", cur.execute("SELECT COUNT(*) FROM scholar_stats").fetchone()[0])

# Top 5 BAU faculty by papers
print("\n--- Top 5 BAU faculty scholars ---")
cur.execute("""
    SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index
    FROM authors a
    JOIN scholar_stats ss ON a.id = ss.author_id
    WHERE a.is_bau_faculty = 1
    ORDER BY ss.total_papers DESC LIMIT 5
""")
for row in cur.fetchall():
    print(dict(row))

# Scholar_profiles with actual photo URLs (not null)
print("\n--- scholar_profiles sample ---")
cur.execute("PRAGMA table_info(scholar_profiles)")
for row in cur.fetchall():
    print(row)

print("\nscholar_profiles count:", cur.execute("SELECT COUNT(*) FROM scholar_profiles").fetchone()[0])
print("with photo URL:", cur.execute("SELECT COUNT(*) FROM scholar_profiles WHERE profile_img_url IS NOT NULL").fetchone()[0])

conn.close()
