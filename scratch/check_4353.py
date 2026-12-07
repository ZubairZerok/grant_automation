import sqlite3

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("--- Distinct types in commercialization_opps ---")
types = cursor.execute("SELECT type, COUNT(*) as cnt FROM commercialization_opps GROUP BY type ORDER BY cnt DESC").fetchall()
for row in types:
    print(f"{row['type']}: {row['cnt']}")

print("\n--- Distinct types in commercialization_opps_old ---")
types_old = cursor.execute("SELECT type, COUNT(*) as cnt FROM commercialization_opps_old GROUP BY type ORDER BY cnt DESC").fetchall()
for row in types_old:
    print(f"{row['type']}: {row['cnt']}")

print("\n--- Checking for 'Research' in types or other fields ---")
research_matches = cursor.execute("SELECT type, COUNT(*) as cnt FROM commercialization_opps WHERE type LIKE '%Research%' GROUP BY type").fetchall()
for row in research_matches:
    print(f"Match: {row['type']}: {row['cnt']}")

print("\n--- Checking business_ideas table ---")
biz_count = cursor.execute("SELECT COUNT(*) FROM business_ideas").fetchone()[0]
print(f"Total business_ideas: {biz_count}")
is_saas_counts = cursor.execute("SELECT is_saas, COUNT(*) FROM business_ideas GROUP BY is_saas").fetchall()
for r in is_saas_counts:
    print(f"is_saas={r[0]}: {r[1]}")

print("\n--- Checking exact match for 4353 ---")
# Let's search across all tables or queries for 4353
for t in ['commercialization_opps', 'commercialization_opps_old', 'business_ideas']:
    for col in ['type', 'feasibility', 'impact']:
        try:
            res = cursor.execute(f"SELECT {col}, count(*) FROM {t} GROUP BY {col} HAVING count(*) = 4353 OR count(*) BETWEEN 4000 AND 4500").fetchall()
            if res:
                print(f"Found in {t}.{col}: {res}")
        except Exception as e:
            pass

