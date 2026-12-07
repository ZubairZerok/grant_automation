import sqlite3
conn = sqlite3.connect("d:/bau-research-engine/database/bau_research.db")

tables = ["research_idea_mappings", "commercialization_opp_papers", "matrix_columns", "matrix_cells", "projects", "library_papers"]
for t in tables:
    r = conn.execute("SELECT sql FROM sqlite_master WHERE name=?", (t,)).fetchone()
    print(f"=== {t} ===")
    print(r[0] if r else "NOT FOUND")
    print()

# Check FK enforcement
print("=== PRAGMA foreign_keys ===")
print(conn.execute("PRAGMA foreign_keys").fetchone())
print()

# Check duplicate matrix_columns
print("=== matrix_columns duplicates ===")
r = conn.execute("SELECT matrix_id, column_name, COUNT(*) as cnt FROM matrix_columns GROUP BY matrix_id, column_name HAVING cnt > 1 LIMIT 10").fetchall()
print(r if r else "No duplicates found")
print()

# Check orphaned research_idea_mappings
print("=== Orphaned research_idea_mappings ===")
r = conn.execute("SELECT COUNT(*) FROM research_idea_mappings rim WHERE NOT EXISTS (SELECT 1 FROM commercialization_opps co WHERE co.id = rim.opp_id)").fetchone()
print(f"Count: {r[0]}")

conn.close()
