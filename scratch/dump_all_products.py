import sqlite3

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

with open('scratch/all_13_products.txt', 'w', encoding='utf-8') as out:
    for i, p in enumerate(prods, 1):
        mods = c.execute("SELECT id, name, description FROM research_modules WHERE product_id=?", (p['id'],)).fetchall()
        mapped_cnt = c.execute("SELECT count(*) FROM research_idea_mappings WHERE product_id=?", (p['id'],)).fetchone()[0]
        out.write(f"\n### {i}. [{p['tier']}-Tier] {p['name']} (`{p['slug']}`)\n")
        out.write(f"- **Domain:** {p['domain_name']} (`{p['domain_slug']}`)\n")
        out.write(f"- **Headline:** {p['headline']}\n")
        out.write(f"- **Problem:** {p['problem_statement']}\n")
        out.write(f"- **Target Users:** {p['target_users']}\n")
        out.write(f"- **Purpose:** {p['purpose']}\n")
        out.write(f"- **Differentiator:** {p['differentiator']}\n")
        out.write(f"- **Complexity:** {p['complexity']} | **Commercial Potential:** {p['commercial_potential']} | **Feasibility:** {p['feasibility']}\n")
        out.write(f"- **Revenue Model:** {p['revenue_model']}\n")
        out.write(f"- **Data/AI Req:** {p['data_ai_requirements']}\n")
        out.write(f"- **Integrations:** {p['integrations']}\n")
        out.write(f"- **MVP Scope:** {p['mvp_scope']}\n")
        out.write(f"- **Expansion Path:** {p['expansion_path']}\n")
        out.write(f"- **Absorbed Commercial Ideas:** {mapped_cnt:,}\n")
        out.write(f"- **Modules & Features ({len(mods)} modules):**\n")
        for m in mods:
            feats = c.execute("SELECT name FROM research_features WHERE module_id=?", (m['id'],)).fetchall()
            out.write(f"  * **Module: {m['name']}**\n")
            for f in feats:
                out.write(f"    - {f['name']}\n")
