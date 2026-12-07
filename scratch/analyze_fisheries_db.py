import sqlite3
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("==================================================================")
print("1. AQUACULTURE & FISHERIES RESEARCH PRODUCTS IN DATABASE")
print("==================================================================")
cur.execute("""
    SELECT rp.*, rd.name as domain_name
    FROM research_products rp
    JOIN research_domains rd ON rp.domain_id = rd.id
    WHERE rp.domain_id = 'dom_aquaculture' OR rp.name LIKE '%aqua%' OR rp.name LIKE '%fish%'
""")
products = cur.fetchall()
for p in products:
    print(f"\nPRODUCT ID: {p['id']}")
    print(f"Name: {p['name']} ({p['short_name']}) | Tier: {p['tier']}")
    print(f"Headline: {p['headline']}")
    print(f"Problem: {p['problem_statement']}")
    print(f"Purpose: {p['purpose']}")
    print(f"Target Users: {p['target_users']}")
    print(f"Differentiator: {p['differentiator']}")
    print(f"Revenue Model: {p['revenue_model']}")
    print(f"Feasibility: {p['feasibility']} | Commercial Potential: {p['commercial_potential']}")
    print(f"MVP Scope: {p['mvp_scope']}")
    print(f"Expansion Path: {p['expansion_path']}")
    
    # Modules & Features
    cur.execute("SELECT * FROM research_modules WHERE product_id = ? ORDER BY display_order", (p['id'],))
    modules = cur.fetchall()
    print("  Modules & Features:")
    for m in modules:
        print(f"    - Module: {m['name']} ({m['description']})")
        cur.execute("SELECT * FROM research_features WHERE module_id = ? ORDER BY display_order", (m['id'],))
        features = cur.fetchall()
        for f in features:
            print(f"        * Feature: {f['name']} - {f['description']}")

print("\n==================================================================")
print("2. FISHERIES / AQUACULTURE PAPERS & STATS")
print("==================================================================")

cur.execute("""
    SELECT count(DISTINCT p.id) as total_papers,
           sum(p.citations) as total_citations,
           count(DISTINCT cop.opp_id) as total_opps,
           count(DISTINCT bi.id) as total_biz_ideas
    FROM papers p
    LEFT JOIN commercialization_opp_papers cop ON p.id = cop.paper_id
    LEFT JOIN business_ideas bi ON p.id = bi.paper_id
    WHERE p.topic_slug IN (
        SELECT slug FROM topics 
        WHERE name LIKE '%fish%' OR name LIKE '%aqua%' OR name LIKE '%marine%' 
           OR slug LIKE '%fish%' OR slug LIKE '%aqua%' OR group_code = 'aqua'
    )
    OR p.title LIKE '%fish%' OR p.title LIKE '%aqua%' OR p.title LIKE '%shrimp%' 
    OR p.title LIKE '%tilapia%' OR p.title LIKE '%pangasius%' OR p.title LIKE '%carps%'
    OR p.title LIKE '%hilsa%' OR p.title LIKE '%prawn%'
""")
stat = cur.fetchone()
print(f"Fisheries-related Papers: {stat['total_papers']}")
print(f"Total Citations: {stat['total_citations']}")
print(f"Commercial Opportunities: {stat['total_opps']}")
print(f"Business Ideas: {stat['total_biz_ideas']}")

print("\n==================================================================")
print("3. TOP HIGH-IMPACT / MOST CITED FISHERIES PAPERS & OPPORTUNITIES")
print("==================================================================")
cur.execute("""
    SELECT p.id, p.title, p.year, p.citations, p.topic_slug, p.research_to_product_pathway, p.bangladesh_context,
           GROUP_CONCAT(DISTINCT co.idea) as comm_ideas,
           GROUP_CONCAT(DISTINCT bi.idea_text) as biz_ideas
    FROM papers p
    LEFT JOIN commercialization_opp_papers cop ON p.id = cop.paper_id
    LEFT JOIN commercialization_opps co ON cop.opp_id = co.id
    LEFT JOIN business_ideas bi ON p.id = bi.paper_id
    WHERE (p.topic_slug IN (
        SELECT slug FROM topics 
        WHERE name LIKE '%fish%' OR name LIKE '%aqua%' OR name LIKE '%marine%' 
           OR slug LIKE '%fish%' OR slug LIKE '%aqua%' OR group_code = 'aqua'
    ) OR p.title LIKE '%fish%' OR p.title LIKE '%aquaculture%' OR p.title LIKE '%shrimp%')
    AND (p.research_to_product_pathway IS NOT NULL AND p.research_to_product_pathway != '')
    GROUP BY p.id
    ORDER BY p.citations DESC
    LIMIT 15
""")
top_papers = cur.fetchall()
for tp in top_papers:
    print(f"\n[{tp['year']}] {tp['title']} (Citations: {tp['citations']}, Topic: {tp['topic_slug']})")
    print(f"  Pathway: {tp['research_to_product_pathway'][:200]}...")
    if tp['comm_ideas']:
        print(f"  Commercial Ideas: {tp['comm_ideas'][:250]}...")

conn.close()
