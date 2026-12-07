import sqlite3
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("=== 1. ALL RESEARCH PRODUCTS ===")
for r in cur.execute("SELECT id, domain_id, name, short_name, tier, headline, commercial_potential, feasibility FROM research_products").fetchall():
    print(f"[{r['id']}] ({r['tier']}) {r['name']} (Comm: {r['commercial_potential']}, Feas: {r['feasibility']})")

print("\n=== 2. ALL RESEARCH DOMAINS ===")
for r in cur.execute("SELECT * FROM research_domains").fetchall():
    print(f"[{r['id']}] {r['name']}: {r['description']}")

print("\n=== 3. TOPICS IN DATABASE ===")
for r in cur.execute("SELECT slug, name, group_code, expected_count FROM topics WHERE name LIKE '%fish%' OR name LIKE '%aqua%' OR name LIKE '%marine%' OR slug LIKE '%fish%' OR slug LIKE '%aqua%' OR group_code LIKE '%fish%' OR group_code LIKE '%aqua%'").fetchall():
    print(f"- {r['slug']} ({r['name']}) [Group: {r['group_code']}, count: {r['expected_count']}]")

print("\n=== 4. RESEARCH IDEA MAPPINGS & MODULES FOR FISHERIES / AQUACULTURE ===")
cur.execute("""
    SELECT rm.product_id, rp.name as prod_name, rm.title as module_title, count(rim.opportunity_id) as opp_count
    FROM research_modules rm
    JOIN research_products rp ON rm.product_id = rp.id
    LEFT JOIN research_idea_mappings rim ON rm.id = rim.module_id
    GROUP BY rm.id
""")
for r in cur.fetchall():
    print(f"Prod: {r['prod_name']} -> Module: {r['module_title']} (Mapped Opps: {r['opp_count']})")

conn.close()
