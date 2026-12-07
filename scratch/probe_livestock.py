import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

print("--- TABLES ---")
tables = [row[0] for row in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print(tables)

print("\n--- COMMERCIALIZATION OPPS COLUMNS ---")
if 'commercialization_opps' in tables:
    cols = [col[1] for col in c.execute("PRAGMA table_info(commercialization_opps)").fetchall()]
    print(cols)
    print("Total opps:", c.execute("SELECT count(id) FROM commercialization_opps").fetchone()[0])
    
    print("\nTypes:")
    types = c.execute("SELECT type, count(id) FROM commercialization_opps GROUP BY type ORDER BY count(id) DESC").fetchall()
    for row in types:
        print(f"  {row[0]}: {row[1]}")

print("\n--- CHECKING LIVESTOCK / ANIMAL HUSBANDRY / VETERINARY RELATED DATA ---")
# Check topics or departments or papers
if 'topics' in tables:
    cols = [col[1] for col in c.execute("PRAGMA table_info(topics)").fetchall()]
    print("Topic cols:", cols)
    top_topics = c.execute("SELECT name, paper_count FROM topics ORDER BY paper_count DESC LIMIT 20").fetchall()
    for t in top_topics:
        print(f"  Topic: {t[0]} ({t[1]} papers)")

if 'departments' in tables:
    depts = c.execute("SELECT name, faculty FROM departments LIMIT 30").fetchall()
    for d in depts:
        print(f"  Dept: {d[0]} | Faculty: {d[1]}")
elif 'teachers' in tables:
    cols = [col[1] for col in c.execute("PRAGMA table_info(teachers)").fetchall()]
    print("Teachers cols:", cols)
    if 'faculty' in cols:
        facs = c.execute("SELECT DISTINCT faculty FROM teachers").fetchall()
        print("Faculties:", [f[0] for f in facs])
