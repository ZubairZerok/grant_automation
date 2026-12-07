import sqlite3
import time
from pathlib import Path

DB_PATH = Path("database/bau_research.db")
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

# Direct join query with is_primary = 1 and CAST(a.id AS TEXT)
query = """
SELECT a.id, a.name, a.is_bau_faculty,
       ss.total_papers, ss.total_citations,
       ss.h_index, ss.h_index_5yr, ss.i10_index,
       ss.commercial_impact_score, ss.topic_count,
       ss.first_pub_year, ss.last_pub_year, ss.velocity_score,
       ai.institution_slug, i.name AS affiliation
FROM scholar_stats ss
JOIN authors a ON ss.author_id = a.id
LEFT JOIN author_institutions ai ON ai.author_id = CAST(a.id AS TEXT) AND ai.is_primary = 1
LEFT JOIN institutions i ON i.slug = ai.institution_slug
WHERE (a.is_bau_faculty = 1 OR ai.author_id IS NOT NULL)
ORDER BY ss.total_citations DESC
"""

print("Running direct join query with cast...")
start = time.time()
rows = conn.execute(query).fetchall()
end = time.time()
print(f"Direct join query finished in {end - start:.4f} seconds. Returned {len(rows)} rows.")

if rows:
    print("Sample scholar:")
    print(dict(rows[0]))

conn.close()
