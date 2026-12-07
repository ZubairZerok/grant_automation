import sqlite3
import re
from collections import Counter, defaultdict

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

rows = cursor.execute("""
    SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.tech_stack, co.feasibility, co.impact,
           p.id as paper_id, p.title as paper_title, p.year as paper_year, p.topic_slug, t.name as topic_name
    FROM commercialization_opps co
    LEFT JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
    LEFT JOIN papers p ON cop.paper_id = p.id
    LEFT JOIN topics t ON p.topic_slug = t.slug
    WHERE co.type LIKE '%Research tool%'
""").fetchall()

print(f"Total rows (with paper joins): {len(rows)}")

unique_opps = {}
for r in rows:
    oid = r['id']
    if oid not in unique_opps:
        unique_opps[oid] = {
            'id': oid,
            'type': r['type'],
            'idea': r['idea'],
            'target_customers': r['target_customers'],
            'revenue_model': r['revenue_model'],
            'tech_stack': r['tech_stack'],
            'feasibility': r['feasibility'],
            'impact': r['impact'],
            'papers': [],
            'topics': set(),
            'years': []
        }
    if r['paper_id']:
        unique_opps[oid]['papers'].append({'id': r['paper_id'], 'title': r['paper_title']})
    if r['topic_name']:
        unique_opps[oid]['topics'].add(r['topic_name'])
    if r['paper_year']:
        unique_opps[oid]['years'].append(r['paper_year'])

print(f"Total Unique Research Tool Opportunities: {len(unique_opps)}")

# Let's analyze common verbs, objects, domains, patterns
patterns = [
    (r'(?i)\b(breeder|breeding|germplasm|hybridization|genotype|phenotyp|crossing|variet(y|al)|selection)\b', 'Crop & Livestock Breeding / Genetics'),
    (r'(?i)\b(tissue culture|regeneration|callus|micropropagation|organogenesis|explants?)\b', 'Plant Tissue Culture & Micropropagation'),
    (r'(?i)\b(fingerprint|marker|qtl|pcr|dna|rna|sequencing|genom|primer|snp|crispr|gene)\b', 'Genomics, Molecular Markers & Diagnostics'),
    (r'(?i)\b(stress|salin|drought|flood|heavy metal|arsenic|heat|cold|climate|waterlogging)\b', 'Stress Physiology & Climate Resilience Testing'),
    (r'(?i)\b(pathogen|disease|fungal|bacteri|virus|pest|infest|pesticide|biocontrol|antimicrobial)\b', 'Pathogen Surveillance, Diagnostics & Crop Protection'),
    (r'(?i)\b(soil|fertilizer|nutrient|nitrogen|phosphorus|potassium|microbiome|biofertilizer)\b', 'Soil Fertility, Nutrient Profiling & Agronomy Tools'),
    (r'(?i)\b(aquaculture|fish|shrimp|fingerling|hatchery|broodstock|feed formulation|water quality|pond)\b', 'Aquaculture & Fisheries R&D Platforms'),
    (r'(?i)\b(animal|livestock|dairy|cattle|poultry|rumen|meat quality|milk|veterinary|feed)\b', 'Animal Health, Livestock Nutrition & Veterinary Tools'),
    (r'(?i)\b(formulation|shelf life|food science|post-harvest|beverage|sensory|probiotic|ferment|preserv)\b', 'Food Technology, Post-Harvest & Bioprocessing'),
    (r'(?i)\b(bioactive|extract|seaweed|medicinal|pharmac|antioxidant|screening assay|phytochem)\b', 'Natural Products & Bioactive Screening Systems'),
    (r'(?i)\b(microplastic|plastic|pollut|heavy metal|environmental|effluent|toxicology|waste)\b', 'Environmental Toxicology, Pollution & Water Assessment')
]

pattern_counts = defaultdict(int)
opp_to_domains = defaultdict(list)

for oid, opp in unique_opps.items():
    text = f"{opp['idea']} {opp['target_customers']} {' '.join(opp['topics'])}"
    matched = False
    for pat, domain in patterns:
        if re.search(pat, text):
            pattern_counts[domain] += 1
            opp_to_domains[oid].append(domain)
            matched = True
    if not matched:
        pattern_counts['Other Specialized Research Systems'] += 1
        opp_to_domains[oid].append('Other Specialized Research Systems')

print("\n--- Domain Pattern Matches (can match multiple) ---")
for domain, count in sorted(pattern_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  {domain}: {count} ideas ({count/len(unique_opps)*100:.1f}%)")

