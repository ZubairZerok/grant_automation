import requests
import json
import time
from pathlib import Path
import sys

sys.path.insert(0, ".")
from engine.topics import TOPICS
from engine.institutions import INSTITUTIONS

HEADERS = {"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}

print("=" * 70)
print("1. QUERYING OPENALEX FOR THE 199 TOPICS FROM BANGLADESH")
print("=" * 70)

topic_ids = [t["topic_id"].split("/")[-1] for t in TOPICS if t.get("topic_id")]
# Batches of 25 (to keep URL length safe)
chunk_size = 25
total_primary_topic_works = 0
topic_counts = {}

# Individual counts per topic and batch sums
for i in range(0, len(topic_ids), chunk_size):
    chunk = topic_ids[i:i+chunk_size]
    batch_filter = "|".join(chunk)
    url = f"https://api.openalex.org/works?filter=institutions.country_code:BD,primary_topic.id:{batch_filter}&per_page=1"
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        data = r.json()
        cnt = data.get("meta", {}).get("count", 0)
        total_primary_topic_works += cnt
        print(f"  Batch {i//chunk_size + 1} ({len(chunk)} topics): {cnt} works")
    except Exception as e:
        print(f"  Batch {i//chunk_size + 1} failed: {e}")
    time.sleep(0.3)

print(f"\n>>> Total Bangladesh papers in the 199 topics (primary_topic.id) in OpenAlex: {total_primary_topic_works}")

# Also check topics.id (any topic tag, not just primary topic):
total_any_topic_works = 0
for i in range(0, len(topic_ids), chunk_size):
    chunk = topic_ids[i:i+chunk_size]
    batch_filter = "|".join(chunk)
    url = f"https://api.openalex.org/works?filter=institutions.country_code:BD,topics.id:{batch_filter}&per_page=1"
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        data = r.json()
        cnt = data.get("meta", {}).get("count", 0)
        total_any_topic_works += cnt
    except Exception as e:
        pass
    time.sleep(0.3)

print(f">>> Total Bangladesh papers with ANY of the 199 topics tagged in OpenAlex: {total_any_topic_works}")

print("\n" + "=" * 70)
print("2. QUERYING OPENALEX FOR THE 23 TARGET INSTITUTIONS")
print("=" * 70)
total_inst_works_openalex = 0
for inst in INSTITUTIONS:
    slug = inst["slug"]
    inst_type = inst["type"]
    if inst_type == "ror":
        f = f"institutions.ror:{inst['ror']}"
    else:
        f = f"raw_affiliation_strings.search:{inst['query']}"
    
    url = f"https://api.openalex.org/works?filter={f}&per_page=1"
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        cnt = r.json().get("meta", {}).get("count", 0)
        total_inst_works_openalex += cnt
        print(f"  {slug:<15} ({inst_type}) | OpenAlex count: {cnt:>5} | {inst['name']}")
    except Exception as e:
        print(f"  {slug:<15} failed: {e}")
    time.sleep(0.2)

print(f"\n>>> Total sum of works across 23 institutes (un-deduplicated): {total_inst_works_openalex}")

