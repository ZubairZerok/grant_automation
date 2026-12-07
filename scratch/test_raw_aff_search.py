import requests
import urllib.parse

queries = [
    'raw_affiliation_string:"Bangladesh Rice Research Institute"',
    'raw_affiliation_string:"Sylhet Agricultural University"',
    'raw_affiliation_string:"Bangladesh Institute of Nuclear Agriculture"',
    'raw_affiliation_strings.search:Bangladesh Institute of Nuclear Agriculture',
    'raw_affiliation_strings.search:BINA',
    'raw_affiliation_string:BINA',
]

print("Testing OpenAlex raw affiliation search filters...")
print("-" * 80)
for q in queries:
    escaped_q = urllib.parse.quote(q)
    # Test as a search parameter
    url = f"https://api.openalex.org/works?search={escaped_q}"
    # Test as a filter parameter
    url_filter = f"https://api.openalex.org/works?filter={escaped_q}"
    
    try:
        # 1. Try search param
        resp = requests.get(url, headers={"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}, timeout=15)
        count_search = resp.json().get("meta", {}).get("count", 0) if resp.status_code == 200 else f"Err {resp.status_code}"
        
        # 2. Try filter param
        resp_f = requests.get(url_filter, headers={"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}, timeout=15)
        count_filter = resp_f.json().get("meta", {}).get("count", 0) if resp_f.status_code == 200 else f"Err {resp_f.status_code}"
        
        print(f"Query: {q}")
        print(f"  As search parameter count: {count_search}")
        print(f"  As filter parameter count: {count_filter}")
    except Exception as e:
        print(f"ERROR querying {q}: {e}")
    print()
