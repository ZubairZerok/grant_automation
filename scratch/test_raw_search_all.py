import requests
import urllib.parse

missing = [
    ("Kurigram Agricultural University", "Kurigram Agricultural University"),
    ("Wazed Mia Agricultural University", "Wazed Mia Agricultural University"),
    ("Shariatpur Agricultural University", "Shariatpur Agricultural University"),
    ("EXIM Bank Agricultural University", "EXIM Bank Agricultural University"),
    ("Bangladesh Institute of Nuclear Agriculture", "Bangladesh Institute of Nuclear Agriculture"),
    ("Bangladesh Tea Research Institute", "Bangladesh Tea Research Institute"),
    ("Bangladesh Forest Research Institute", "Bangladesh Forest Research Institute")
]

print("Testing raw_affiliation_strings.search filter on OpenAlex...")
print("-" * 80)
for label, q in missing:
    escaped_q = urllib.parse.quote(q)
    url = f"https://api.openalex.org/works?filter=raw_affiliation_strings.search:{escaped_q}"
    try:
        resp = requests.get(url, headers={"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}, timeout=15)
        if resp.status_code == 200:
            count = resp.json().get("meta", {}).get("count", 0)
            print(f"{label:<45} : count = {count}")
        else:
            print(f"{label:<45} : error {resp.status_code}")
    except Exception as e:
        print(f"ERROR querying {label}: {e}")
