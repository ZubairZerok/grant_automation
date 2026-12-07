import sqlite3
conn = sqlite3.connect('database/bau_research.db')
rows = conn.execute("SELECT slug, name, group_code, expected_count FROM topics WHERE slug IN ('rice_cultivation', 'agri_systems', 'agri_science_fert')").fetchall()
print("Found topics in DB:")
for r in rows:
    print(r)
conn.close()
