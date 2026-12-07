import sqlite3
import time
from pathlib import Path

DB_PATH = Path("database/bau_research.db")
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

# 1. Test filtered authors count for stats/global and dashboard
print("--- TESTING GLOBAL STATS / DASHBOARD COUNT QUERY ---")
start = time.time()
total_authors = conn.execute("""
    SELECT COUNT(*) FROM (
        SELECT CAST(id AS TEXT) FROM authors WHERE is_bau_faculty = 1
        UNION
        SELECT author_id FROM author_institutions ai
        JOIN institutions i ON i.slug = ai.institution_slug
    )
""").fetchone()[0]
end = time.time()
print(f"Count query finished in {end - start:.4f} seconds. Result: {total_authors}")

# 2. Test scholars query
print("\n--- TESTING SCHOLARS ENDPOINT QUERY ---")
start = time.time()
rows = conn.execute("""
    SELECT a.id, a.name, a.is_bau_faculty,
           ss.total_papers, ss.total_citations,
           ss.h_index, ss.h_index_5yr, ss.i10_index,
           ss.commercial_impact_score, ss.topic_count,
           ss.first_pub_year, ss.last_pub_year, ss.velocity_score,
           inst.institution_slug, inst.institution_name AS affiliation
    FROM scholar_stats ss
    JOIN authors a ON ss.author_id = a.id
    LEFT JOIN (
        SELECT ii.author_id,
               COALESCE(ii.primary_slug, ii.any_slug) AS institution_slug,
               i.name AS institution_name
        FROM (
            SELECT ai.author_id,
                   MAX(CASE WHEN ai.is_primary = 1 THEN ai.institution_slug END) AS primary_slug,
                   MIN(ai.institution_slug) AS any_slug
            FROM author_institutions ai
            GROUP BY ai.author_id
        ) ii
        JOIN institutions i ON i.slug = COALESCE(ii.primary_slug, ii.any_slug)
    ) inst ON inst.author_id = CAST(a.id AS TEXT)
    WHERE (a.is_bau_faculty = 1 OR inst.author_id IS NOT NULL)
    ORDER BY ss.total_citations DESC
    LIMIT 20 OFFSET 0
""").fetchall()
end = time.time()
print(f"Scholars query finished in {end - start:.4f} seconds. Returned {len(rows)} rows.")

for idx, r in enumerate(rows[:3]):
    print(f"{idx+1}: {r['name']} ({r['affiliation']})")

# 3. Test scholars count query with search
print("\n--- TESTING SCHOLARS COUNT QUERY WITH SEARCH ---")
search = "Mirza"
s = f"%{search}%"
bau_q = "SELECT CAST(id AS TEXT) FROM authors WHERE is_bau_faculty = 1 AND name LIKE ?"
inst_q = "SELECT author_id FROM author_institutions ai JOIN institutions i ON i.slug = ai.institution_slug WHERE (ai.author_id IN (SELECT CAST(id AS TEXT) FROM authors WHERE name LIKE ?) OR i.name LIKE ?)"
union_query = f"SELECT COUNT(*) FROM ({bau_q} UNION {inst_q})"

start = time.time()
total = conn.execute(union_query, (s, s, s)).fetchone()[0]
end = time.time()
print(f"Scholars count query with search '{search}' finished in {end - start:.4f} seconds. Result: {total}")

conn.close()
