import requests

url = "https://api.openalex.org/works?filter=institutions.country_code:BD,primary_topic.id:T11068&per_page=200"
headers = {"User-Agent": "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"}
r = requests.get(url, headers=headers)
print("Without cursor:", r.status_code)
if r.status_code == 200:
    print("Count:", r.json().get("meta", {}).get("count"))
    next_cursor = r.json().get("meta", {}).get("next_cursor")
    print("Next cursor:", next_cursor)
    if next_cursor:
        r2 = requests.get(f"{url}&cursor={next_cursor}", headers=headers)
        print("With cursor:", r2.status_code, r2.text[:200])
else:
    print(r.text[:200])
