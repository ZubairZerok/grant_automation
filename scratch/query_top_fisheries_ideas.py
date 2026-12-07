import sqlite3
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Query distinct categories of commercialization opportunities in fisheries
cur.execute("""
    SELECT co.type, count(*) as cnt
    FROM commercialization_opps co
    JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
    JOIN papers p ON cop.paper_id = p.id
    WHERE p.topic_slug IN (
        SELECT slug FROM topics 
        WHERE name LIKE '%fish%' OR name LIKE '%aqua%' OR name LIKE '%marine%' 
           OR slug LIKE '%fish%' OR slug LIKE '%aqua%' OR group_code = 'aqua'
    )
    OR p.title LIKE '%fish%' OR p.title LIKE '%aqua%' OR p.title LIKE '%shrimp%' 
    OR p.title LIKE '%tilapia%' OR p.title LIKE '%pangasius%' OR p.title LIKE '%carps%'
    GROUP BY co.type
    ORDER BY cnt DESC
""")
print("=== OPPORTUNITIES BY TYPE IN FISHERIES ===")
for r in cur.fetchall():
    print(f"Type: {r['type']} -> {r['cnt']}")

# Query top commercial opportunities by feasibility & impact
cur.execute("""
    SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.feasibility, co.impact,
           p.title as paper_title, p.citations, p.year
    FROM commercialization_opps co
    JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
    JOIN papers p ON cop.paper_id = p.id
    WHERE (p.topic_slug IN (
        SELECT slug FROM topics 
        WHERE name LIKE '%fish%' OR name LIKE '%aqua%' OR name LIKE '%marine%' 
           OR slug LIKE '%fish%' OR slug LIKE '%aqua%' OR group_code = 'aqua'
    )
    OR p.title LIKE '%fish%' OR p.title LIKE '%aqua%' OR p.title LIKE '%shrimp%' 
    OR p.title LIKE '%tilapia%' OR p.title LIKE '%pangasius%' OR p.title LIKE '%carps%')
    AND co.feasibility = 'High' AND co.impact = 'High'
    ORDER BY p.citations DESC
    LIMIT 30
""")
print("\n=== TOP HIGH FEASIBILITY + HIGH IMPACT FISHERIES COMMERCIAL IDEAS ===")
rows = cur.fetchall()
for i, r in enumerate(rows, 1):
    print(f"\n#{i} [{r['type']}] (Citations: {r['citations']}, Year: {r['year']})")
    print(f"Paper: {r['paper_title']}")
    print(f"Idea: {r['idea']}")
    print(f"Target Customers: {r['target_customers']}")
    print(f"Revenue Model: {r['revenue_model']}")

conn.close()
