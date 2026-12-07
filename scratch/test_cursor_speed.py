import requests
import time

HEADERS = {"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}

url = "https://api.openalex.org/works?filter=institutions.country_code:BD&per_page=200&cursor=*"
t0 = time.time()
r = requests.get(url, headers=HEADERS, timeout=30)
t1 = time.time()
data = r.json()
works = data.get("results", [])
next_cursor = data.get("meta", {}).get("next_cursor")
print(f"Fetched {len(works)} works in {t1 - t0:.2f}s. Next cursor: {next_cursor[:20]}...")
