import sqlite3
import re
from collections import defaultdict, Counter

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

query = """
SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.tech_stack, co.feasibility, co.impact,
       p.id as paper_id, p.title as paper_title, p.year as paper_year, p.topic_slug, t.name as topic_name, p.citations
FROM commercialization_opps co
LEFT JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
LEFT JOIN papers p ON cop.paper_id = p.id
LEFT JOIN topics t ON p.topic_slug = t.slug
WHERE co.type LIKE '%Research tool%'
"""
rows = cursor.execute(query).fetchall()

opps = {}
for r in rows:
    oid = r['id']
    if oid not in opps:
        opps[oid] = {
            'id': oid,
            'idea': r['idea'],
            'target_customers': r['target_customers'] or '',
            'revenue_model': r['revenue_model'] or '',
            'tech_stack': r['tech_stack'] or '',
            'feasibility': r['feasibility'] or 'Medium',
            'impact': r['impact'] or 'Medium',
            'papers': [],
            'topics': set(),
            'years': [],
            'citations': 0
        }
    if r['paper_id']:
        opps[oid]['papers'].append({'id': r['paper_id'], 'title': r['paper_title']})
        opps[oid]['citations'] += (r['citations'] or 0)
    if r['topic_name']:
        opps[oid]['topics'].add(r['topic_name'])

print(f"Loaded {len(opps)} opportunities.")

# Let's inspect near-duplicate detection and status categorization
seen_clean_texts = {}
status_counts = Counter()

def clean_text(t):
    t = t.lower()
    t = re.sub(r'[^a-z0-9\s]', '', t)
    return ' '.join(t.split())

for oid, opp in opps.items():
    c_text = clean_text(opp['idea'])
    # Check for near-duplicates or template repetitions
    # E.g. "a varietal fingerprinting service for X using DNA marker profiles..."
    template_key = re.sub(r'\b(cucumber|watermelon|pointed gourd|sweet potato|bottle gourd|sponge gourd|rice|wheat|jute|brassica|mustard|chili|eggplant|brinjal|tomato|maize|tilapia|carp|catfish|pangasius|goat|cattle|sheep|duck|chicken)\b', '<CROP_OR_ANIMAL>', c_text)
    
    if c_text in seen_clean_texts:
        status = 'DUPLICATE'
        rationale = f"Exact or near-verbatim duplicate of opportunity #{seen_clean_texts[c_text]}."
    elif len(opp['idea'].split()) < 7:
        status = 'LOW_VALUE'
        rationale = "Overly vague or brief concept lacking actionable workflow specifications."
    elif any(phrase in c_text for phrase in ['consulting', 'training workshop', 'extension service']) and not any(k in c_text for k in ['software', 'platform', 'tool', 'kit', 'panel', 'assay', 'algorithm', 'engine', 'database']):
        status = 'OUT_OF_SCOPE'
        rationale = "Service-oriented advisory or training program better suited for advisory pipelines rather than standalone scientific research software/tooling."
    elif any(k in c_text for k in ['feature', 'module', 'component', 'algorithm', 'formula', 'index', 'calculator', 'metric', 'assay']):
        status = 'FEATURE'
        rationale = "Granular analytical algorithm or assay absorbed as a discrete feature inside the parent module."
    elif 'platform' in c_text or 'suite' in c_text or 'system' in c_text or 'toolkit' in c_text:
        status = 'MODULE'
        rationale = "Comprehensive domain workflow integrated as a major functional module of the unified platform."
    else:
        status = 'MERGED'
        rationale = "Compatible research workflow merged into the consolidated product architecture to eliminate fragmentation."
        
    seen_clean_texts[c_text] = oid
    status_counts[status] += 1

print("\n--- Traceability Mapping Status Distribution ---")
for status, count in status_counts.most_common():
    print(f"  {status}: {count} ideas ({count/len(opps)*100:.1f}%)")
