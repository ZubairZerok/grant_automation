import urllib.request
import json

url = "http://127.0.0.1:8000/api/business?limit=50&offset=0"
with urllib.request.urlopen(url) as response:
    data = json.loads(response.read().decode())
    print("STATUS: OK")
    print(f"Total opportunities: {data['total']}")
    print(f"Total pages: {data['total_pages']}")
    print(f"Current page: {data['current_page']}")
    print(f"Results returned in page 1: {len(data['results'])}")
