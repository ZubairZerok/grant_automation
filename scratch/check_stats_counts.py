import sqlite3
from pathlib import Path

DB_PATH = Path("database/bau_research.db")
conn = sqlite3.connect(DB_PATH)

def query_one(sql):
    res = conn.execute(sql).fetchone()
    return res[0] if res else None

print("Total authors in authors:", query_one("SELECT COUNT(*) FROM authors"))
print("Total rows in scholar_stats:", query_one("SELECT COUNT(*) FROM scholar_stats"))
print("Rows in scholar_stats where author_id has is_bau_faculty = 1:", query_one("SELECT COUNT(*) FROM scholar_stats ss JOIN authors a ON ss.author_id = a.id WHERE a.is_bau_faculty = 1"))
print("Rows in scholar_stats matching (a.is_bau_faculty = 1 OR ss.author_id IN (SELECT author_id FROM author_institutions WHERE institution_slug IN (SELECT slug FROM institutions))):", query_one("""
    SELECT COUNT(*) FROM scholar_stats ss 
    JOIN authors a ON ss.author_id = a.id 
    WHERE a.is_bau_faculty = 1 
       OR ss.author_id IN (
           SELECT author_id FROM author_institutions ai 
           JOIN institutions i ON i.slug = ai.institution_slug
       )
"""))

# Let's inspect a few authors in scholar_stats that DO NOT match the filter:
non_matching = conn.execute("""
    SELECT a.id, a.name, ss.total_papers, ss.total_citations FROM scholar_stats ss
    JOIN authors a ON ss.author_id = a.id
    WHERE NOT (
        a.is_bau_faculty = 1 
        OR ss.author_id IN (
            SELECT author_id FROM author_institutions ai 
            JOIN institutions i ON i.slug = ai.institution_slug
        )
    )
    LIMIT 10
""").fetchall()

print("Non-matching authors (potential foreign co-authors) count:", query_one("""
    SELECT COUNT(*) FROM scholar_stats ss
    JOIN authors a ON ss.author_id = a.id
    WHERE NOT (
        a.is_bau_faculty = 1 
        OR ss.author_id IN (
            SELECT author_id FROM author_institutions ai 
            JOIN institutions i ON i.slug = ai.institution_slug
        )
    )
"""))

print("Sample non-matching authors:")
for row in non_matching:
    print(dict(row))

conn.close()
