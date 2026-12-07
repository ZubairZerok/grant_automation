import sqlite3, json
from collections import Counter

conn = sqlite3.connect('database/bau_research.db')

print("=" * 70)
print("STATISTICAL METHODS DATA AUDIT")
print("=" * 70)

# Overall counts
total = conn.execute("SELECT COUNT(*) FROM statistical_methods").fetchone()[0]
distinct_methods = conn.execute("SELECT COUNT(DISTINCT method_name) FROM statistical_methods").fetchone()[0]
print(f"\nTotal method entries: {total:,}")
print(f"Distinct method names: {distinct_methods:,}")

for cat in ['method', 'software', 'r_package', 'python_lib', 'ai_ml', 'gis', 'other']:
    n = conn.execute("SELECT COUNT(DISTINCT method_name) FROM statistical_methods WHERE category=?", (cat,)).fetchone()[0]
    total_cat = conn.execute("SELECT COUNT(*) FROM statistical_methods WHERE category=?", (cat,)).fetchone()[0]
    print(f"  [{cat}]: {n} distinct, {total_cat:,} entries")

# Python libraries - show all with count
print("\n\n[python_lib] ALL Python libraries (top 60 by count):")
rows = conn.execute("""
    SELECT method_name, COUNT(*) as cnt 
    FROM statistical_methods WHERE category='python_lib' 
    GROUP BY method_name ORDER BY cnt DESC LIMIT 60
""").fetchall()
for r in rows:
    print(f"  {r[1]:5d}x  {r[0]}")

print("\n\n[r_package] ALL R packages (top 60 by count):")
rows = conn.execute("""
    SELECT method_name, COUNT(*) as cnt 
    FROM statistical_methods WHERE category='r_package' 
    GROUP BY method_name ORDER BY cnt DESC LIMIT 60
""").fetchall()
for r in rows:
    print(f"  {r[1]:5d}x  {r[0]}")

print("\n\n[software] ALL Software (top 60 by count):")
rows = conn.execute("""
    SELECT method_name, COUNT(*) as cnt 
    FROM statistical_methods WHERE category='software' 
    GROUP BY method_name ORDER BY cnt DESC LIMIT 60
""").fetchall()
for r in rows:
    print(f"  {r[1]:5d}x  {r[0]}")

print("\n\n[gis] ALL GIS tools (top 40 by count):")
rows = conn.execute("""
    SELECT method_name, COUNT(*) as cnt 
    FROM statistical_methods WHERE category='gis' 
    GROUP BY method_name ORDER BY cnt DESC LIMIT 40
""").fetchall()
for r in rows:
    print(f"  {r[1]:5d}x  {r[0]}")

print("\n\n[method] TOP 80 Methods by count:")
rows = conn.execute("""
    SELECT method_name, COUNT(*) as cnt 
    FROM statistical_methods WHERE category='method' 
    GROUP BY method_name ORDER BY cnt DESC LIMIT 80
""").fetchall()
for r in rows:
    print(f"  {r[1]:5d}x  {r[0]}")

print("\n\n[ai_ml] AI/ML techniques (top 40):")
rows = conn.execute("""
    SELECT method_name, COUNT(*) as cnt 
    FROM statistical_methods WHERE category='ai_ml' 
    GROUP BY method_name ORDER BY cnt DESC LIMIT 40
""").fetchall()
for r in rows:
    print(f"  {r[1]:5d}x  {r[0]}")

conn.close()
