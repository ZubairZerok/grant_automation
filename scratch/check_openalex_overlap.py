import requests
import json
import sqlite3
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

# Let's sample a few topics and see how many are new vs already in DB
topic_ids = [t["topic_id"].split("/")[-1] for t in TOPICS if t.get("topic_id")]

new_ids_sample = []
existing_ids_sample = []

# Fetch 1 page of 200 works from Bangladesh for the top 5 agricultural topics
sample_topics = "|".join(topic_ids[:5])
url = f"https://api.openalex.org/works?filter=institutions.country_code:BD,primary_topic.id:{sample_topics}&per_page=200"
r = requests.get(url, headers=HEADERS)
works = r.json().get("results", [])

for w in works:
    wid = w.get("id")
    if wid in db_paper_ids:
        existing_ids_sample.append(wid)
    else:
        new_ids_sample.append(w)

print(f"Sample of 200 works from first 5 topics:")
print(f"  Already in DB: {len(existing_ids_sample)}")
print(f"  Brand new (not in DB): {len(new_ids_sample)}")

if new_ids_sample:
    sample_work = new_ids_sample[0]
    print(f"\nSample new paper:")
    print(f"  ID: {sample_work.get('id')}")
    print(f"  Title: {sample_work.get('title')}")
    print(f"  Year: {sample_work.get('publication_year')}")
    print(f"  Institutions: {[inst.get('display_name') for a in sample_work.get('authorships', []) for inst in a.get('institutions', [])]}")
    print(f"  Primary Topic: {sample_work.get('primary_topic', {}).get('display_name')}")
