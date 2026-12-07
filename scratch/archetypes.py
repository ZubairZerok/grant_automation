import sqlite3
import json
from collections import defaultdict, Counter

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Get all 4,354 ideas
query = """
SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.tech_stack, co.feasibility, co.impact,
       p.id as paper_id, p.title as paper_title, p.year as paper_year, p.topic_slug, t.name as topic_name
FROM commercialization_opps co
LEFT JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
LEFT JOIN papers p ON cop.paper_id = p.id
LEFT JOIN topics t ON p.topic_slug = t.slug
WHERE co.type LIKE '%Research tool%'
"""

rows = cursor.execute(query).fetchall()

ideas_dict = {}
for r in rows:
    oid = r['id']
    if oid not in ideas_dict:
        ideas_dict[oid] = {
            'id': oid,
            'idea': r['idea'],
            'target_customers': r['target_customers'] or '',
            'revenue_model': r['revenue_model'] or '',
            'tech_stack': r['tech_stack'] or '',
            'feasibility': r['feasibility'] or 'Medium',
            'impact': r['impact'] or 'Medium',
            'papers': [],
            'topics': set(),
            'years': []
        }
    if r['paper_id']:
        ideas_dict[oid]['papers'].append({'id': r['paper_id'], 'title': r['paper_title']})
    if r['topic_name']:
        ideas_dict[oid]['topics'].add(r['topic_name'])
    if r['paper_year']:
        ideas_dict[oid]['years'].append(r['paper_year'])

print(f"Total ideas loaded: {len(ideas_dict)}")

# Let's inspect common phrases and action verbs
action_phrases = [
    'decision-support', 'decision support', 'breeding platform', 'germplasm',
    'fingerprinting', 'molecular marker', 'qtl mapping', 'tissue culture',
    'stress screening', 'salinity tolerance', 'drought tolerance', 'feed formulation',
    'pathogen diagnostic', 'disease surveillance', 'soil nutrient', 'microbiome',
    'spectroscopic', 'bioactive screening', 'microplastic', 'meat quality',
    'toxicity assay', 'estrus detection', 'vaccine', 'starter culture', 'shelf-life'
]

phrase_counts = {p: sum(1 for item in ideas_dict.values() if p in item['idea'].lower()) for p in action_phrases}
print("\nPhrase frequencies in ideas:")
for p, count in sorted(phrase_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  '{p}': {count}")
