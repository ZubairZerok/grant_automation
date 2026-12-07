import sqlite3
import json
import re

db_path = "database/bau_research.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Vet departments
vet_depts = [
    ("Anatomy and Histology", "VAH", "Department of Anatomy and Histology"),
    ("Department of Microbiology and Hygiene", "VMH", "Department of Microbiology and Hygiene"),
    ("Physiology", "VPHY", "Department of Physiology"),
    ("Pharmacology", "VPHA", "Department of Pharmacology"),
    ("Department of Parasitology", "VPAR", "Department of Parasitology"),
    ("Pathology", "VPATH", "Department of Pathology"),
    ("Medicine", "VM", "Department of Medicine"),
    ("Department of Surgery and Obstetrics", "VSO", "Department of Surgery and Obstetrics")
]

# Clean name function
def clean_author_name(name):
    # remove Dr., Prof., etc.
    n = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.)\s*', '', name, flags=re.IGNORECASE)
    # remove parenthetical info like (Study leave)
    n = re.sub(r'\(.*?\)', '', n)
    # remove trailing punctuation
    n = n.replace('-', '').strip()
    return n

teachers_data = []
all_matched_author_ids = set()

for dept_raw, code, dept_name in vet_depts:
    fac_rows = c.execute("SELECT id, employee_id, employee_name, designation, department, email FROM bau_faculty WHERE department = ?", (dept_raw,)).fetchall()
    
    for f in fac_rows:
        raw_name = f["employee_name"]
        desig = f["designation"]
        c_name = clean_author_name(raw_name)
        
        # Search author in authors table
        # We search by exact normalized name or tokens
        tokens = [t for t in c_name.split() if len(t) > 2]
        
        # Look for matching author
        author_matches = []
        if len(tokens) >= 2:
            like_clause = " AND ".join(["name LIKE ?" for _ in tokens])
            params = [f"%{t}%" for t in tokens]
            rows = c.execute(f"SELECT id, name, normalized_name FROM authors WHERE {like_clause}", params).fetchall()
            for r in rows:
                author_matches.append(r)
        
        # Fallback if no match
        if not author_matches:
            rows = c.execute("SELECT id, name, normalized_name FROM authors WHERE name LIKE ?", (f"%{c_name}%",)).fetchall()
            for r in rows:
                author_matches.append(r)
        
        # Get scholar stats for matched authors
        best_author = None
        max_papers = -1
        total_p = 0
        total_c = 0
        h_idx = 0
        i10_idx = 0
        vel = 0.0
        comm_score = 0.0
        first_yr = None
        last_yr = None
        matched_ids = []

        for am in author_matches:
            aid = am["id"]
            stat = c.execute("SELECT * FROM scholar_stats WHERE author_id = ?", (aid,)).fetchone()
            if stat:
                matched_ids.append(aid)
                all_matched_author_ids.add(aid)
                # pick the one with most papers
                if stat["total_papers"] > max_papers:
                    max_papers = stat["total_papers"]
                    best_author = am
                    total_p = stat["total_papers"]
                    total_c = stat["total_citations"]
                    h_idx = stat["h_index"]
                    i10_idx = stat["i10_index"]
                    vel = stat["velocity_score"]
                    comm_score = stat["commercial_impact_score"]
                    first_yr = stat["first_pub_year"]
                    last_yr = stat["last_pub_year"]
        
        # If multiple matched author IDs belonging to the same person, we can aggregate or take best
        # Let's also fetch top 3 papers for this teacher
        top_papers = []
        if matched_ids:
            q_marks = ",".join("?" for _ in matched_ids)
            p_rows = c.execute(f"""
                SELECT DISTINCT p.id, p.title, p.year, p.journal, p.citations, p.topic_slug
                FROM papers p
                JOIN paper_authors pa ON p.id = pa.paper_id
                WHERE pa.author_id IN ({q_marks})
                ORDER BY p.citations DESC
                LIMIT 3
            """, matched_ids).fetchall()
            for pr in p_rows:
                top_papers.append({
                    "id": pr["id"],
                    "title": pr["title"],
                    "year": pr["year"],
                    "journal": pr["journal"],
                    "citations": pr["citations"],
                    "topic_slug": pr["topic_slug"]
                })

        teachers_data.append({
            "faculty_db_id": f["id"],
            "raw_name": raw_name,
            "clean_name": c_name,
            "designation": desig,
            "department": dept_name,
            "dept_code": code,
            "email": f["email"],
            "matched_author_ids": matched_ids,
            "total_papers": total_p,
            "total_citations": total_c,
            "h_index": h_idx,
            "i10_index": i10_idx,
            "velocity": vel,
            "commercial_impact_score": comm_score,
            "first_year": first_yr,
            "last_year": last_yr,
            "top_papers": top_papers
        })

print(f"Compiled data for {len(teachers_data)} teachers.")
print(f"Total unique matched author IDs: {len(all_matched_author_ids)}")

# Save to scratch
with open("scratch/vet_teachers_compiled.json", "w", encoding="utf-8") as f:
    json.dump(teachers_data, f, indent=2, ensure_ascii=False)

conn.close()
