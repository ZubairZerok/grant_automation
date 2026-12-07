import json
from collections import Counter

data = json.load(open('scratch/new_bangladesh_works.json', encoding='utf-8'))
print(f"Total new works in cache: {len(data)}")

inst_counter = Counter()
inst_country_counter = Counter()

for item in data:
    work = item["work"]
    for a in work.get("authorships", []):
        for inst in a.get("institutions", []):
            name = inst.get("display_name")
            country = inst.get("country_code")
            if country == "BD" or name:
                inst_counter[name] += 1
                inst_country_counter[country] += 1

print("\nTop 20 institutions in the new works:")
for name, cnt in inst_counter.most_common(20):
    print(f"  {cnt:>5} | {name}")
