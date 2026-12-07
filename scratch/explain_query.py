import sqlite3
from pathlib import Path

DB_PATH = Path("database/bau_research.db")
conn = sqlite3.connect(DB_PATH)

def explain(title, query):
    print(f"=== {title} ===")
    cursor = conn.execute(f"EXPLAIN QUERY PLAN {query}")
    for row in cursor.fetchall():
        print(row[3])
    print()

subquery_cte = """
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
LIMIT 5
"""

try:
    explain("Subquery CTE with CAST(a.id AS TEXT) and LIMIT 5", subquery_cte)
except Exception as e:
    print("Error:", e)
finally:
    conn.close()
