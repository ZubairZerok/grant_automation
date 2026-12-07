import json
with open('data/processed/animal_disease_management_and_processed.json', encoding='utf-8') as f:
    data = json.load(f)
for i, p in enumerate(data):
    if p.get('title') is None:
        print(f"Paper {i} has title=None: id={p.get('id')}")
