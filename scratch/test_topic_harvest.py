import requests
import json
import sqlite3
import time
from pathlib import Path
import sys

sys.path.insert(0, ".")
from engine.topics import TOPICS

HEADERS = {"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}

# Pick a small topic
topic = [t for t in TOPICS if t["slug"] == "sesame_and_sesamin_research"][0]
slug = topic["slug"]
topic_id = topic["topic_id"].split("/")[-1]

print(f"Testing harvest for topic: {slug} (ID: {topic_id})")

cursor = "*"
works = []
while True:
    url = f"https://api.openalex.org/works?filter=institutions.country_code:BD,primary_topic.id:{topic_id}&per_page=200&cursor={cursor}"
    r = requests.get(url, headers=HEADERS, timeout=20)
    data = r.json()
    res = data.get("results", [])
    if not res:
        break
    works.extend(res)
    next_cursor = data.get("meta", {}).get("next_cursor")
    if not next_cursor or next_cursor == cursor:
        break
    cursor = next_cursor
    time.sleep(0.1)

print(f"Total OpenAlex works from Bangladesh for {slug}: {len(works)}")

conn = sqlite3.connect('database/bau_research.db')
c = conn.cursor()
existing_count = c.execute("SELECT COUNT(*) FROM papers WHERE topic_slug=?", (slug,)).fetchone()[0]
print(f"Existing in DB for {slug}: {existing_count}")

# Check how many of the OpenAlex works are new
existing_ids = set(r[0] for r in c.execute("SELECT id FROM papers").fetchall())
new_works = [w for w in works if w.get("id") not in existing_ids]
print(f"New works to add: {len(new_works)}")

conn.close()
