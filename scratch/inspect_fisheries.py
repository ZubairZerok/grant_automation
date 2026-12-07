import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("--- RESEARCH DOMAINS ---")
for r in cur.execute("SELECT * FROM research_domains").fetchall():
    print(dict(r))

print("\n--- RESEARCH PRODUCTS ---")
for r in cur.execute("SELECT * FROM research_products").fetchall():
    print(dict(r))

print("\n--- TOPICS related to Fish / Aquaculture / Marine / Water / Fisheries ---")
for r in cur.execute("SELECT * FROM topics WHERE name LIKE '%fish%' OR name LIKE '%aqua%' OR name LIKE '%marine%' OR slug LIKE '%fish%' OR slug LIKE '%aqua%'").fetchall():
    print(dict(r))

print("\n--- COMMERCIALIZATION OPPS related to Fisheries / Aquaculture count ---")
count = cur.execute("""
    SELECT count(*) FROM commercialization_opps co
    JOIN papers p ON co.paper_id = p.id
    WHERE p.title LIKE '%fish%' OR p.title LIKE '%aqua%' OR p.summary LIKE '%fish%' OR p.summary LIKE '%aqua%'
       OR co.idea LIKE '%fish%' OR co.idea LIKE '%aqua%' OR co.idea LIKE '%shrimp%' OR co.idea LIKE '%tilapia%'
""").fetchone()[0]
print(f"Total fisheries-related commercialization opportunities found: {count}")

conn.close()
