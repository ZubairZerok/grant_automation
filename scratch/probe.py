import sqlite3
from pathlib import Path

DB_PATH = Path("database/bau_research.db")
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

def query_one(sql):
    res = conn.execute(sql).fetchone()
    return res[0] if res else None

print("Total authors in 'authors' table:", query_one("SELECT COUNT(*) FROM authors"))
print("Total scholars in 'scholar_stats' table:", query_one("SELECT COUNT(*) FROM scholar_stats"))
print("Authors with is_bau_faculty = 1:", query_one("SELECT COUNT(*) FROM authors WHERE is_bau_faculty = 1"))
print("Authors in author_institutions:", query_one("SELECT COUNT(DISTINCT author_id) FROM author_institutions"))
print("Institutions in 'institutions' table:", query_one("SELECT COUNT(*) FROM institutions"))

# Count under the main query default filter
# Filter in API: (a.is_bau_faculty = 1 OR inst.author_id IS NOT NULL)
# inst_named CTE filters by JOIN institutions i ON i.slug = COALESCE(...)
sql_filtered = """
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
SELECT COUNT(*) FROM scholar_stats ss
JOIN authors a ON ss.author_id = a.id
LEFT JOIN inst_named inst ON inst.author_id = a.id
WHERE (a.is_bau_faculty = 1 OR inst.author_id IS NOT NULL)
"""
print("Scholars matching default filter in main query:", query_one(sql_filtered))

# Let's see if there are any authors in author_institutions whose slug is not in institutions
unmatched_slugs = conn.execute("""
    SELECT DISTINCT institution_slug FROM author_institutions 
    WHERE institution_slug NOT IN (SELECT slug FROM institutions)
""").fetchall()
print("Number of distinct institution slugs in author_institutions not in institutions table:", len(unmatched_slugs))

# Let's count matching using the fast UNION count
bau_q = "SELECT id FROM authors WHERE is_bau_faculty = 1"
inst_q = "SELECT author_id FROM author_institutions ai JOIN institutions i ON i.slug = ai.institution_slug"
union_query = f"SELECT COUNT(*) FROM ({bau_q} UNION {inst_q})"
print("Scholars matching fast UNION count query:", query_one(union_query))

conn.close()
