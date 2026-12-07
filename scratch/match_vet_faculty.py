import sqlite3
import json

db_path = "database/bau_research.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

# 8 departments
vet_depts = [
    "Anatomy and Histology",
    "Department of Microbiology and Hygiene",
    "Physiology",
    "Pharmacology",
    "Department of Parasitology",
    "Pathology",
    "Medicine",
    "Department of Surgery and Obstetrics"
]

print("=== VET FACULTY BY DEPARTMENT ===")
dept_counts = {}
all_vet_faculty = []

for dept in vet_depts:
    rows = c.execute("SELECT id, employee_id, employee_name, designation, department, email FROM bau_faculty WHERE department = ?", (dept,)).fetchall()
    print(f"\nDepartment: {dept} ({len(rows)} teachers)")
    dept_counts[dept] = len(rows)
    for r in rows:
        all_vet_faculty.append(r)
        print(f"  [{r[3]}] {r[2]} | {r[5]}")

print(f"\nTotal Vet Teachers in bau_faculty: {len(all_vet_faculty)}")

# Check matching with authors table
print("\n=== MATCHING WITH AUTHORS TABLE ===")
matched = 0
unmatched = []

for f in all_vet_faculty:
    f_id, emp_id, name, desig, dept, email = f
    # Try exact match or normalized match or LIKE
    # First check author by name
    clean_name = name.replace("Dr. ", "").replace("Prof. ", "").replace("Professor ", "").replace("Mr. ", "").replace("Mrs. ", "").replace("Ms. ", "").strip()
    # Strip (Study leave) etc
    if "(" in clean_name:
        clean_name = clean_name.split("(")[0].strip()
    
    # Try match
    res = c.execute("""
        SELECT a.id, a.name, a.normalized_name, s.total_papers, s.total_citations, s.h_index, s.i10_index, s.first_pub_year, s.last_pub_year
        FROM authors a
        LEFT JOIN scholar_stats s ON a.id = s.author_id
        WHERE a.name LIKE ? OR a.normalized_name LIKE ?
        ORDER BY s.total_papers DESC
    """, (f"%{clean_name}%", f"%{clean_name.lower()}%")).fetchall()
    
    if res:
        matched += 1
    else:
        unmatched.append((name, dept))

print(f"Direct/loose match found for {matched} / {len(all_vet_faculty)} teachers.")
if unmatched:
    print(f"Unmatched ({len(unmatched)}):")
    for u in unmatched:
        print(" ", u)

conn.close()
