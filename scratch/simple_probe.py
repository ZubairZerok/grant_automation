import sqlite3
from pathlib import Path

DB_PATH = Path("database/bau_research.db")
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

def query_one(sql):
    res = conn.execute(sql).fetchone()
    return res[0] if res else None

try:
    print("Total authors:", query_one("SELECT COUNT(*) FROM authors"))
    print("is_bau_faculty = 1:", query_one("SELECT COUNT(*) FROM authors WHERE is_bau_faculty = 1"))
    print("Distinct author_id in author_institutions:", query_one("SELECT COUNT(DISTINCT author_id) FROM author_institutions"))
    print("Total institutions:", query_one("SELECT COUNT(*) FROM institutions"))
except Exception as e:
    print("Error:", e)
finally:
    conn.close()
print("Done!")
