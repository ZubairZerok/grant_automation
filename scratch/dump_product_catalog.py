import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

prods = c.execute('''
    SELECT rp.id, rp.name, rp.short_name, rp.slug, rp.tier, rp.headline, rp.problem_statement, 
           rp.target_users, rp.purpose, rp.differentiator, rp.complexity, rp.commercial_potential,
           rp.feasibility, rp.revenue_model, rp.data_ai_requirements, rp.integrations, rp.mvp_scope,
           rp.expansion_path, rd.name as domain_name, rd.slug as domain_slug
    FROM research_products rp
    JOIN research_domains rd ON rp.domain_id = rd.id
    ORDER BY rd.display_order, rp.display_order
''').fetchall()

print(f"Total Products: {len(prods)}")
for p in prods:
    mods = c.execute("SELECT id, name, description FROM research_modules WHERE product_id=?", (p['id'],)).fetchall()
    print(f"\n=======================================================")
    print(f"[{p['tier']}-Tier] {p['name']}")
    print(f"Short: {p['short_name']} | Slug: {p['slug']} | Domain: {p['domain_name']}")
    print(f"Headline: {p['headline']}")
    print(f"Problem: {p['problem_statement']}")
    print(f"Target Users: {p['target_users']}")
    print(f"Purpose: {p['purpose']}")
    print(f"Differentiator: {p['differentiator']}")
    print(f"Complexity: {p['complexity']} | Comm Potential: {p['commercial_potential']} | Feasibility: {p['feasibility']}")
    print(f"Revenue Model: {p['revenue_model']}")
    print(f"Data & AI Req: {p['data_ai_requirements']}")
    print(f"Integrations: {p['integrations']}")
    print(f"MVP Scope: {p['mvp_scope']}")
    print(f"Expansion Path: {p['expansion_path']}")
    print(f"Modules ({len(mods)}):")
    for m in mods:
        feats = c.execute("SELECT name FROM research_features WHERE module_id=?", (m['id'],)).fetchall()
        print(f"   - Module: {m['name']}")
        for f in feats:
            print(f"       * {f['name']}")
