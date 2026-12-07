import sqlite3, time

c = sqlite3.connect('database/bau_research.db')
c.execute('PRAGMA journal_mode=WAL')

print("=== Benchmarking OPTIMIZED scholars query (CTE + GROUP BY) ===")

# The actual query that the API now runs
query_count = """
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
SELECT COUNT(*)
FROM scholar_stats ss
JOIN authors a ON ss.author_id = a.id
LEFT JOIN inst_named inst ON inst.author_id = a.id
WHERE (a.is_bau_faculty = 1 OR inst.author_id IS NOT NULL)
"""

query_data = """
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
SELECT a.id, a.name, a.is_bau_faculty,
       ss.total_papers, ss.total_citations, ss.h_index, ss.velocity_score,
       inst.institution_slug, inst.institution_name AS affiliation
FROM scholar_stats ss
JOIN authors a ON ss.author_id = a.id
LEFT JOIN inst_named inst ON inst.author_id = a.id
WHERE (a.is_bau_faculty = 1 OR inst.author_id IS NOT NULL)
ORDER BY ss.total_citations DESC
LIMIT 200 OFFSET 0
"""

t0 = time.time()
count = c.execute(query_count).fetchone()[0]
t1 = time.time()
print(f'COUNT query: {count} scholars in {t1-t0:.3f}s')

t0 = time.time()
rows = c.execute(query_data).fetchall()
t1 = time.time()
print(f'SELECT query: {len(rows)} rows in {t1-t0:.3f}s')

print(f'\nTop 5 results:')
for r in rows[:5]:
    print(f'  {r[1]} | citations={r[4]} | slug={r[7]} | affil={r[8]}')

c.close()
