import sqlite3
import time
from pathlib import Path

DB_PATH = Path("database/bau_research.db")
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

# Optimize the query using EXISTS and subqueries instead of a CTE.
# Also use an index-friendly look up.
query = """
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

print("Running EXISTS-based query...")
start = time.time()
rows = conn.execute(query).fetchall()
end = time.time()
print(f"EXISTS query finished in {end - start:.4f} seconds. Returned {len(rows)} rows.")

if rows:
    print("Sample scholar:")
    print(dict(rows[0]))

conn.close()
