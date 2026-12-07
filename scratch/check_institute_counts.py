import requests
import urllib.parse

institutes_ror = [
    ("BSMRAU (Gazipur)", "04tgrx733"),
    ("Sher-e-Bangla Agricultural University", "03ht0cf17"),
    ("Sylhet Agricultural University", "000n1k313"),
    ("Chattogram Vet & Animal Sci Univ (CVASU)", "045v4z873"),
    ("Khulna Agricultural University", "03qq7c889"),
    ("Habiganj Agricultural University", "058e0mz85"),
    ("IUBAT (All works count reference)", "02m32cr13"),
    ("PSTU (All works count reference)", "03m50n726"),
    ("Bangladesh Agricultural Research Council", "05txhmf96"),
    ("Bangladesh Agricultural Research Institute", "01n09m616"),
    ("Bangladesh Rice Research Institute", "01zmzpt10"),
    ("Bangladesh Jute Research Institute", "00prhpp43"),
    ("Bangladesh Wheat and Maize Research Institute", "00bjpkw56"),
    ("Bangladesh Sugarcrop Research Institute", "02n2s1h08"),
    ("Soil Resource Development Institute", "04ydqc741"),
    ("Bangladesh Livestock Research Institute", "00v57z525"),
    ("Bangladesh Fisheries Research Institute", "02dw1n083"),
]

institutes_raw = [
    ("Kurigram Agricultural University", "Kurigram Agricultural University"),
    ("Wazed Mia Agricultural University", "Wazed Mia Agricultural University"),
    ("Shariatpur Agricultural University", "Shariatpur Agricultural University"),
    ("EXIM Bank Agricultural University", "EXIM Bank Agricultural University"),
    ("Bangladesh Institute of Nuclear Agriculture", "Bangladesh Institute of Nuclear Agriculture"),
    ("Bangladesh Tea Research Institute", "Bangladesh Tea Research Institute"),
    ("Bangladesh Forest Research Institute", "Bangladesh Forest Research Institute")
]

print("Checking OpenAlex counts for all target institutions...")
print("-" * 80)

total_all_works = 0

for label, ror in institutes_ror:
    url = f"https://api.openalex.org/works?filter=institutions.ror:{ror}"
    try:
        resp = requests.get(url, headers={"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}, timeout=15)
        if resp.status_code == 200:
            count = resp.json().get("meta", {}).get("count", 0)
            print(f"{label:<45} (ROR: {ror:<10}) : count = {count}")
            # Don't add IUBAT/PSTU full counts to the total since we only want similar topics for them
            if "IUBAT" not in label and "PSTU" not in label:
                total_all_works += count
        else:
            print(f"{label:<45} (ROR: {ror:<10}) : error {resp.status_code}")
    except Exception as e:
        print(f"ERROR querying {label}: {e}")

for label, query in institutes_raw:
    escaped_q = urllib.parse.quote(query)
    url = f"https://api.openalex.org/works?filter=raw_affiliation_strings.search:{escaped_q}"
    try:
        resp = requests.get(url, headers={"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}, timeout=15)
        if resp.status_code == 200:
            count = resp.json().get("meta", {}).get("count", 0)
            print(f"{label:<45} (Raw Affiliation) : count = {count}")
            total_all_works += count
        else:
            print(f"{label:<45} (Raw Affiliation) : error {resp.status_code}")
    except Exception as e:
        print(f"ERROR querying {label}: {e}")

print("-" * 80)
print(f"Total works across all-inclusive institutes: {total_all_works}")
