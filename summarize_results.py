import json

with open('search_results.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for key, results in data.items():
    print(f"--- {key} ({len(results)} matches) ---")
    for r in results[:5]:  # print first 5
        print(f"  - {r['title']} ({r['year']})")
