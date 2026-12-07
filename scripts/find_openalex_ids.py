"""Find OpenAlex topic IDs for Agricultural Systems and Fertilization"""
import requests, sys
sys.stdout.reconfigure(encoding='utf-8')

searches = [
    ('Agricultural Systems Practices', 'agri_systems'),
    ('Crop Systems Farming Practices', 'agri_systems2'),
    ('Agricultural Science Fertilization', 'agri_science_fert'),
    ('Fertilization crop yield soil', 'fert_search'),
    ('Agricultural Science crops management', 'agri_sci'),
]

for q, label in searches:
    url = f'https://api.openalex.org/topics?search={requests.utils.quote(q)}&per-page=5'
    r = requests.get(url, headers={'User-Agent': 'bau-research/1.0'}, timeout=15)
    data = r.json()
    print(f'--- {label}: {q} ---')
    for t in data.get('results', []):
        tid = t['id'].split('/')[-1]
        print(f'  {tid}  ({t.get("works_count",0):>7} works)  {t["display_name"]}')
    print()
