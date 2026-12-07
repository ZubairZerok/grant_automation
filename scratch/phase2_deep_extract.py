"""
Phase 2: Extract TOP 25 items per category per domain for the full report,
plus cross-domain global rankings and gap analysis.
"""
import json, sys
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')

with open("scratch/exhaustive_domain_skills_report.json", "r", encoding="utf-8") as f:
    data = json.load(f)

DOMAINS = list(data.keys())
CAT_KEYS = ["method", "software", "r_package", "python_lib", "ai_ml", "gis", "other"]

# ── 1. Global aggregate across all domains ──────────────────────────
global_skills = {cat: Counter() for cat in CAT_KEYS}
total_papers = 0
total_citations = 0

for dom in DOMAINS:
    total_papers += data[dom]["total_papers"]
    total_citations += data[dom]["total_citations"]
    for cat in CAT_KEYS:
        for item_name, count in data[dom][cat]["top_items"]:
            global_skills[cat][item_name] += count

print(f"CORPUS TOTALS: {total_papers:,} papers | {total_citations:,} citations\n")

print("=" * 75)
print("GLOBAL TOP 20 PER CATEGORY (CROSS-DOMAIN)")
print("=" * 75)
for cat in CAT_KEYS:
    label = data[DOMAINS[0]][cat]["label"]
    print(f"\n── {label} ──")
    for name, cnt in global_skills[cat].most_common(20):
        print(f"  {name}: {cnt}")

# ── 2. Yearly growth rates ──────────────────────────────────────────
print("\n\n" + "=" * 75)
print("YEARLY PUBLICATION TREND (2015-2025)")
print("=" * 75)
for dom in DOMAINS:
    yearly = dict(data[dom]["yearly_trend"])
    vals = []
    for y in range(2015, 2026):
        vals.append((y, yearly.get(y, yearly.get(str(y), 0))))
    print(f"\n{dom}:")
    for y, v in vals:
        bar = "█" * (v // 10) if v else ""
        print(f"  {y}: {v:>5}  {bar}")

# ── 3. Top 25 per category per domain (for the artifact) ───────────
print("\n\n" + "=" * 75)
print("EXTENDED TOP 25 PER DOMAIN × CATEGORY")
print("=" * 75)
for dom in DOMAINS:
    print(f"\n{'─'*70}")
    print(f"  {dom.upper()}")
    print(f"{'─'*70}")
    for cat in CAT_KEYS:
        items = data[dom][cat]["top_items"][:25]
        if items:
            label = data[dom][cat]["label"]
            distinct = data[dom][cat]["total_distinct"]
            total = data[dom][cat]["total_occurrences"]
            print(f"\n  [{label}] ({distinct} distinct / {total:,} uses)")
            for i, (name, cnt) in enumerate(items, 1):
                print(f"    {i:>2}. {name} — {cnt}")

# ── 4. Domain specialization signatures ────────────────────────────
print("\n\n" + "=" * 75)
print("DOMAIN SPECIALIZATION SIGNATURES")
print("=" * 75)

for dom in DOMAINS:
    r = data[dom]
    # Find items unique to this domain (appear > threshold here but rarely elsewhere)
    print(f"\n{dom}:")
    print(f"  Top Keywords: {', '.join(kw for kw, _ in r['top_keywords'][:15])}")
    print(f"  Signature AI/ML: {', '.join(n for n, _ in r['ai_ml']['top_items'][:5])}")
    print(f"  Signature GIS: {', '.join(n for n, _ in r['gis']['top_items'][:5])}")
    print(f"  Signature Lab: {', '.join(n for n, _ in r['other']['top_items'][:5])}")

print("\nPhase 2 complete.")
