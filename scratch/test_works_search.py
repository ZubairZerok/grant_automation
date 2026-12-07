import requests
import urllib.parse

queries = [
    "Kurigram Agricultural University",
    "Wazed Mia Agricultural University",
    "Shariatpur Agricultural University",
    "EXIM Bank Agricultural University",
    "Bangladesh Institute of Nuclear Agriculture",
    "Bangladesh Tea Research Institute",
    "Bangladesh Forest Research Institute"
]

print("Searching works with ?q= on OpenAlex...")
print("-" * 80)
for q in queries:
    escaped_q = urllib.parse.quote(q)
    url = f"https://api.openalex.org/works?q={escaped_q}"
    try:
        resp = requests.get(url, headers={"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        count = data.get("meta", {}).get("count", 0)
        print(f"Query: {q} -> count: {count}")
        results = data.get("results", [])
        if count > 0:
            for idx, paper in enumerate(results[:3]):
                print(f"  Paper {idx+1}: {paper.get('title')}")
                for auth in paper.get('authorships', []):
                    # Check if the query is in the raw affiliation string
                    raw_affs = auth.get('raw_affiliation_strings', [])
                    matched = False
                    for aff in raw_affs:
                        if any(word.lower() in aff.lower() for word in q.split()):
                            print(f"    Raw Affiliation: {aff}")
                            matched = True
                    if matched:
                        for inst in auth.get('institutions', []):
                            print(f"      Mapped Institution: {inst.get('display_name')} | ID: {inst.get('id')} | ROR: {inst.get('ror')}")
    except Exception as e:
        print(f"ERROR querying {q}: {e}")
    print()
