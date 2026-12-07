import json
import sqlite3

conn = sqlite3.connect("database/bau_research.db")
conn.row_factory = sqlite3.Row
c = conn.cursor()

main_categories = [
    'SaaS platform',
    'Physical product',
    'Aquaculture/Agriculture product',
    'Hardware device',
    'Mobile app',
    'Diagnostic kit',
    'Data service',
    'Marketplace',
    'Research tool',
    'Consulting service',
    'Training program',
    'IP licensing',
    'Policy advisory',
]

results = {}
for cat in main_categories:
    rows = c.execute('''
        SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model,
               co.feasibility, co.impact, co.tech_stack,
               (SELECT COUNT(*) FROM commercialization_opp_papers cop WHERE cop.opp_id = co.id) as paper_count
        FROM commercialization_opps co
        WHERE co.type = ?
        ORDER BY
            CASE WHEN co.feasibility = 'High' THEN 1 WHEN co.feasibility = 'Medium' THEN 2 ELSE 3 END,
            CASE WHEN co.impact = 'High' THEN 1 WHEN co.impact = 'Medium' THEN 2 ELSE 3 END,
            paper_count DESC,
            co.id DESC
        LIMIT 10
    ''', (cat,)).fetchall()
    results[cat] = [dict(r) for r in rows]

with open("scratch/top10_insyt.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"Done. Categories: {list(results.keys())}")
for k, v in results.items():
    print(f"  {k}: {len(v)} ideas")
