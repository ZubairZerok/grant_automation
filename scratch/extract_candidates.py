import sqlite3
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Let's extract high feasibility and high impact opportunities in fisheries / aquaculture
cur.execute("""
    SELECT DISTINCT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.feasibility, co.impact, co.tech_stack,
           p.id as paper_id, p.title, p.year, p.citations, p.topic_slug, p.bangladesh_context, p.research_to_product_pathway
    FROM commercialization_opps co
    JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
    JOIN papers p ON cop.paper_id = p.id
    WHERE (p.topic_slug IN (
        SELECT slug FROM topics 
        WHERE name LIKE '%fish%' OR name LIKE '%aqua%' OR name LIKE '%marine%' 
           OR slug LIKE '%fish%' OR slug LIKE '%aqua%' OR group_code = 'aqua'
           OR slug IN ('crustacean', 'vibrio', 'seaweed_bioactive', 'coastal_wetland', 'aquaponics', 'marine_bivalve', 'water_quality', 'nanocomposite_packaging', 'heavy_metals_in_environment')
    ) OR p.title LIKE '%fish%' OR p.title LIKE '%aqua%' OR p.title LIKE '%shrimp%' 
    OR p.title LIKE '%prawn%' OR p.title LIKE '%tilapia%' OR p.title LIKE '%pangasius%' 
    OR p.title LIKE '%carp%' OR p.title LIKE '%mola%' OR p.title LIKE '%hilsa%' 
    OR p.title LIKE '%chitosan%' OR p.title LIKE '%pond%' OR p.title LIKE '%haor%')
    ORDER BY p.citations DESC, co.impact DESC
""")

all_opps = cur.fetchall()
print(f"Total potential fisheries commercialization opportunities found: {len(all_opps)}")

# Let's save a structured JSON of top distinct candidates for Bangladesh
candidates = []
seen_ideas = set()

for row in all_opps:
    idea = row['idea'].strip() if row['idea'] else ""
    if not idea or len(idea) < 20:
        continue
    # simplify key to avoid near-duplicates
    simple_key = idea[:40].lower()
    if simple_key in seen_ideas:
        continue
    seen_ideas.add(simple_key)
    
    candidates.append({
        "id": row['id'],
        "type": row['type'],
        "idea": idea,
        "target_customers": row['target_customers'],
        "revenue_model": row['revenue_model'],
        "tech_stack": row['tech_stack'],
        "paper_title": row['title'],
        "citations": row['citations'],
        "year": row['year'],
        "topic": row['topic_slug'],
        "bangladesh_context": row['bangladesh_context'],
        "pathway": row['research_to_product_pathway']
    })

print(f"Unique high-quality candidates: {len(candidates)}")

with open("scratch/candidates_50_fisheries.json", "w", encoding="utf-8") as f:
    json.dump(candidates, f, ensure_ascii=False, indent=2)

conn.close()
