import requests
import json
import time
from pathlib import Path
import sys

# Add project root to sys.path
sys.path.insert(0, ".")
from engine.topics import TOPICS
from engine.institutions import INSTITUTIONS

HEADERS = {"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}

print(f"Total topics in registry: {len(TOPICS)}")
topic_ids = [t["topic_id"].split("/")[-1] for t in TOPICS if t.get("topic_id")]
print(f"Total valid topic IDs: {len(topic_ids)}")

# Test OpenAlex count for country_code:BD in general
r = requests.get("https://api.openalex.org/works?filter=institutions.country_code:BD&per_page=1", headers=HEADERS)
data = r.json()
total_bd_works = data.get("meta", {}).get("count", 0)
print(f"Total works in OpenAlex from Bangladesh (institutions.country_code:BD): {total_bd_works}")

# Let's check count for institutions.country_code:BD across the topics!
# OpenAlex filter can take pipe-separated topic IDs, up to ~50 or so per request, OR we can query them or sample them.
# Can we filter by primary_topic.id:T10450|T10506... ?
# Let's test a batch filter
test_batch = "|".join(topic_ids[:25])
r2 = requests.get(f"https://api.openalex.org/works?filter=institutions.country_code:BD,primary_topic.id:{test_batch}&per_page=1", headers=HEADERS)
print(f"Sample 25 topics count with country_code:BD: {r2.json().get('meta', {}).get('count')}")

