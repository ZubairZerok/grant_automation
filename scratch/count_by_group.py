import requests
import sqlite3
import json
import time
from pathlib import Path
import sys

sys.path.insert(0, ".")
from engine.topics import TOPICS

HEADERS = {"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}

conn = sqlite3.connect('database/bau_research.db')
db_paper_ids = set(r[0] for r in conn.execute("SELECT id FROM papers").fetchall())
conn.close()

print(f"Total papers in local DB: {len(db_paper_ids)}")

topic_map = {t["topic_id"].split("/")[-1]: t for t in TOPICS if t.get("topic_id")}
topic_ids = list(topic_map.keys())

# We can query topic by topic or in batches of 25
# Let's count per group code
groups = {}
for t in TOPICS:
    grp = t.get("group", "unknown")
    groups.setdefault(grp, []).append(t)

print("\nCounting OpenAlex works per topic group for institutions.country_code:BD...")
for grp, tlist in sorted(groups.items()):
    tids = [t["topic_id"].split("/")[-1] for t in tlist if t.get("topic_id")]
    if not tids:
        continue
    # Batch query
    batch_filter = "|".join(tids[:25]) # OpenAlex supports up to ~25-50 pipe-separated
    url = f"https://api.openalex.org/works?filter=institutions.country_code:BD,primary_topic.id:{batch_filter}&per_page=1"
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        cnt = r.json().get("meta", {}).get("count", 0)
        print(f"  Group {grp:<6} ({len(tlist):>2} topics): {cnt:>6} papers in OpenAlex")
    except Exception as e:
        print(f"  Group {grp} error: {e}")
    time.sleep(0.2)
