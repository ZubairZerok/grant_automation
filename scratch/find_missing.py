import sqlite3

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

from build_clean_vet_dataset import exact_mapping

all_names = [r[0] for r in c.execute("SELECT employee_name FROM bau_faculty WHERE department IN ('Anatomy and Histology', 'Department of Microbiology and Hygiene', 'Physiology', 'Pharmacology', 'Department of Parasitology', 'Pathology', 'Medicine', 'Department of Surgery and Obstetrics')").fetchall()]

missing = [n for n in all_names if n not in exact_mapping]
print("Missing from exact_mapping:", missing)

conn.close()
