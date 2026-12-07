import sqlite3
conn = sqlite3.connect(r'D:\bau-research-engine\database\bau_research.db')
conn.row_factory = sqlite3.Row

teachers = conn.execute('''
    SELECT a.id, a.name, sp.department 
    FROM authors a 
    JOIN scholar_profiles sp ON a.id = sp.author_id 
    WHERE sp.is_bau = 1 AND sp.department IN (
        'Department of Anatomy and Histology',
        'Department of Fisheries Biology and Genetics',
        'Department of Agronomy',
        'Department of Genetics and Plant Breeding',
        'Department of Biochemistry and Molecular Biology'
    )
    GROUP BY sp.department
''').fetchall()

for t in teachers:
    print(f"{t['name']} ({t['department']}) : /scholars/{t['id']}")
