import json

with open("scratch/resolved_105_vet_teachers.json", "r", encoding="utf-8") as f:
    teachers = json.load(f)

depts = {}
for t in teachers:
    d = t["department"]
    if d not in depts:
        depts[d] = []
    depts[d].append(t)

print("=== RESOLVED 105 TEACHERS STATS ===")
total_p = 0
total_c = 0
with_papers = 0

for d, tlist in depts.items():
    print(f"\n==========================================")
    print(f"DEPARTMENT: {d} ({len(tlist)} faculty members)")
    print(f"==========================================")
    for t in sorted(tlist, key=lambda x: x["citations"], reverse=True):
        total_p += t["papers"]
        total_c += t["citations"]
        if t["papers"] > 0:
            with_papers += 1
        print(f"  * {t['name']} | {t['designation']} | {t['papers']} papers | {t['citations']} cit | h:{t['h_index']} | {t['email']}")
        if t["top_papers"]:
            top = t["top_papers"][0]
            print(f"    -> Top: \"{top['title'][:80]}...\" ({top['citations']} cit, {top['year']})")

print(f"\nTeachers with matched papers: {with_papers} / {len(teachers)}")
