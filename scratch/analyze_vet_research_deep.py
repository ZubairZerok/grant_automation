import sqlite3
import json
from collections import defaultdict, Counter

db_path = "database/bau_research.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Load compiled teachers
with open("scratch/vet_teachers_compiled.json", "r", encoding="utf-8") as f:
    teachers = json.load(f)

print(f"Loaded {len(teachers)} teachers.")

# Collect all author IDs
author_to_teacher = {}
all_author_ids = []
for t in teachers:
    for aid in t["matched_author_ids"]:
        author_to_teacher[aid] = t
        all_author_ids.append(aid)

q_marks = ",".join("?" for _ in all_author_ids)

# 1. Total unique papers authored by Vet faculty
vet_papers_rows = c.execute(f"""
    SELECT DISTINCT p.id, p.title, p.year, p.journal, p.citations, p.topic_slug, 
           p.summary, p.bangladesh_context, p.open_access_status, p.is_peer_reviewed
    FROM papers p
    JOIN paper_authors pa ON p.id = pa.paper_id
    WHERE pa.author_id IN ({q_marks})
""", all_author_ids).fetchall()

total_vet_papers = len(vet_papers_rows)
print(f"Total Vet Faculty Papers in DB: {total_vet_papers}")

# Yearly trend
yearly_counts = Counter()
yearly_citations = Counter()
journal_counts = Counter()
topic_counts = Counter()
open_access_counts = Counter()
total_citations = 0

vet_paper_ids = [p["id"] for p in vet_papers_rows]

for p in vet_papers_rows:
    yr = p["year"]
    cit = p["citations"] or 0
    total_citations += cit
    if yr and yr > 1970 and yr <= 2026:
        yearly_counts[yr] += 1
        yearly_citations[yr] += cit
    if p["journal"]:
        journal_counts[p["journal"]] += 1
    if p["topic_slug"]:
        topic_counts[p["topic_slug"]] += 1
    if p["open_access_status"]:
        open_access_counts[p["open_access_status"]] += 1

print(f"Total Vet Faculty Citations: {total_citations}")

# Departmental aggregation
dept_stats = defaultdict(lambda: {
    "teachers": [],
    "total_teacher_papers": 0,
    "total_teacher_citations": 0,
    "max_h_index": 0,
    "paper_ids": set(),
    "citations": 0,
    "topics": Counter(),
    "journals": Counter()
})

for t in teachers:
    dept = t["department"]
    dept_stats[dept]["teachers"].append(t)
    dept_stats[dept]["total_teacher_papers"] += t["total_papers"]
    dept_stats[dept]["total_teacher_citations"] += t["total_citations"]
    if t["h_index"] > dept_stats[dept]["max_h_index"]:
        dept_stats[dept]["max_h_index"] = t["h_index"]
    
    # get papers for this teacher
    if t["matched_author_ids"]:
        qm = ",".join("?" for _ in t["matched_author_ids"])
        p_rows = c.execute(f"""
            SELECT DISTINCT p.id, p.citations, p.topic_slug, p.journal
            FROM papers p
            JOIN paper_authors pa ON p.id = pa.paper_id
            WHERE pa.author_id IN ({qm})
        """, t["matched_author_ids"]).fetchall()
        for pr in p_rows:
            dept_stats[dept]["paper_ids"].add(pr["id"])
            if pr["topic_slug"]:
                dept_stats[dept]["topics"][pr["topic_slug"]] += 1
            if pr["journal"]:
                dept_stats[dept]["journals"][pr["journal"]] += 1

# Top 25 papers overall
top_papers = c.execute(f"""
    SELECT DISTINCT p.id, p.title, p.year, p.journal, p.citations, p.topic_slug, p.summary
    FROM papers p
    JOIN paper_authors pa ON p.id = pa.paper_id
    WHERE pa.author_id IN ({q_marks})
    ORDER BY p.citations DESC
    LIMIT 25
""", all_author_ids).fetchall()

top_papers_list = []
for p in top_papers:
    # get author names
    a_rows = c.execute("""
        SELECT a.name FROM authors a
        JOIN paper_authors pa ON a.id = pa.author_id
        WHERE pa.paper_id = ?
        ORDER BY pa.position ASC
    """, (p["id"],)).fetchall()
    author_names = [ar["name"] for ar in a_rows]

    top_papers_list.append({
        "id": p["id"],
        "title": p["title"],
        "year": p["year"],
        "journal": p["journal"],
        "citations": p["citations"],
        "topic_slug": p["topic_slug"],
        "summary": p["summary"],
        "authors": author_names[:5]
    })

# Commercialization opportunities linked to vet papers
comm_opps = []
if vet_paper_ids:
    chunk_size = 500
    for i in range(0, min(len(vet_paper_ids), 3000), chunk_size):
        chunk = vet_paper_ids[i:i+chunk_size]
        qm = ",".join("?" for _ in chunk)
        co_rows = c.execute(f"""
            SELECT co.type, co.idea, co.target_customers, co.revenue_model, co.feasibility, co.impact, p.title
            FROM commercialization_opps co
            JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
            JOIN papers p ON cop.paper_id = p.id
            WHERE cop.paper_id IN ({qm})
            LIMIT 100
        """, chunk).fetchall()
        for cor in co_rows:
            comm_opps.append({
                "type": cor["type"],
                "idea": cor["idea"],
                "target_customers": cor["target_customers"],
                "revenue_model": cor["revenue_model"],
                "feasibility": cor["feasibility"],
                "impact": cor["impact"],
                "paper_title": cor["title"]
            })

# Statistical methods in vet papers
stat_methods = Counter()
if vet_paper_ids:
    chunk = vet_paper_ids[:2000]
    qm = ",".join("?" for _ in chunk)
    sm_rows = c.execute(f"""
        SELECT method_name, category, count(*) as cnt
        FROM statistical_methods
        WHERE paper_id IN ({qm})
        GROUP BY method_name, category
        ORDER BY cnt DESC
        LIMIT 30
    """, chunk).fetchall()
    for smr in sm_rows:
        stat_methods[f"{smr['method_name']} ({smr['category']})"] = smr["cnt"]

# Format departmental summaries
departments_summary = {}
for dept, data in dept_stats.items():
    # sort teachers by citations desc
    sorted_teachers = sorted(data["teachers"], key=lambda x: (x["total_citations"], x["total_papers"]), reverse=True)
    departments_summary[dept] = {
        "faculty_count": len(sorted_teachers),
        "unique_papers": len(data["paper_ids"]),
        "total_citations": sum(t["total_citations"] for t in sorted_teachers),
        "max_h_index": data["max_h_index"],
        "top_teachers": [
            {
                "name": t["raw_name"],
                "designation": t["designation"],
                "papers": t["total_papers"],
                "citations": t["total_citations"],
                "h_index": t["h_index"],
                "velocity": t["velocity"],
                "top_paper": t["top_papers"][0]["title"] if t["top_papers"] else "N/A"
            }
            for t in sorted_teachers[:5]
        ],
        "all_teachers": [
            {
                "name": t["raw_name"],
                "designation": t["designation"],
                "email": t["email"],
                "papers": t["total_papers"],
                "citations": t["total_citations"],
                "h_index": t["h_index"],
                "i10_index": t["i10_index"],
                "velocity": t["velocity"],
                "years_active": f"{t['first_year'] or '?'}-{t['last_year'] or '?'}",
                "top_paper": t["top_papers"][0]["title"] if t["top_papers"] else "N/A"
            }
            for t in sorted_teachers
        ],
        "top_topics": data["topics"].most_common(8),
        "top_journals": data["journals"].most_common(8)
    }

results = {
    "total_faculty": len(teachers),
    "total_unique_papers": total_vet_papers,
    "total_citations": total_citations,
    "yearly_trend": sorted(yearly_counts.items()),
    "yearly_citations": sorted(yearly_citations.items()),
    "top_journals": journal_counts.most_common(25),
    "top_topics": topic_counts.most_common(25),
    "open_access": dict(open_access_counts),
    "departments": departments_summary,
    "top_papers_overall": top_papers_list,
    "commercialization_sample": comm_opps[:25],
    "top_statistical_methods": stat_methods.most_common(20)
}

with open("scratch/vet_research_deep_analysis.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("Saved deep analysis successfully to scratch/vet_research_deep_analysis.json.")
conn.close()
