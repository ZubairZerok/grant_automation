import sqlite3
import json
from pathlib import Path

# Load all analyzed papers from data/intelligence/*.json
topic_analyzed = {}
for f in Path("data/intelligence").glob("*_intelligence.json"):
    try:
        with open(f, "r", encoding="utf-8") as fp:
            data = json.load(fp)
            if isinstance(data, list):
                for p in data:
                    pid = p.get("id")
                    if pid and p.get("summary"):
                        topic_analyzed[pid] = p
    except Exception:
        pass

# Load all analyzed papers from data/intelligence/institutes/*.json
inst_analyzed = {}
for f in Path("data/intelligence/institutes").glob("*_intelligence.json"):
    try:
        with open(f, "r", encoding="utf-8") as fp:
            data = json.load(fp)
            if isinstance(data, list):
                for p in data:
                    pid = p.get("id")
                    if pid and p.get("summary"):
                        inst_analyzed[pid] = p
    except Exception:
        pass

all_json_analyzed = set(topic_analyzed.keys()).union(set(inst_analyzed.keys()))

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

db_analyzed = set(r[0] for r in cursor.execute("SELECT id FROM papers WHERE summary IS NOT NULL AND summary != '' AND summary != '[]'").fetchall())

total_in_db = cursor.execute("SELECT COUNT(*) FROM papers").fetchone()[0]

print(f"Total papers in DB: {total_in_db}")
print(f"Unique papers analyzed in topic JSONs: {len(topic_analyzed)}")
print(f"Unique papers analyzed in institute JSONs: {len(inst_analyzed)}")
print(f"Total unique papers analyzed across ALL JSONs on disk: {len(all_json_analyzed)}")
print(f"Unique papers analyzed in SQLite DB (with non-empty summary): {len(db_analyzed)}")

union_analyzed = db_analyzed.union(all_json_analyzed)
print(f"Combined unique analyzed papers (DB + JSONs): {len(union_analyzed)}")

in_json_missing_from_db = all_json_analyzed - db_analyzed
print(f"Analyzed in JSONs but DB summary is empty: {len(in_json_missing_from_db)}")

conn.close()
