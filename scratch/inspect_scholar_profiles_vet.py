import sqlite3

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

# Query scholar_profiles for Vet departments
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

print("=== VET FACULTY IN SCHOLAR_PROFILES ===")
for vd in vet_depts:
    rows = c.execute("""
        SELECT sp.author_id, a.name, sp.designation, sp.department, sp.email,
               ss.total_papers, ss.total_citations, ss.h_index, ss.i10_index, ss.velocity_score
        FROM scholar_profiles sp
        JOIN authors a ON sp.author_id = a.id
        LEFT JOIN scholar_stats ss ON sp.author_id = ss.author_id
        WHERE sp.department = ?
        ORDER BY ss.total_citations DESC
    """, (vd,)).fetchall()
    print(f"\n{vd}: {len(rows)} faculty members")
    for r in rows:
        print(f"  ID:{r[0]} | {r[1]} ({r[2]}) | Papers:{r[5]} | Cit:{r[6]} | h:{r[7]} | {r[4]}")

conn.close()
