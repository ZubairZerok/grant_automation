import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')
conn = sqlite3.connect('database/bau_research.db')
c = conn.cursor()

def search_name(term):
    print(f"=== {term} ===")
    for r in c.execute("SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index FROM authors a JOIN scholar_stats ss ON a.id = ss.author_id WHERE a.name LIKE ? AND ss.total_papers > 0 ORDER BY ss.total_citations DESC LIMIT 5", (f"%{term}%",)).fetchall():
        print(f"  ID:{r[0]} | {r[1]} | Papers:{r[2]} | Cit:{r[3]} | h:{r[4]}")

search_name("Bahanur")
search_name("M. B. Rahman")
search_name("Alimul")
search_name("Shahidur Rahman")
search_name("Eliusur")
search_name("Iqramul")
search_name("Mokbul")
search_name("Noor Ali Khan")
search_name("M. R. Alam")
search_name("Musharraf")
search_name("Zahangir Alam")
search_name("Shahiduzzaman")

conn.close()
