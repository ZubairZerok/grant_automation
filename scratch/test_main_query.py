import sqlite3
import time
from pathlib import Path

DB_PATH = Path("database/bau_research.db")
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

inst_cte = """
WITH inst_info AS (
    SELECT ai.author_id,
           MAX(CASE WHEN ai.is_primary = 1 THEN ai.institution_slug END) AS primary_slug,
           MIN(ai.institution_slug) AS any_slug
    FROM author_institutions ai
    GROUP BY ai.author_id
),
inst_named AS (
    SELECT ii.author_id,
           COALESCE(ii.primary_slug, ii.any_slug) AS institution_slug,
           i.name AS institution_name
    FROM inst_info ii
    JOIN institutions i ON i.slug = COALESCE(ii.primary_slug, ii.any_slug)
)
"""

select_cols = """
SELECT a.id, a.name, a.is_bau_faculty,
       ss.total_papers, ss.total_citations,
       ss.h_index, ss.h_index_5yr, ss.i10_index,
       ss.commercial_impact_score, ss.topic_count,
       ss.first_pub_year, ss.last_pub_year, ss.velocity_score,
       inst.institution_slug, inst.institution_name AS affiliation
"""

from_clause = """
FROM scholar_stats ss
JOIN authors a ON ss.author_id = a.id
LEFT JOIN inst_named inst ON inst.author_id = a.id
"""

where_clause = "WHERE (a.is_bau_faculty = 1 OR inst.author_id IS NOT NULL)"

query = f"""
{inst_cte}
{select_cols}
{from_clause}
{where_clause}
ORDER BY ss.total_citations DESC
"""

print("Running main query to fetch all matching rows...")
start = time.time()
rows = conn.execute(query).fetchall()
end = time.time()
print(f"Main query finished in {end - start:.2f} seconds. Returned {len(rows)} rows.")

# Let's see if we can do a much faster query without CTE.
# Instead of CTE, we can join author_institutions directly or use a subquery.
# For example, what if we use an EXISTS subquery?
fast_query = """
SELECT a.id, a.name, a.is_bau_faculty,
       ss.total_papers, ss.total_citations,
       ss.h_index, ss.h_index_5yr, ss.i10_index,
       ss.commercial_impact_score, ss.topic_count,
       ss.first_pub_year, ss.last_pub_year, ss.velocity_score,
       (SELECT ai.institution_slug FROM author_institutions ai 
        JOIN institutions i ON i.slug = ai.institution_slug 
        WHERE ai.author_id = a.id 
        ORDER BY ai.is_primary DESC, ai.institution_slug LIMIT 1) as institution_slug,
       (SELECT i.name FROM author_institutions ai 
        JOIN institutions i ON i.slug = ai.institution_slug 
        WHERE ai.author_id = a.id 
        ORDER BY ai.is_primary DESC, ai.institution_slug LIMIT 1) as affiliation
FROM scholar_stats ss
JOIN authors a ON ss.author_id = a.id
WHERE (a.is_bau_faculty = 1 OR EXISTS (
    SELECT 1 FROM author_institutions ai
    JOIN institutions i ON i.slug = ai.institution_slug
    WHERE ai.author_id = a.id
))
ORDER BY ss.total_citations DESC
"""

print("Running fast query...")
start = time.time()
fast_rows = conn.execute(fast_query).fetchall()
end = time.time()
print(f"Fast query finished in {end - start:.2f} seconds. Returned {len(fast_rows)} rows.")

# Let's compare the IDs returned.
main_ids = {r["id"] for r in rows}
fast_ids = {r["id"] for r in fast_rows}
print("Difference between main query and fast query:", len(main_ids.symmetric_difference(fast_ids)))

conn.close()
