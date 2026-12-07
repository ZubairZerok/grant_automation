import sqlite3

conn = sqlite3.connect(r'D:\bau-research-engine\database\bau_research.db')
conn.row_factory = sqlite3.Row

count = conn.execute("SELECT COUNT(*) FROM bau_faculty").fetchone()[0]
print(f"Total entries in DB bau_faculty: {count}")

if count > 0:
    depts = conn.execute("SELECT department, COUNT(*) as c FROM bau_faculty GROUP BY department ORDER BY c DESC").fetchall()
    print("\n--- Departments ---")
    for row in depts:
        print(f"{row['department']}: {row['c']}")
    
    aers = conn.execute("SELECT employee_name, department FROM bau_faculty WHERE department LIKE '%Agricultural Economics%' OR department LIKE '%Agribusiness%' OR department LIKE '%Rural Sociology%' OR department LIKE '%Agricultural Finance%' OR department LIKE '%Agricultural and Applied Statistics%' ORDER BY department, employee_name").fetchall()
    print("\n--- AERS Teachers by Dept ---")
    current_dept = None
    for row in aers:
        if row['department'] != current_dept:
            current_dept = row['department']
            print(f"\n{current_dept}:")
        print(f"  - {row['employee_name']}")
else:
    print("DB is empty for bau_faculty.")
