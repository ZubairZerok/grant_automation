import urllib.request, json
try:
    req = urllib.request.urlopen('http://127.0.0.1:8000/api/scholars?limit=5', timeout=10)
    d = json.loads(req.read())
    total = d["total"]
    print(f'Total from API: {total}')
    for s in d['scholars']:
        name = s["name"]
        slug = s.get("institution_slug")
        affil = str(s.get("affiliation",""))[:40]
        print(f'  {name} | inst_slug={slug} | affil={affil}')
except Exception as e:
    print(f'Error: {e}')
