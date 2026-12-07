import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("=== 1. CURATED LIVESTOCK / VET PRODUCTS & MODULES ===")
cur.execute("SELECT * FROM research_products WHERE domain_id IN ('dom_livestock', 'dom_veterinary')")
products = cur.fetchall()
for p in products:
    print(f"\nProduct: {p['name']} ({p['short_name']}) - Domain: {p['domain_id']}")
    print(f"  Headline: {p['headline']}")
    print(f"  Problem: {p['problem_statement']}")
    print(f"  Revenue Model: {p['revenue_model']}")
    print(f"  Target Users: {p['target_users']}")
    
    cur.execute("SELECT * FROM research_modules WHERE product_id = ?", (p['id'],))
    modules = cur.fetchall()
    for m in modules:
        print(f"    Module: {m['name']} ({m['module_type']}) - {m['description']}")
        cur.execute("SELECT * FROM research_features WHERE module_id = ?", (m['id'],))
        feats = cur.fetchall()
        for f in feats:
            print(f"      Feature: {f['name']} - {f['description']}")

print("\n=== 2. COMMERCIALIZATION OPPORTUNITIES (LIVESTOCK / POULTRY / DAIRY / VET) ===")
# Search commercial opportunities where type in ('SaaS platform', 'Mobile app', 'Data service', 'Research tool', 'Marketplace', 'Diagnostic kit')
# and related to livestock keywords
keywords = ['livestock', 'cattle', 'dairy', 'poultry', 'broiler', 'layer', 'cow', 'goat', 'black bengal', 'sheep', 'buffalo', 'rumen', 'semen', 'feed', 'fodder', 'veterinary', 'mastitis', 'fmd', 'anthrax', 'ppr', 'vaccine', 'ai', 'avian', 'salmonella', 'newcastle', 'heat stress', 'milk']

query = """
SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.feasibility, co.impact, co.tech_stack,
       p.title, p.year, p.citations, p.topic_slug, p.bangladesh_context, p.research_to_product_pathway
FROM commercialization_opps co
JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
JOIN papers p ON cop.paper_id = p.id
WHERE (
    co.type IN ('SaaS platform', 'Mobile app', 'Data service', 'Research tool', 'Marketplace', 'Diagnostic kit', 'Physical product')
) AND (
    co.idea LIKE '%livestock%' OR co.idea LIKE '%dairy%' OR co.idea LIKE '%cattle%' OR co.idea LIKE '%poultry%'
    OR co.idea LIKE '%broiler%' OR co.idea LIKE '%cow%' OR co.idea LIKE '%goat%' OR co.idea LIKE '%rumen%'
    OR co.idea LIKE '%fodder%' OR co.idea LIKE '%feed%' OR co.idea LIKE '%veterinary%' OR co.idea LIKE '%mastitis%'
    OR co.idea LIKE '%vaccine%' OR co.idea LIKE '%semen%' OR co.idea LIKE '%fmd%' OR co.idea LIKE '%avian%'
    OR p.title LIKE '%livestock%' OR p.title LIKE '%dairy%' OR p.title LIKE '%cattle%' OR p.title LIKE '%poultry%'
    OR p.title LIKE '%broiler%' OR p.title LIKE '%layer%' OR p.title LIKE '%goat%' OR p.title LIKE '%rumen%'
    OR p.title LIKE '%semen%' OR p.title LIKE '%mastitis%' OR p.title LIKE '%veterinary%'
)
ORDER BY p.citations DESC, co.impact DESC
LIMIT 100
"""

cur.execute(query)
opps = cur.fetchall()
print(f"Total matching livestock commercial opportunities found: {len(opps)}")

opp_list = []
for o in opps[:30]:
    opp_list.append({
        'id': o['id'],
        'type': o['type'],
        'idea': o['idea'],
        'target_customers': o['target_customers'],
        'revenue_model': o['revenue_model'],
        'feasibility': o['feasibility'],
        'impact': o['impact'],
        'tech_stack': o['tech_stack'],
        'paper_title': o['title'],
        'citations': o['citations'],
        'year': o['year']
    })

with open("scratch/livestock_opps_sample.json", "w", encoding="utf-8") as f:
    json.dump(opp_list, f, indent=2, ensure_ascii=False)

print("Saved sample to scratch/livestock_opps_sample.json")
