import json
import urllib.request

req = urllib.request.Request("http://127.0.0.1:8000/api/scholars?institution=bau")
try:
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        found = any(s['name'] == 'Md. Saiful Islam' for s in data['scholars'])
        print(f"Total BAU Scholars: {data['total']}")
        print(f"Is Md. Saiful Islam in BAU results? {found}")
except Exception as e:
    print(f"Error: {e}")
