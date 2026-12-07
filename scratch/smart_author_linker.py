import sqlite3
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
conn = sqlite3.connect("database/bau_research.db")
conn.row_factory = sqlite3.Row
c = conn.cursor()

def test_author_search(raw_name):
    # strip title
    clean = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.)\s*', '', raw_name, flags=re.IGNORECASE)
    clean = re.sub(r'\(.*?\)', '', clean).replace('-', ' ').strip()
    
    # find all matching authors
    tokens = [t.replace('.', '').strip() for t in clean.split() if len(t.replace('.', '').strip()) > 1]
    sig_tokens = [t for t in tokens if t.lower() not in ['md', 'mohammad', 'muhammad', 'most', 'mst']]
    
    clause = " AND ".join(["normalized_name LIKE ?" for _ in sig_tokens])
    params = [f"%{t.lower()}%" for t in sig_tokens]
    
    rows = c.execute(f"""
        SELECT a.id, a.name, a.normalized_name, ss.total_papers, ss.total_citations, ss.h_index
        FROM authors a
        JOIN scholar_stats ss ON a.id = ss.author_id
        WHERE {clause} AND ss.total_papers > 0
        ORDER BY ss.total_citations DESC
    """, params).fetchall()
    
    return rows

test_names = [
    "Dr. Md Tanvir Rahman",
    "Dr. KHM Nazmul Hussain Nazir",
    "Dr. S. M. Lutful Kabir",
    "Dr. A K M Anisur Rahman",
    "Dr. Md. Taohidul Islam",
    "Dr. Md. Shahiduzzaman",
    "Dr. Md. Mahmudul Hasan Sikder",
    "Dr. Kazi Rafiqul Islam",
    "Dr. Md. Mahmudul Alam",
    "Dr. Md. Rafiqul Alam",
    "Dr. Md. Abu Hadi Noor Ali Khan",
    "Dr. Md.Bahanur Rahman"
]

print("=== TESTING DISAMBIGUATION ===")
for tn in test_names:
    res = test_author_search(tn)
    print(f"\nQuery: {tn}")
    for r in res[:3]:
        print(f"  Found ID {r['id']}: {r['name']} | Papers: {r['total_papers']}, Cit: {r['total_citations']}, h: {r['h_index']}")

conn.close()
