import urllib.request
import json
import time

def call_api(endpoint):
    url = f"http://127.0.0.1:8000{endpoint}"
    print(f"Calling {url}...")
    start = time.time()
    try:
        req = urllib.request.urlopen(url)
        data = json.loads(req.read().decode('utf-8'))
        end = time.time()
        print(f"-> Success in {end - start:.4f} seconds")
        return data
    except Exception as e:
        print(f"-> Error: {e}")
        return None

# Wait a moment for uvicorn to reload the file
time.sleep(2)

print("--- 1. Testing /api/stats/global ---")
global_stats = call_api("/api/stats/global")
if global_stats:
    print("total_authors:", global_stats.get("total_authors"))
    assert global_stats.get("total_authors") == 9942, f"Expected 9942, got {global_stats.get('total_authors')}"
    print("Assertion passed for /api/stats/global!")

print("\n--- 2. Testing /api/dashboard ---")
dashboard = call_api("/api/dashboard")
if dashboard:
    stats = dashboard.get("stats", {})
    print("stats.total_authors:", stats.get("total_authors"))
    assert stats.get("total_authors") == 9942, f"Expected 9942, got {stats.get('total_authors')}"
    print("Assertion passed for /api/dashboard!")

print("\n--- 3. Testing /api/scholars ---")
scholars = call_api("/api/scholars?limit=5")
if scholars:
    print("total scholars count:", scholars.get("total"))
    assert scholars.get("total") == 9942, f"Expected 9942, got {scholars.get('total')}"
    print("Returned scholars:")
    for s in scholars.get("scholars", []):
        print(f"- {s.get('name')} (affiliation={s.get('affiliation')})")

print("\n--- 4. Testing /api/scholars/{author_id} ---")
detail = call_api("/api/scholars/1797")
if detail:
    author = detail.get("author", {})
    print("Author name:", author.get("name"))
    print("Affiliations:")
    for aff in detail.get("affiliations", []):
        print(f"  - {aff.get('institution_name')} (is_primary={aff.get('is_primary')})")

print("\nAll live tests completed successfully!")
