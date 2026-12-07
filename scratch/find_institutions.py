import requests
import urllib.parse

institutes = [
    # Agricultural Universities
    "Bangabandhu Sheikh Mujibur Rahman Agricultural University",
    "Sher-e-Bangla Agricultural University",
    "Sylhet Agricultural University",
    "Chittagong Veterinary and Animal Sciences University",
    "Khulna Agricultural University",
    "Habiganj Agricultural University",
    "International University of Business Agriculture and Technology",
    "Patuakhali Science and Technology University",
    "Kurigram Agricultural University",
    "Dr. M. A. Wazed Mia Agricultural University",
    "Shariatpur Agricultural University",
    "EXIM Bank Agricultural University Bangladesh",

    # Agricultural Research Institutes
    "Bangladesh Agricultural Research Council",
    "Bangladesh Agricultural Research Institute",
    "Bangladesh Rice Research Institute",
    "Bangladesh Jute Research Institute",
    "Bangladesh Institute of Nuclear Agriculture",
    "Bangladesh Wheat and Maize Research Institute",
    "Bangladesh Sugarcrop Research Institute",
    "Soil Resource Development Institute",
    "Bangladesh Livestock Research Institute",
    "Bangladesh Fisheries Research Institute",
    "Bangladesh Tea Research Institute",
    "Bangladesh Forest Research Institute"
]

print("Searching institutions in OpenAlex...")
print("-" * 80)
for name in institutes:
    query = urllib.parse.quote(name)
    url = f"https://api.openalex.org/institutions?search={query}"
    try:
        resp = requests.get(url, headers={"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", [])
        if not results:
            print(f"NOT FOUND: {name}")
            continue
        print(f"Search: {name}")
        for i, res in enumerate(results[:2]):
            display_name = res.get("display_name")
            inst_id = res.get("id")
            ror = res.get("ror")
            country = res.get("country_code")
            print(f"  Match {i+1}: {display_name} | ID: {inst_id} | ROR: {ror} | Country: {country}")
    except Exception as e:
        print(f"ERROR querying {name}: {e}")
    print()
