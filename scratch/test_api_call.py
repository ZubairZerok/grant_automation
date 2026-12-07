import urllib.request
import json

try:
    url = "http://127.0.0.1:8000/api/scholars?limit=5"
    print(f"Calling {url}...")
    req = urllib.request.urlopen(url)
    res = json.loads(req.read().decode('utf-8'))
    print("API Response total field:", res.get("total"))
    print("API Response scholars count returned:", len(res.get("scholars", [])))
    for s in res.get("scholars", []):
        print(f"- {s.get('name')} (is_bau_faculty={s.get('is_bau_faculty')}, affiliation={s.get('affiliation')})")
except Exception as e:
    print("Error:", e)
