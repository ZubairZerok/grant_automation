import sqlite3
import re
from collections import defaultdict

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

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
            'years': []
        }
    if r['paper_id']:
        opps[oid]['papers'].append({'id': r['paper_id'], 'title': r['paper_title']})
    if r['topic_name']:
        opps[oid]['topics'].add(r['topic_name'])
    if r['paper_year']:
        opps[oid]['years'].append(r['paper_year'])

print(f"Loaded {len(opps)} opportunities.")

# Let's define the primary Research Domains and Sub-domains/Workflows
# 1. Agrigenomics, Crop Breeding & Germplasm Analytics
# 2. Plant Stress Physiology & Climate Resilience Phenotyping
# 3. Phytopathology, Crop Protection & Pest Surveillance
# 4. Plant Biotechnology, Tissue Culture & Transformation Systems
# 5. Soil Health, Microbial Ecology & Nutrient Precision
# 6. Animal Reproduction, Livestock Genomics & Herd Health
# 7. Veterinary Diagnostics, Vaccine Design & Pathology
# 8. Aquaculture Genomics, Broodstock & Hatchery Intelligence
# 9. Aquatic Animal Health, Water Quality & Disease Diagnostics
# 10. Food Science, Post-Harvest Processing & Bioactive Profiling
# 11. Environmental Toxicology, Ecotoxicology & Pollution Monitoring
# 12. Agri-Socioeconomics, Extension Analytics & Policy Modeling

domain_rules = [
    # Aquaculture & Marine
    ('Aquaculture & Marine Biosystems', [
        (r'(?i)\b(fish|shrimp|prawn|tilapia|carp|catfish|pangasius|aquaculture|hatchery|broodstock|fingerling|gill|pond|aquatic|algae|seaweed|crustacean|rotifer|artemia|marine)\b', 3),
    ]),
    # Veterinary & Animal Health
    ('Veterinary Medicine & Animal Pathology', [
        (r'(?i)\b(vaccine|antibody|antigen|serolog|pathogen|virus|bacterial disease|zoonos|mastitis|fmd|foot and mouth|ppr|newcastle|avian influenza|salmonella|brucell|coccidi|anthelmintic|veterinary|animal disease)\b', 3),
    ]),
    # Livestock Genetics & Animal Production
    ('Livestock Genomics & Animal Production', [
        (r'(?i)\b(cattle|cow|bull|goat|sheep|poultry|chicken|broiler|layer|duck|rumen|silage|forage|feed formulation|milk yield|meat quality|estrus|semen|insemination|sperm|fertility|livestock|dairy|beef|calv)\b', 3),
    ]),
    # Plant Pathology & Crop Protection
    ('Phytopathology & Crop Protection Systems', [
        (r'(?i)\b(blight|blast|rust|fungal disease|wilt|rot|mildew|pathogen detection|pest|insect|aphid|borer|nematode|pesticide|biopesticide|biocontrol|trichoderma|antifungal|fungicide|plant disease|phytopatholog)\b', 3),
    ]),
    # Plant Tissue Culture & Biotech
    ('Plant Biotechnology & Micropropagation', [
        (r'(?i)\b(tissue culture|micropropagation|callus|somatic embryogenesis|regeneration protocol|explant|organogenesis|in vitro|protoplast|cryopreservation|hardening protocol|media optimization)\b', 3),
    ]),
    # Genomics, Molecular Markers & Breeding
    ('Agrigenomics & Precision Crop Breeding', [
        (r'(?i)\b(breeding|germplasm|parental selection|hybridization|genotype|phenotype|qtl|gwas|marker-assisted|ssr|snp|fingerprint|diversity index|mgidi|crossing matrix|heritability|inbred|accession|varietal selection)\b', 3),
    ]),
    # Plant Stress Physiology & Climate Resilience
    ('Plant Stress Physiology & Climate Resilience', [
        (r'(?i)\b(salinity tolerance|drought stress|submergence|flooding|heat stress|cold stress|heavy metal|arsenic|antioxidant enzyme|chlorophyll fluorescence|stomatal|photosynthetic|proline|malondialdehyde|stress screening|resilience assay)\b', 3),
    ]),
    # Soil Health, Microbiome & Nutrient Systems
    ('Soil Biogeochemistry & Nutrient Precision', [
        (r'(?i)\b(soil fertility|rhizosphere|nitrogen fixation|phosphorus solubil|biofertilizer|mycorrhiz|soil organic matter|soil microbiome|humic|soil testing|nutrient management|soil quality index)\b', 3),
    ]),
    # Food Science, Processing & Natural Bioactives
    ('Food Science, Bioprocessing & Natural Bioactives', [
        (r'(?i)\b(food science|post-harvest|shelf-life|sensory evaluation|starter culture|fermentation|probiotic beverage|antioxidant activity|polyphenol|flavonoid|phytochemical|bioactive extract|functional food|packaging film|essential oil)\b', 3),
    ]),
    # Environmental Ecotoxicology & Pollution
    ('Environmental Ecotoxicology & Pollution Analytics', [
        (r'(?i)\b(microplastic|plastic pollution|water quality index|heavy metal toxicity|effluent|wastewater|pesticide residue|ecotoxicology|bioaccumulation|river water|groundwater contamination|adsorption)\b', 3),
    ]),
]

domain_assignment = {}
domain_counts = defaultdict(int)

for oid, opp in opps.items():
    text = f"{opp['idea']} {opp['target_customers']} {' '.join(opp['topics'])}".lower()
    
    best_domain = None
    best_score = 0
    
    for dom_name, rules in domain_rules:
        score = 0
        for pattern, weight in rules:
            matches = len(re.findall(pattern, text))
            score += matches * weight
        if score > best_score:
            best_score = score
            best_domain = dom_name
            
    if not best_domain or best_score == 0:
        best_domain = "Applied Agricultural Biosystems & Methodologies"
        
    domain_assignment[oid] = best_domain
    domain_counts[best_domain] += 1

print("\n--- Domain Classification of all 4,354 ideas ---")
for dom, count in sorted(domain_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  {dom}: {count} ideas ({count/len(opps)*100:.1f}%)")

