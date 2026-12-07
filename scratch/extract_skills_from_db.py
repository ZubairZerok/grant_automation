import sqlite3
import json
from collections import defaultdict, Counter
import sys

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

print("=== STATISTICAL_METHODS CATEGORIES ===")
cats = c.execute("SELECT category, count(*) FROM statistical_methods GROUP BY category ORDER BY count(*) DESC").fetchall()
for cat, cnt in cats:
    print(f"  {cat}: {cnt}")

print("\n=== TOP SOFTWARES IN DB ===")
softwares = c.execute("SELECT method_name, count(*) as cnt FROM statistical_methods WHERE category = 'software' GROUP BY method_name ORDER BY cnt DESC LIMIT 30").fetchall()
for name, cnt in softwares:
    print(f"  {name}: {cnt}")

print("\n=== TOP R PACKAGES IN DB ===")
r_pkgs = c.execute("SELECT method_name, count(*) as cnt FROM statistical_methods WHERE category = 'r_package' GROUP BY method_name ORDER BY cnt DESC LIMIT 25").fetchall()
for name, cnt in r_pkgs:
    print(f"  {name}: {cnt}")

print("\n=== TOP PYTHON LIBS IN DB ===")
py_libs = c.execute("SELECT method_name, count(*) as cnt FROM statistical_methods WHERE category = 'python_lib' GROUP BY method_name ORDER BY cnt DESC LIMIT 25").fetchall()
for name, cnt in py_libs:
    print(f"  {name}: {cnt}")

print("\n=== TOP AI/ML METHODS IN DB ===")
aiml = c.execute("SELECT method_name, count(*) as cnt FROM statistical_methods WHERE category = 'ai_ml' GROUP BY method_name ORDER BY cnt DESC LIMIT 25").fetchall()
for name, cnt in aiml:
    print(f"  {name}: {cnt}")

print("\n=== TOP GIS IN DB ===")
gis = c.execute("SELECT method_name, count(*) as cnt FROM statistical_methods WHERE category = 'gis' GROUP BY method_name ORDER BY cnt DESC LIMIT 25").fetchall()
for name, cnt in gis:
    print(f"  {name}: {cnt}")

print("\n=== TOP STATISTICAL METHODS IN DB ===")
methods = c.execute("SELECT method_name, count(*) as cnt FROM statistical_methods WHERE category = 'method' GROUP BY method_name ORDER BY cnt DESC LIMIT 35").fetchall()
for name, cnt in methods:
    print(f"  {name}: {cnt}")

conn.close()
