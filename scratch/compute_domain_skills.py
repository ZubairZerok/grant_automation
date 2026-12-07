import sqlite3
import json
from collections import defaultdict, Counter
import sys

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

# Map group_code to Faculty/Domain
group_mapping = {
    "I": "Agriculture",
    "G": "Agriculture",
    "H": "Veterinary Science",
    "C": "Animal Husbandry",
    "D": "Animal Husbandry",
    "aqua": "Fisheries",
    "B": "Agricultural Engineering",
    "A": "Agricultural Economics",
    "E": "Food Safety / Engineering",
    "F": "Food Safety / Engineering"
}

# Fetch papers with their topic group_code
c.execute("""
    CREATE TEMP TABLE IF NOT EXISTS paper_groups AS
    SELECT p.id as paper_id, t.group_code
    FROM papers p
    JOIN topics t ON p.topic_slug = t.slug
""")

print("Temporary table created.")

domain_stats = defaultdict(lambda: {
    "software": Counter(),
    "r_package": Counter(),
    "python_lib": Counter(),
    "ai_ml": Counter(),
    "gis": Counter(),
    "method": Counter(),
    "other": Counter()
})

# Query statistical_methods joined with paper_groups
cursor = c.execute("""
    SELECT pg.group_code, sm.category, sm.method_name, count(*) as cnt
    FROM statistical_methods sm
    JOIN paper_groups pg ON sm.paper_id = pg.paper_id
    GROUP BY pg.group_code, sm.category, sm.method_name
""")

for g_code, cat, name, cnt in cursor.fetchall():
    domain = group_mapping.get(g_code, "Other")
    if name.lower().startswith("no ") or name.lower().startswith("none") or name.lower().startswith("not "):
        continue
    domain_stats[domain][cat][name] += cnt

# Summarize per domain
summary = {}
for domain, cats in domain_stats.items():
    summary[domain] = {
        "top_software": cats["software"].most_common(12),
        "top_r_package": cats["r_package"].most_common(10),
        "top_python_lib": cats["python_lib"].most_common(10),
        "top_ai_ml": cats["ai_ml"].most_common(8),
        "top_gis": cats["gis"].most_common(6),
        "top_methods": cats["method"].most_common(15),
        "top_other_tools": cats["other"].most_common(10)
    }

with open("scratch/domain_skills_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

print("Saved domain_skills_summary.json successfully.")

for domain, data in summary.items():
    print(f"\n=================== {domain.upper()} ===================")
    print("Top Software:", [x[0] for x in data["top_software"][:6]])
    print("Top R Packages:", [x[0] for x in data["top_r_package"][:5]])
    print("Top Python Libs:", [x[0] for x in data["top_python_lib"][:5]])
    print("Top Statistical Methods:", [x[0] for x in data["top_methods"][:6]])
    print("Top AI/ML:", [x[0] for x in data["top_ai_ml"][:4]])
    print("Top GIS:", [x[0] for x in data["top_gis"][:3]])

conn.close()
