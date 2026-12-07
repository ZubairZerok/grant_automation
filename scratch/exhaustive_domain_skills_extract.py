"""
BAU Research Intelligence: Exhaustive Domain-Skills Extraction
Extracts every statistical method, software, R package, Python library,
AI/ML technique, GIS tool, and lab procedure from the 31,726-paper corpus,
partitioned across 7 faculty domains.
"""
import sqlite3
import json
from collections import defaultdict, Counter
import sys, re

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

# ── Domain mapping ──────────────────────────────────────────────────
# group_code → faculty domain
GROUP_TO_DOMAIN = {
    "I": "Agriculture",
    "G": "Agriculture",
    "H": "Veterinary Science",
    "C": "Animal Husbandry",
    "D": "Animal Husbandry",
    "aqua": "Fisheries",
    "B": "Agricultural Engineering",
    "A": "Agricultural Economics",
    "E": "Food Safety & Engineering",
    "F": "Food Safety & Engineering",
}

DOMAINS = [
    "Agriculture",
    "Veterinary Science",
    "Animal Husbandry",
    "Fisheries",
    "Agricultural Engineering",
    "Agricultural Economics",
    "Food Safety & Engineering",
]

# ── Build temp join table ───────────────────────────────────────────
c.execute("DROP TABLE IF EXISTS temp.paper_domain")
c.execute("""
    CREATE TEMP TABLE paper_domain AS
    SELECT p.id AS paper_id,
           t.group_code,
           t.slug AS topic_slug,
           t.name AS topic_name,
           p.year,
           p.citations
    FROM papers p
    JOIN topics t ON p.topic_slug = t.slug
""")

# ── Helper: strip noise from method names ───────────────────────────
NOISE_PREFIXES = [
    "none", "not ", "no ", "n/a", "not applicable", "no ai",
    "no gis", "no explicit", "no specific", "not central",
    "not used", "not reported", "no specific", "no remote",
]

def is_noise(name):
    low = name.strip().lower()
    if len(low) < 3:
        return True
    return any(low.startswith(p) for p in NOISE_PREFIXES)

# ── 1. Aggregate skills by domain × category ───────────────────────
domain_skills = {d: defaultdict(Counter) for d in DOMAINS}
domain_paper_counts = Counter()
domain_citation_counts = Counter()
domain_topics = defaultdict(list)

# Paper counts & citations per domain
for row in c.execute("""
    SELECT group_code, count(DISTINCT paper_id), sum(citations)
    FROM temp.paper_domain
    GROUP BY group_code
"""):
    dom = GROUP_TO_DOMAIN.get(row[0])
    if dom:
        domain_paper_counts[dom] += row[1]
        domain_citation_counts[dom] += (row[2] or 0)

# Topics per domain
for row in c.execute("SELECT DISTINCT group_code, topic_slug, topic_name FROM temp.paper_domain"):
    dom = GROUP_TO_DOMAIN.get(row[0])
    if dom:
        domain_topics[dom].append({"slug": row[1], "name": row[2]})

# Statistical methods
print("Extracting statistical methods...")
for row in c.execute("""
    SELECT pd.group_code, sm.category, sm.method_name, count(*) AS cnt
    FROM statistical_methods sm
    JOIN temp.paper_domain pd ON sm.paper_id = pd.paper_id
    GROUP BY pd.group_code, sm.category, sm.method_name
"""):
    g, cat, name, cnt = row
    dom = GROUP_TO_DOMAIN.get(g)
    if dom and name and not is_noise(name):
        domain_skills[dom][cat][name] += cnt

# ── 2. Extract keywords per domain (top research themes) ───────────
print("Extracting keywords per domain...")
domain_keywords = {d: Counter() for d in DOMAINS}
for row in c.execute("""
    SELECT pd.group_code, k.keyword, count(*) AS cnt
    FROM paper_keywords pk
    JOIN keywords k ON pk.keyword_id = k.id
    JOIN temp.paper_domain pd ON pk.paper_id = pd.paper_id
    GROUP BY pd.group_code, k.keyword
    HAVING cnt >= 3
"""):
    dom = GROUP_TO_DOMAIN.get(row[0])
    if dom:
        domain_keywords[dom][row[1]] += row[2]

# ── 3. Extract yearly trends per domain ─────────────────────────────
print("Extracting yearly trends...")
domain_yearly = {d: Counter() for d in DOMAINS}
for row in c.execute("""
    SELECT group_code, year, count(*)
    FROM temp.paper_domain
    WHERE year >= 2010 AND year <= 2026
    GROUP BY group_code, year
"""):
    dom = GROUP_TO_DOMAIN.get(row[0])
    if dom:
        domain_yearly[dom][row[1]] += row[2]

# ── 4. Build the final report structure ─────────────────────────────
print("Building report structure...")

CAT_LABELS = {
    "method": "Statistical Methods & Experimental Designs",
    "software": "Standalone Software Suites",
    "r_package": "R Packages (CRAN / Bioconductor)",
    "python_lib": "Python Libraries",
    "ai_ml": "AI / Machine Learning Techniques",
    "gis": "GIS, Remote Sensing & Spatial Analytics",
    "other": "Lab Procedures, Instruments & Field Techniques",
}

report = {}
for dom in DOMAINS:
    skills = domain_skills[dom]
    entry = {
        "total_papers": domain_paper_counts[dom],
        "total_citations": domain_citation_counts[dom],
        "topic_count": len(domain_topics[dom]),
        "topics": [t["name"] for t in domain_topics[dom]],
        "yearly_trend": sorted(domain_yearly[dom].items()),
        "top_keywords": domain_keywords[dom].most_common(30),
    }
    for cat_key, cat_label in CAT_LABELS.items():
        items = skills[cat_key].most_common(40)
        entry[cat_key] = {
            "label": cat_label,
            "total_distinct": len(skills[cat_key]),
            "total_occurrences": sum(skills[cat_key].values()),
            "top_items": items,
        }
    report[dom] = entry

# ── 5. Save JSON ────────────────────────────────────────────────────
out_path = "scratch/exhaustive_domain_skills_report.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)

print(f"\nSaved exhaustive report → {out_path}")

# ── 6. Print digest ─────────────────────────────────────────────────
for dom in DOMAINS:
    r = report[dom]
    print(f"\n{'='*70}")
    print(f"  {dom.upper()}")
    print(f"  Papers: {r['total_papers']:,} | Citations: {r['total_citations']:,} | Topics: {r['topic_count']}")
    print(f"{'='*70}")
    for cat_key in CAT_LABELS:
        data = r[cat_key]
        top5 = data["top_items"][:6]
        names = [f"{n} ({c})" for n, c in top5]
        print(f"  [{data['label']}] {data['total_distinct']} distinct, {data['total_occurrences']:,} occurrences")
        print(f"    Top: {', '.join(names)}")

conn.close()
print("\nDone.")
