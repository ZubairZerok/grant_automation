import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

# Find animal nutritionists
q = """
SELECT a.name, a.id, sp.affiliation, ss.total_papers, ss.total_citations, ss.h_index
FROM authors a
JOIN scholar_stats ss ON a.id = ss.author_id
LEFT JOIN scholar_profiles sp ON a.id = sp.author_id
JOIN paper_authors pa ON a.id = pa.author_id
JOIN papers p ON pa.paper_id = p.id
WHERE (p.title LIKE '%animal nutrition%' OR p.title LIKE '%poultry nutrition%' OR p.title LIKE '%livestock nutrition%' OR p.title LIKE '%feed%' OR p.title LIKE '%diet%')
GROUP BY a.id
ORDER BY ss.total_citations DESC
LIMIT 10
"""
nutritionists = [dict(r) for r in conn.execute(q).fetchall()]
print("Animal Nutritionists:", json.dumps(nutritionists, indent=2))
