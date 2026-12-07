import json

with open("scratch/vet_research_deep_analysis.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("=== OVERALL METRICS ===")
print("Total Faculty (Teachers):", data["total_faculty"])
print("Total Unique Papers:", data["total_unique_papers"])
print("Total Citations:", data["total_citations"])

print("\n=== YEARLY PUBLICATION TREND (Recent 15 years) ===")
for yr, cnt in data["yearly_trend"][-15:]:
    cit = dict(data["yearly_citations"]).get(yr, 0)
    print(f"  {yr}: {cnt} papers | {cit} citations")

print("\n=== TOP 10 TOPICS ===")
for topic, cnt in data["top_topics"][:10]:
    print(f"  {topic}: {cnt} papers")

print("\n=== TOP 10 JOURNALS ===")
for j, cnt in data["top_journals"][:10]:
    print(f"  {j}: {cnt} papers")

print("\n=== DEPARTMENTS BREAKDOWN ===")
for dept_name, dinfo in data["departments"].items():
    print(f"\n[{dept_name}]")
    print(f"  Faculty Count: {dinfo['faculty_count']}")
    print(f"  Unique Papers: {dinfo['unique_papers']}")
    print(f"  Total Citations: {dinfo['total_citations']}")
    print(f"  Max h-index: {dinfo['max_h_index']}")
    print("  Top 3 Teachers:")
    for t in dinfo["top_teachers"][:3]:
        print(f"    - {t['name']} ({t['designation']}): {t['papers']} papers, {t['citations']} cit, h-index {t['h_index']}")

print("\n=== TOP 5 OVERALL PAPERS ===")
for p in data["top_papers_overall"][:5]:
    print(f"  [{p['citations']} cit, {p['year']}] {p['title']} ({p['journal']})")
