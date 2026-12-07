import requests

url = "https://api.openalex.org/works?filter=institutions.ror:03k5zb271&per-page=20"

response = requests.get(url)

data = response.json()

papers = data["results"]

print("TOTAL PAPERS RETURNED:", len(papers))
print()

for i, paper in enumerate(papers, start=1):
    print(f"{i}. {paper['title']}")