import sqlite3
import json
import re
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')

db_path = "database/bau_research.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
c = conn.cursor()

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

# Manual alias mappings for difficult/abbreviated names
manual_aliases = {
    "Dr. KHM Nazmul Hussain Nazir": ["Nazmul Hussain Nazir", "K. H. M. Nazmul Hussain Nazir", "KHM Nazir"],
    "Dr. Md.Bahanur Rahman": ["Bahanur Rahman", "Md. Bahanur Rahman", "M. B. Rahman"],
    "Dr. Md Tanvir Rahman": ["Md. Tanvir Rahman", "Tanvir Rahman", "M. T. Rahman"],
    "Dr. S. M. Lutful Kabir": ["S. M. Lutful Kabir", "SM Lutful Kabir", "Lutful Kabir"],
    "Dr. A K M Anisur Rahman": ["A. K. M. Anisur Rahman", "AKM Anisur Rahman", "Anisur Rahman"],
    "Dr. Md. Taohidul Islam": ["Md. Taohidul Islam", "Taohidul Islam", "M. T. Islam"],
    "Dr. Md. Mahmudul Hasan Sikder": ["Mahmudul Hasan Sikder", "Md. Mahmudul Hasan Sikder", "M. H. Sikder"],
    "Dr. Kazi Rafiqul Islam": ["Kazi Rafiqul Islam", "K. R. Islam", "Rafiqul Islam"],
    "Dr. Md. Zahorul Islam": ["Md. Zahorul Islam", "Zahorul Islam", "M. Z. Islam"],
    "Dr. Md. Shahiduzzaman": ["M. Shahiduzzaman", "Md. Shahiduzzaman", "Shahiduzzaman"],
    "Dr. Md. Abu Hadi Noor Ali Khan": ["Md. Abu Hadi Noor Ali Khan", "Abu Hadi Noor Ali Khan"],
    "Dr. Mohammad Musharraf Uddin Bhuiyan": ["Mohammad Musharraf Uddin Bhuiyan", "M. M. U. Bhuiyan", "Musharraf Uddin Bhuiyan"],
    "Dr. Md. Rafiqul Alam": ["Md. Rafiqul Alam", "Rafiqul Alam", "M. R. Alam"],
    "Dr. Md. Mahmudul Alam": ["Md. Mahmudul Alam", "Mahmudul Alam", "M. M. Alam"],
    "Dr. Md. Mizanur Rahman": ["Md. Mizanur Rahman", "Mizanur Rahman", "M. M. Rahman"],
    "Dr. Mohammad Eliusur Rahman Bhuiyan": ["Mohammad Eliusur Rahman Bhuiyan", "Eliusur Rahman Bhuiyan", "M. E. R. Bhuiyan"],
    "Dr. Md. Iqramul Haque": ["Md. Iqramul Haque", "Iqramul Haque", "M. I. Haque"],
    "Dr. Md. Mokbul Hossain": ["Md. Mokbul Hossain", "Mokbul Hossain", "M. M. Hossain"],
    "Dr. Md. Golzar Hossain": ["Md. Golzar Hossain", "Golzar Hossain", "M. G. Hossain"],
    "Dr. Anisuzzaman -": ["Md Anisuzzaman", "Anisuzzaman", "M. Anisuzzaman"],
    "Dr. Md. Amimul Ehsan": ["Md. Amimul Ehsan", "Amimul Ehsan", "M. A. Ehsan"],
    "Dr. Md. Siddiqur Rahman": ["Md. Siddiqur Rahman", "Siddiqur Rahman", "M. S. Rahman"],
    "Dr. Md. Mahbub Alam": ["Md. Mahbub Alam", "Mahbub Alam", "M. M. Alam"],
    "Dr. Md. Aminul Islam": ["Md. Aminul Islam", "Aminul Islam", "M. A. Islam"],
    "Dr. Mohammad Zahangir Alam": ["Mohammad Zahangir Alam", "Zahangir Alam", "M. Z. Alam"],
    "Dr. Md. Abdul Alim": ["Md. Abdul Alim", "Abdul Alim", "M. A. Alim"],
    "Dr. MD Hasanuzzaman TALUKDER": ["MD Hasanuzzaman TALUKDER", "Hasanuzzaman Talukder", "M. H. Talukder"],
    "Dr. Md. Alimul Islam": ["Md. Alimul Islam", "Alimul Islam", "M. A. Islam"],
    "Dr. Md. Shahidur Rahman Khan": ["Md. Shahidur Rahman Khan", "Shahidur Rahman Khan", "M. S. R. Khan"]
}

def clean_name(raw):
    n = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.)\s*', '', raw, flags=re.IGNORECASE)
    n = re.sub(r'\(.*?\)', '', n)
    n = n.replace('-', ' ').strip()
    return n

all_teachers_resolved = []
author_ids_by_dept = defaultdict(set)

for dept_raw, code, dept_name in vet_depts:
    facs = c.execute("SELECT id, employee_id, employee_name, designation, department, email FROM bau_faculty WHERE department = ?", (dept_raw,)).fetchall()
    
    for f in facs:
        raw_name = f["employee_name"]
        desig = f["designation"]
        email = f["email"]
        c_name = clean_name(raw_name)
        
        # Candidates list
        matched_candidates = []
        
        # Check manual aliases first
        if raw_name in manual_aliases:
            for alias in manual_aliases[raw_name]:
                rows = c.execute("""
                    SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index, ss.i10_index, ss.velocity_score, ss.first_pub_year, ss.last_pub_year
                    FROM authors a
                    JOIN scholar_stats ss ON a.id = ss.author_id
                    WHERE a.name LIKE ? OR a.normalized_name = ?
                """, (f"%{alias}%", alias.lower())).fetchall()
                for r in rows:
                    if r["total_papers"] > 0:
                        matched_candidates.append(r)
        
        # If no match from manual aliases, do general search
        if not matched_candidates:
            # try normalized match
            norm = c_name.lower().replace('.', '').strip()
            rows = c.execute("""
                SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index, ss.i10_index, ss.velocity_score, ss.first_pub_year, ss.last_pub_year
                FROM authors a
                JOIN scholar_stats ss ON a.id = ss.author_id
                WHERE a.normalized_name = ? AND ss.total_papers > 0
            """, (norm,)).fetchall()
            matched_candidates.extend(rows)
            
        if not matched_candidates:
            # token search
            parts = [p.replace('.', '').strip() for p in c_name.split() if len(p.replace('.', '').strip()) > 1]
            sig_parts = [p for p in parts if p.lower() not in ['md', 'mohammad', 'muhammad', 'most', 'mst', 'ahmed', 'hossain', 'islam', 'rahman', 'akter', 'khatun', 'khan']]
            if not sig_parts:
                sig_parts = parts[-2:] if len(parts) >= 2 else parts
            
            clause = " AND ".join(["normalized_name LIKE ?" for _ in sig_parts])
            params = [f"%{p.lower()}%" for p in sig_parts]
            rows = c.execute(f"""
                SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index, ss.i10_index, ss.velocity_score, ss.first_pub_year, ss.last_pub_year
                FROM authors a
                JOIN scholar_stats ss ON a.id = ss.author_id
                WHERE {clause} AND ss.total_papers > 0
                ORDER BY ss.total_citations DESC
            """, params).fetchall()
            matched_candidates.extend(rows)

        # Pick best candidate or aggregate
        best = None
        if matched_candidates:
            # Deduplicate by id and sort by citations desc
            uniq = {cand["id"]: cand for cand in matched_candidates}
            # For common names, filter out clearly non-vet papers if possible, or pick the best candidate
            sorted_cands = sorted(uniq.values(), key=lambda x: (x["total_citations"], x["total_papers"]), reverse=True)
            
            # For specific authors like "Mr. Md. Rafiqul Islam (Assistant Professor in Anatomy)",
            # avoid taking the 338-paper Agronomy professor who has 9411 citations!
            if raw_name == "Mr. Md. Rafiqul Islam" and desig == "Assistant Professor":
                # Find the one with fewer papers or specific anatomy affiliation
                cand_sub = [cand for cand in sorted_cands if cand["total_papers"] < 100]
                best = cand_sub[0] if cand_sub else sorted_cands[-1]
            else:
                best = sorted_cands[0]

        if best and best["total_papers"] > 0:
            aid = best["id"]
            author_ids_by_dept[dept_name].add(aid)
            
            # fetch top papers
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

            all_teachers_resolved.append({
                "raw_name": raw_name,
                "clean_name": c_name,
                "designation": desig,
                "department": dept_name,
                "dept_code": code,
                "email": email,
                "author_id": aid,
                "author_name": best["name"],
                "papers": best["total_papers"],
                "citations": best["total_citations"],
                "h_index": best["h_index"],
                "i10_index": best["i10_index"],
                "velocity": best["velocity_score"],
                "active_years": f"{best['first_pub_year'] or '?'}-{best['last_pub_year'] or '?'}",
                "top_papers": top_p
            })
        else:
            all_teachers_resolved.append({
                "raw_name": raw_name,
                "clean_name": c_name,
                "designation": desig,
                "department": dept_name,
                "dept_code": code,
                "email": email,
                "author_id": None,
                "author_name": None,
                "papers": 0,
                "citations": 0,
                "h_index": 0,
                "i10_index": 0,
                "velocity": 0.0,
                "active_years": "N/A",
                "top_papers": []
            })

print(f"Master resolution complete. Total teachers: {len(all_teachers_resolved)}")
with open("scratch/master_vet_resolved_teachers.json", "w", encoding="utf-8") as f:
    json.dump(all_teachers_resolved, f, indent=2, ensure_ascii=False)

# Departmental summary
dept_summaries = {}
for dept_raw, code, dept_name in vet_depts:
    t_in_dept = [t for t in all_teachers_resolved if t["department"] == dept_name]
    t_with_papers = [t for t in t_in_dept if t["papers"] > 0]
    total_cit = sum(t["citations"] for t in t_in_dept)
    total_pap = sum(t["papers"] for t in t_in_dept)
    max_h = max([t["h_index"] for t in t_in_dept], default=0)
    
    # Unique papers published by this department's author IDs
    aids = list(author_ids_by_dept[dept_name])
    dept_unique_papers = 0
    if aids:
        qm = ",".join("?" for _ in aids)
        dept_unique_papers = c.execute(f"SELECT count(DISTINCT paper_id) FROM paper_authors WHERE author_id IN ({qm})", aids).fetchone()[0]

    dept_summaries[dept_name] = {
        "dept_code": code,
        "faculty_count": len(t_in_dept),
        "teachers_with_papers": len(t_with_papers),
        "total_papers_attributed": total_pap,
        "unique_papers": dept_unique_papers,
        "total_citations": total_cit,
        "max_h_index": max_h,
        "professors": len([t for t in t_in_dept if "Professor" in t["designation"] and "Associate" not in t["designation"] and "Assistant" not in t["designation"]]),
        "assoc_professors": len([t for t in t_in_dept if "Associate Professor" in t["designation"]]),
        "asst_professors": len([t for t in t_in_dept if "Assistant Professor" in t["designation"]]),
        "lecturers": len([t for t in t_in_dept if "Lecturer" in t["designation"]]),
        "top_teachers": sorted(t_in_dept, key=lambda x: (x["citations"], x["papers"]), reverse=True)[:5]
    }

print("\n--- DEPT SUMMARY ---")
for d, ds in dept_summaries.items():
    print(f"{d} ({ds['dept_code']}): {ds['faculty_count']} teachers | {ds['unique_papers']} unique papers | {ds['total_citations']} citations | max h: {ds['max_h_index']}")

with open("scratch/master_dept_summaries.json", "w", encoding="utf-8") as f:
    json.dump(dept_summaries, f, indent=2, ensure_ascii=False)

conn.close()
