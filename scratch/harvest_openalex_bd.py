import requests
import json
import sqlite3
import time
import re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys

sys.path.insert(0, ".")
from engine.topics import TOPICS
from engine.institutions import INSTITUTIONS

HEADERS = {"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}
PER_PAGE = 200

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()
existing_pids = set(r[0] for r in cursor.execute("SELECT id FROM papers").fetchall())
inst_slugs = {r[0]: r[1] for r in cursor.execute("SELECT slug, ror FROM institutions").fetchall()}
conn.close()

print(f"Loaded {len(existing_pids)} existing paper IDs from local DB.")

def fetch_topic_works(topic):
    slug = topic["slug"]
    topic_id = topic.get("topic_id", "").split("/")[-1]
    if not topic_id:
        return slug, []
    
    cursor = "*"
    works = []
    while True:
        url = f"https://api.openalex.org/works?filter=institutions.country_code:BD,primary_topic.id:{topic_id}&per_page={PER_PAGE}&cursor={cursor}"
        try:
            r = requests.get(url, headers=HEADERS, timeout=25)
            if r.status_code != 200:
                print(f"[{slug}] Status {r.status_code}")
                break
            data = r.json()
            res = data.get("results", [])
            if not res:
                break
            works.extend(res)
            next_cursor = data.get("meta", {}).get("next_cursor")
            if not next_cursor or next_cursor == cursor:
                break
            cursor = next_cursor
            time.sleep(0.05)
        except Exception as e:
            print(f"[{slug}] Exception: {e}")
            break
            
    return slug, works

print(f"Beginning parallel crawl of {len(TOPICS)} topics for country_code:BD...")
all_crawled_works = {}
all_new_works_by_id = {}

t0 = time.time()
with ThreadPoolExecutor(max_workers=6) as executor:
    futures = {executor.submit(fetch_topic_works, t): t["slug"] for t in TOPICS}
    done_count = 0
    for future in as_completed(futures):
        slug, works = future.result()
        all_crawled_works[slug] = works
        new_for_topic = 0
        for w in works:
            wid = w.get("id")
            if wid and wid not in existing_pids:
                if wid not in all_new_works_by_id:
                    all_new_works_by_id[wid] = (slug, w)
                new_for_topic += 1
        done_count += 1
        if done_count % 25 == 0 or done_count == len(TOPICS):
            print(f"  Progress: {done_count}/{len(TOPICS)} topics done ({time.time() - t0:.1f}s) | Crawled {sum(len(v) for v in all_crawled_works.values())} total | New: {len(all_new_works_by_id)}")

total_crawled = sum(len(v) for v in all_crawled_works.values())
print("\n" + "=" * 60)
print("CRAWL RESULTS SUMMARY:")
print("=" * 60)
print(f"Total topics crawled: {len(all_crawled_works)}")
print(f"Total works fetched across all topics: {total_crawled}")
print(f"Total UNIQUE brand new works to add: {len(all_new_works_by_id)}")
print(f"Existing works in DB: {len(existing_pids)}")
print(f"Projected total works in DB after addition: {len(existing_pids) + len(all_new_works_by_id)}")

# Save the new works to a scratch cache file before doing any DB ingestion
cache_file = Path("scratch/new_bangladesh_works.json")
with open(cache_file, "w", encoding="utf-8") as f:
    json.dump([{"topic_slug": slug, "work": w} for wid, (slug, w) in all_new_works_by_id.items()], f)
print(f"Cached {len(all_new_works_by_id)} new works into {cache_file} ({cache_file.stat().st_size / (1024*1024):.2f} MB)")
