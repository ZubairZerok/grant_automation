import json
import requests

all_papers = []

for page in range(1, 4):

    url = (
        "https://api.openalex.org/works"
        "?filter="
        "institutions.ror:03k5zb271,"
        "primary_topic.id:https://openalex.org/T12319"
        f"&per-page=200&page={page}"
    )

    response = requests.get(url)

    data = response.json()

    papers = data["results"]

    print(
        "Page",
        page,
        "returned",
        len(papers),
        "papers"
    )

    all_papers.extend(papers)

print()
print("TOTAL:", len(all_papers))

with open(
    "data/raw/fish_bau_436.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        all_papers,
        f,
        indent=4,
        ensure_ascii=False
    )

print("Saved successfully")