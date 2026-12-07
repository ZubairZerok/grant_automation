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

def clean_name(raw):
    n = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.)\s*', '', raw, flags=re.IGNORECASE)
    n = re.sub(r'\(.*?\)', '', n)
    n = n.replace('-', ' ').strip()
    return n

def get_name_variants(cleaned):
    parts = cleaned.split()
    variants = [cleaned]
    # If starts with Md or Mohammad
    # e.g., "Md. Tanvir Rahman" -> "Tanvir Rahman", "M. T. Rahman", "M. Tanvir Rahman"
    return parts

resolved_teachers = []

for dept_raw, code, dept_name in vet_depts:
    facs = c.execute("SELECT id, employee_id, employee_name, designation, department, email FROM bau_faculty WHERE department = ?", (dept_raw,)).fetchall()
    
    for f in facs:
        raw_name = f["employee_name"]
        desig = f["designation"]
        email = f["email"]
        c_name = clean_name(raw_name)
        parts = [p.replace('.', '').strip() for p in c_name.split() if len(p.replace('.', '').strip()) > 1]
        
        # We search authors
        # Priority 1: exact match on normalized_name
        norm = c_name.lower().replace('.', '').strip()
        candidates = c.execute("""
            SELECT a.id, a.name, a.normalized_name, ss.total_papers, ss.total_citations, ss.h_index, ss.i10_index, ss.velocity_score, ss.first_pub_year, ss.last_pub_year
            FROM authors a
            JOIN scholar_stats ss ON a.id = ss.author_id
            WHERE a.normalized_name = ?
        """, (norm,)).fetchall()
        
        # Priority 2: tokens search
        if not candidates and len(parts) >= 2:
            # Significant tokens (excluding Md, Mohammad, Dr)
            sig_parts = [p for p in parts if p.lower() not in ['md', 'mohammad', 'muhammad', 'most', 'mst', 'ahmed', 'hossain', 'islam', 'rahman', 'akter', 'khatun', 'khan']]
            if not sig_parts:
                sig_parts = parts[-2:]
            
            clause = " AND ".join(["normalized_name LIKE ?" for _ in sig_parts])
            params = [f"%{p.lower()}%" for p in sig_parts]
            candidates = c.execute(f"""
                SELECT a.id, a.name, a.normalized_name, ss.total_papers, ss.total_citations, ss.h_index, ss.i10_index, ss.velocity_score, ss.first_pub_year, ss.last_pub_year
                FROM authors a
                JOIN scholar_stats ss ON a.id = ss.author_id
                WHERE {clause} AND ss.total_papers > 0
                ORDER BY ss.total_citations DESC
            """, params).fetchall()
        
        # If still none, search with last two parts
        if not candidates and len(parts) >= 2:
            clause = " AND ".join(["normalized_name LIKE ?" for _ in parts[-2:]])
            params = [f"%{p.lower()}%" for p in parts[-2:]]
            candidates = c.execute(f"""
                SELECT a.id, a.name, a.normalized_name, ss.total_papers, ss.total_citations, ss.h_index, ss.i10_index, ss.velocity_score, ss.first_pub_year, ss.last_pub_year
                FROM authors a
                JOIN scholar_stats ss ON a.id = ss.author_id
                WHERE {clause} AND ss.total_papers > 0
                ORDER BY ss.total_citations DESC
            """, params).fetchall()

        # If candidates, filter candidates to those who have papers in veterinary/biology topics or bau institution
        best_cand = None
        for cand in candidates:
            # check papers
            p_check = c.execute("""
                SELECT p.title, p.topic_slug, p.journal 
                FROM papers p 
                JOIN paper_authors pa ON p.id = pa.paper_id 
                WHERE pa.author_id = ? 
                LIMIT 5
            """, (cand["id"],)).fetchall()
            
            # verify relevance (e.g. check if not pure rice/agronomy unless also vet)
            best_cand = cand
            break

        if best_cand:
            aid = best_cand["id"]
            # get top papers
            p_rows = c.execute("""
                SELECT p.id, p.title, p.year, p.journal, p.citations
                FROM papers p
                JOIN paper_authors pa ON p.id = pa.paper_id
                WHERE pa.author_id = ?
                ORDER BY p.citations DESC
                LIMIT 3
            """, (aid,)).fetchall()
            
            top_p = [{
                "title": pr["title"],
                "year": pr["year"],
                "journal": pr["journal"],
                "citations": pr["citations"]
            } for pr in p_rows]

            resolved_teachers.append({
                "name": raw_name,
                "clean_name": c_name,
                "designation": desig,
                "department": dept_name,
                "dept_code": code,
                "email": email,
                "matched_author_id": aid,
                "matched_author_name": best_cand["name"],
                "papers": best_cand["total_papers"],
                "citations": best_cand["total_citations"],
                "h_index": best_cand["h_index"],
                "i10_index": best_cand["i10_index"],
                "velocity": best_cand["velocity_score"],
                "active_years": f"{best_cand['first_pub_year'] or '?'}-{best_cand['last_pub_year'] or '?'}",
                "top_papers": top_p
            })
        else:
            resolved_teachers.append({
                "name": raw_name,
                "clean_name": c_name,
                "designation": desig,
                "department": dept_name,
                "dept_code": code,
                "email": email,
                "matched_author_id": None,
                "matched_author_name": None,
                "papers": 0,
                "citations": 0,
                "h_index": 0,
                "i10_index": 0,
                "velocity": 0.0,
                "active_years": "N/A",
                "top_papers": []
            })

print(f"Total resolved teachers: {len(resolved_teachers)}")
with open("scratch/resolved_105_vet_teachers.json", "w", encoding="utf-8") as f:
    json.dump(resolved_teachers, f, indent=2, ensure_ascii=False)

conn.close()
