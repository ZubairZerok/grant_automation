import sqlite3

db_path = r'd:\bau-research-engine\database\bau_research.db'
conn = sqlite3.connect(db_path)

c1 = conn.execute("SELECT COUNT(*) FROM commercialization_opps").fetchone()[0]
c2 = conn.execute("SELECT COUNT(*) FROM business_ideas").fetchone()[0]

print(f"commercialization_opps count: {c1}")
print(f"business_ideas count: {c2}")

print("\nSample from commercialization_opps:")
for row in conn.execute("SELECT idea, target_customers, revenue_model, tech_stack, feasibility FROM commercialization_opps LIMIT 3"):
    print(row)

print("\nSample from business_ideas:")
for row in conn.execute("SELECT idea_text FROM business_ideas LIMIT 3"):
    print(row)

conn.close()
