import sqlite3
conn = sqlite3.connect('database/bau_research.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print("Tables:", tables)

# Check authors table schema
print("\n--- authors schema ---")
cur.execute("PRAGMA table_info(authors)")
for row in cur.fetchall():
    print(row)

print("\n--- scholar_stats schema ---")
cur.execute("PRAGMA table_info(scholar_stats)")
for row in cur.fetchall():
    print(row)

print("\n--- institutions schema ---")
cur.execute("PRAGMA table_info(institutions)")
for row in cur.fetchall():
    print(row)

print("\n--- paper_authors count ---")
cur.execute("SELECT COUNT(*) FROM paper_authors")
print(cur.fetchone()[0])

print("\n--- authors count ---")
cur.execute("SELECT COUNT(*) FROM authors")
print(cur.fetchone()[0])

print("\n--- scholars linked to bau ---")
cur.execute("""
SELECT COUNT(DISTINCT pa.author_id) FROM paper_authors pa
JOIN paper_institutions pi ON pa.paper_id = pi.paper_id
WHERE pi.institution_slug = 'bau'
""")
print(cur.fetchone()[0])

print("\n--- Sample authors ---")
cur.execute("SELECT id, name, openalex_id FROM authors LIMIT 5")
for row in cur.fetchall():
    print(row)

conn.close()
