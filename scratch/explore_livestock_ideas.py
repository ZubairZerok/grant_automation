import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("================================================================================")
print("=== 1. CURATED LIVESTOCK PRODUCTS (RumenOptima & VetImmuno) ===")
print("================================================================================")
cur.execute("SELECT * FROM research_products WHERE domain_id IN ('dom_livestock', 'dom_veterinary')")
products = cur.fetchall()
for p in products:
    print(f"\nPRODUCT: {p['name']} ({p['short_name']})")
    print(f"Domain: {p['domain_id']}")
    print(f"Headline: {p['headline']}")
    print(f"Problem: {p['problem_statement']}")
    print(f"Purpose: {p['purpose']}")
    print(f"Target Users: {p['target_users']}")
    print(f"Revenue Model: {p['revenue_model']}")
    
    cur.execute("SELECT * FROM research_modules WHERE product_id = ? ORDER BY display_order", (p['id'],))
    modules = cur.fetchall()
    for m in modules:
        print(f"  -> Module: {m['name']} - {m['description']}")
        cur.execute("SELECT * FROM research_features WHERE module_id = ? ORDER BY display_order", (m['id'],))
        feats = cur.fetchall()
        for f in feats:
            print(f"     * Feature: {f['name']} - {f['description']}")

print("\n================================================================================")
print("=== 2. TOP SAAS PLATFORMS & APPS IN LIVESTOCK / DAIRY / POULTRY / VET ===")
print("================================================================================")

# Let's search commercialization_opps where type IN ('SaaS platform', 'Mobile app', 'Data service', 'Research tool')
# with livestock/poultry/veterinary keywords
sql = """
SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.feasibility, co.impact, co.tech_stack,
       p.id as paper_id, p.title, p.year, p.citations, p.topic_slug, p.bangladesh_context, p.research_to_product_pathway,
       p.abstract
FROM commercialization_opps co
JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
JOIN papers p ON cop.paper_id = p.id
WHERE (
    co.type IN ('SaaS platform', 'Mobile app', 'Data service', 'Research tool', 'Marketplace')
) AND (
    co.idea LIKE '%dairy%' OR co.idea LIKE '%cattle%' OR co.idea LIKE '%livestock%' OR co.idea LIKE '%poultry%'
    OR co.idea LIKE '%broiler%' OR co.idea LIKE '%layer%' OR co.idea LIKE '%goat%' OR co.idea LIKE '%rumen%'
    OR co.idea LIKE '%semen%' OR co.idea LIKE '%mastitis%' OR co.idea LIKE '%veterinary%' OR co.idea LIKE '%vaccine%'
    OR co.idea LIKE '%fmd%' OR co.idea LIKE '%ppr%' OR co.idea LIKE '%avian%' OR co.idea LIKE '%salmonella%'
    OR co.idea LIKE '%feed%' OR co.idea LIKE '%fodder%' OR co.idea LIKE '%silage%' OR co.idea LIKE '%insemination%'
    OR p.title LIKE '%cattle%' OR p.title LIKE '%dairy%' OR p.title LIKE '%poultry%' OR p.title LIKE '%broiler%'
    OR p.title LIKE '%goat%' OR p.title LIKE '%sheep%' OR p.title LIKE '%bovine%' OR p.title LIKE '%mastitis%'
    OR p.title LIKE '%rumen%' OR p.title LIKE '%buffalo%' OR p.title LIKE '%veterinary%'
)
ORDER BY p.citations DESC, co.impact DESC
"""

opps = cur.fetchall()
print(f"Total matching opportunities found: {len(opps)}")

# Let's group and inspect distinct ideas
unique_ideas = {}
for o in opps:
    idea_text = o['idea']
    if idea_text not in unique_ideas:
        unique_ideas[idea_text] = {
            'id': o['id'],
            'type': o['type'],
            'idea': o['idea'],
            'target_customers': o['target_customers'],
            'revenue_model': o['revenue_model'],
            'feasibility': o['feasibility'],
            'impact': o['impact'],
            'tech_stack': o['tech_stack'],
            'papers': []
        }
    unique_ideas[idea_text]['papers'].append({
        'title': o['title'],
        'year': o['year'],
        'citations': o['citations'],
        'bangladesh_context': o['bangladesh_context']
    })

print(f"Total unique SaaS/App ideas: {len(unique_ideas)}")

# Sort unique ideas by max citations of papers and number of papers
sorted_ideas = sorted(unique_ideas.values(), key=lambda x: (
    1 if x['impact'] == 'High' else 0,
    1 if x['feasibility'] == 'High' else 0,
    len(x['papers']),
    max([p['citations'] or 0 for p in x['papers']]) if x['papers'] else 0
), reverse=True)

with open("scratch/top_livestock_saas_ideas.json", "w", encoding="utf-8") as f:
    json.dump(sorted_ideas[:50], f, indent=2, ensure_ascii=False)

print(f"\nTop 15 Unique Livestock SaaS Ideas Sample:")
for i, idea in enumerate(sorted_ideas[:15], 1):
    print(f"\n[{i}] Type: {idea['type']} | Impact: {idea['impact']} | Feasibility: {idea['feasibility']}")
    print(f"Idea: {idea['idea']}")
    print(f"Target: {idea['target_customers']}")
    print(f"Revenue: {idea['revenue_model']}")
    print(f"Tech: {idea['tech_stack']}")
    print(f"Evidence papers: {len(idea['papers'])}")
    for p in idea['papers'][:2]:
        print(f"   - ({p['year']}, {p['citations']} cites) {p['title']}")
