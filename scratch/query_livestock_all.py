import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

livestock_topic_slugs = [
    'animal_nutrition',
    'livestock_mgmt',
    'livestock_poultry',
    'livestock_genetics',
    'meat_quality',
    'repro_physiology',
    'livestock_stress',
    'livestock_farming',
    'animal_welfare',
    'milk_quality_and_mastitis_in_d',
    'animal_disease_management_and',
    'animal_virus_infections_studie',
    'animal_health_and_immunology',
    'veterinary_pharmacology_and_an',
    'comparative_animal_anatomy_stu',
    'veterinary_medicine_and_surger'
]

placeholders = ','.join(['?'] * len(livestock_topic_slugs))

query = f"""
SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.feasibility, co.impact, co.tech_stack,
       p.id as paper_id, p.title, p.year, p.citations, p.topic_slug, p.bangladesh_context, p.research_to_product_pathway
FROM commercialization_opps co
JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
JOIN papers p ON cop.paper_id = p.id
WHERE p.topic_slug IN ({placeholders})
ORDER BY p.citations DESC, co.impact DESC
"""

rows = c.execute(query, livestock_topic_slugs).fetchall()
print(f"Total opportunities found in livestock topics: {len(rows)}")

# Let's group by type
type_counts = {}
for r in rows:
    t = r['type']
    type_counts[t] = type_counts.get(t, 0) + 1

print("\nBreakdown by commercial opportunity type:")
for t, cnt in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  {t}: {cnt}")

# Let's also group unique ideas by type
ideas_by_type = {}
for r in rows:
    t = r['type']
    if t not in ideas_by_type:
        ideas_by_type[t] = []
    
    # check if idea already in list
    exists = False
    for existing in ideas_by_type[t]:
        if existing['idea'] == r['idea']:
            existing['papers'].append({
                'title': r['title'],
                'year': r['year'],
                'citations': r['citations'],
                'topic': r['topic_slug'],
                'bangladesh_context': r['bangladesh_context']
            })
            exists = True
            break
    if not exists:
        ideas_by_type[t].append({
            'id': r['id'],
            'idea': r['idea'],
            'target_customers': r['target_customers'],
            'revenue_model': r['revenue_model'],
            'feasibility': r['feasibility'],
            'impact': r['impact'],
            'tech_stack': r['tech_stack'],
            'papers': [{
                'title': r['title'],
                'year': r['year'],
                'citations': r['citations'],
                'topic': r['topic_slug'],
                'bangladesh_context': r['bangladesh_context']
            }]
        })

print("\nUnique ideas per category:")
for t, ideas in ideas_by_type.items():
    print(f"  {t}: {len(ideas)} unique ideas")

with open("scratch/livestock_all_ideas_by_type.json", "w", encoding="utf-8") as f:
    json.dump(ideas_by_type, f, indent=2, ensure_ascii=False)

print("\nSaved detailed ideas to scratch/livestock_all_ideas_by_type.json")
