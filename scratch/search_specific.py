import sqlite3

conn = sqlite3.connect('database/bau_research.db')
c = conn.cursor()

def search(q):
    print(f"=== Search: {q} ===")
    for r in c.execute("SELECT a.id, a.name, ss.total_papers, ss.total_citations FROM authors a JOIN scholar_stats ss ON a.id = ss.author_id WHERE a.name LIKE ? ORDER BY ss.total_citations DESC LIMIT 5", (f"%{q}%",)).fetchall():
        print(f"  ID:{r[0]} | {r[1]} | Papers:{r[2]} | Cit:{r[3]}")

for term in ["Nazir", "Bahanur", "Rafiqul Islam", "Alimul", "Shahidur", "Eliusur", "Iqramul", "Zahorul", "Sikder"]:
    search(term)

conn.close()
