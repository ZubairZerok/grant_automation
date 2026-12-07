import requests
import urllib.parse

missing = [
    "Kurigram",
    "Wazed",
    "Shariatpur",
    "EXIM",
    "BINA",
    "Nuclear Agriculture",
    "Tea Research",
    "BTRI",
    "Forest Research",
    "BFRI",
    "Bangladesh Institute of Nuclear Agriculture",
    "Bangladesh Tea Research",
    "Bangladesh Forest Research"
]

print("Autocomplete institutions in OpenAlex...")
print("-" * 80)
for name in missing:
    query = urllib.parse.quote(name)
    url = f"https://api.openalex.org/autocomplete/institutions?q={query}"
    try:
        resp = requests.get(url, headers={"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", [])
        print(f"Autocomplete: {name} (found {len(results)})")
        for i, res in enumerate(results[:3]):
            display_name = res.get("display_name")
            inst_id = res.get("id")
            ror = res.get("ror")
            print(f"  Match {i+1}: {display_name} | ID: {inst_id} | ROR: {ror}")
    except Exception as e:
        print(f"ERROR querying {name}: {e}")
    print()
