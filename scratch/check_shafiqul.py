import sqlite3

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

for r in c.execute("SELECT id, employee_id, employee_name, designation, department, email FROM bau_faculty WHERE employee_name LIKE '%Shafiqul Islam%'").fetchall():
    print(r)

conn.close()
