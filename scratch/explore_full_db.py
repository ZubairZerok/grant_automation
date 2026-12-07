import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
c = conn.cursor()

tables = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("DATABASE TABLES & COUNTS:")
for t in sorted(tables):
    try:
        cnt = c.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
        print(f"  {t:30}: {cnt:>10,}")
    except Exception as e:
        print(f"  {t:30}: Error ({e})")

print("\n--- GLOBAL AGGREGATIONS ---")
papers_cnt = c.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
citations_cnt = c.execute("SELECT SUM(citations) FROM papers").fetchone()[0] or 0
authors_cnt = c.execute("SELECT COUNT(*) FROM authors").fetchone()[0]
faculty_cnt = c.execute("SELECT COUNT(*) FROM authors WHERE is_bau_faculty=1").fetchone()[0]
inst_scholars = c.execute("SELECT COUNT(DISTINCT author_id) FROM author_institutions").fetchone()[0]
topics_cnt = c.execute("SELECT COUNT(*) FROM topics").fetchone()[0]
institutions_cnt = c.execute("SELECT COUNT(*) FROM institutions").fetchone()[0]
biz_ideas_cnt = c.execute("SELECT COUNT(*) FROM commercialization_opps").fetchone()[0]
saas_cnt = c.execute("SELECT COUNT(*) FROM commercialization_opps WHERE type='SaaS platform'").fetchone()[0]
methods_cnt = c.execute("SELECT COUNT(*) FROM statistical_methods").fetchone()[0]
distinct_methods = c.execute("SELECT COUNT(DISTINCT method_name) FROM statistical_methods").fetchone()[0]
projects_cnt = c.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
matrices_cnt = c.execute("SELECT COUNT(*) FROM matrices").fetchone()[0]
domains_cnt = c.execute("SELECT COUNT(*) FROM research_domains").fetchone()[0]
products_cnt = c.execute("SELECT COUNT(*) FROM research_products").fetchone()[0]
modules_cnt = c.execute("SELECT COUNT(*) FROM research_modules").fetchone()[0]
features_cnt = c.execute("SELECT COUNT(*) FROM research_features").fetchone()[0]
mappings_cnt = c.execute("SELECT COUNT(*) FROM research_idea_mappings").fetchone()[0]

print(f"Papers:               {papers_cnt:,}")
print(f"Citations:            {citations_cnt:,}")
print(f"Authors:              {authors_cnt:,}")
print(f"BAU Faculty:          {faculty_cnt:,}")
print(f"Inst Scholars:        {inst_scholars:,}")
print(f"Topics:               {topics_cnt:,}")
print(f"Institutions:         {institutions_cnt:,}")
print(f"Commercial Opps:      {biz_ideas_cnt:,}")
print(f"SaaS Opps:            {saas_cnt:,}")
print(f"Methods Instances:    {methods_cnt:,}")
print(f"Distinct Methods:     {distinct_methods:,}")
print(f"Projects:             {projects_cnt:,}")
print(f"Extraction Matrices:  {matrices_cnt:,}")
print(f"Research Domains:     {domains_cnt:,}")
print(f"Research Products:    {products_cnt:,}")
print(f"Research Modules:     {modules_cnt:,}")
print(f"Research Features:    {features_cnt:,}")
print(f"Idea Mappings:        {mappings_cnt:,}")

print("\n--- RESEARCH DOMAINS & PRODUCTS ---")
domains = c.execute("SELECT id, name, slug, icon FROM research_domains ORDER BY display_order").fetchall()
for d_id, d_name, d_slug, d_icon in domains:
    prods = c.execute("SELECT id, name, short_name, tier, commercial_potential, feasibility FROM research_products WHERE domain_id=? ORDER BY display_order", (d_id,)).fetchall()
    print(f"\nDomain: {d_name} (slug: {d_slug}, icon: {d_icon}) - {len(prods)} products")
    for p in prods:
        mapped_ideas = c.execute("SELECT COUNT(*) FROM research_idea_mappings WHERE product_id=?", (p[0],)).fetchone()[0]
        print(f"   [{p[3]}-Tier] {p[2]} ({p[1]}) - Comm:{p[4]} Feas:{p[5]} | Mapped Ideas: {mapped_ideas}")

print("\n--- INSTITUTIONS ---")
institutions = c.execute("SELECT slug, name, type, (SELECT count(*) FROM paper_institutions pi WHERE pi.institution_slug=institutions.slug) as paper_cnt FROM institutions ORDER BY paper_cnt DESC").fetchall()
for inst in institutions:
    print(f"   {inst[0]:20} | {inst[1]:60} | Type: {inst[2]:15} | Papers: {inst[3]:,}")
