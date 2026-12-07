import sqlite3
import json

db_path = "database/bau_research.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

print("=== TABLES AND COUNTS ===")
tables = [row[0] for row in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
for t in tables:
    try:
        cnt = c.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
        print(f"{t}: {cnt}")
    except Exception as e:
        print(f"{t}: error ({e})")

print("\n=== VET DEPARTMENTS IN BAU FACULTY ===")
vet_depts = [
    "Anatomy and Histology",
    "Department of Microbiology and Hygiene",
    "Microbiology and Hygiene",
    "Physiology",
    "Pharmacology",
    "Department of Parasitology",
    "Parasitology",
    "Pathology",
    "Medicine",
    "Department of Surgery and Obstetrics",
    "Surgery and Obstetrics"
]

q = f"SELECT id, employee_id, employee_name, designation, department, email FROM bau_faculty WHERE " + " OR ".join([f"department LIKE '%{d}%'" for d in ["Anatomy", "Microbiology", "Physiology", "Pharmacology", "Parasitology", "Pathology", "Medicine", "Surgery"]])
faculty_members = c.execute(q).fetchall()
print(f"Total Vet Faculty Members Found: {len(faculty_members)}")
for f in faculty_members[:10]:
    print(f)

conn.close()
