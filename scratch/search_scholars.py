import sqlite3

def main():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    
    print("Total authors:", conn.execute("SELECT COUNT(*) FROM authors").fetchone()[0])
    print("Total authors with is_bau_faculty=1:", conn.execute("SELECT COUNT(*) FROM authors WHERE is_bau_faculty=1").fetchone()[0])
    print("Total authors with is_bau_faculty=0:", conn.execute("SELECT COUNT(*) FROM authors WHERE is_bau_faculty=0").fetchone()[0])
    print("Total faculty in bau_faculty:", conn.execute("SELECT COUNT(*) FROM bau_faculty").fetchone()[0])
    
    print("\n--- SAMPLE FACULTY FROM bau_faculty ---")
    for r in conn.execute("SELECT * FROM bau_faculty LIMIT 10").fetchall():
        print(dict(r))
        
    print("\n--- MATCHING AUTHORS TO FACULTY BY NAME ---")
    # Let's see if we can match any authors to bau_faculty
    query = """
        SELECT a.name as author_name, f.employee_name, f.designation, f.department, ss.total_citations, ss.h_index
        FROM authors a
        JOIN scholar_stats ss ON a.id = ss.author_id
        JOIN bau_faculty f ON (
            a.normalized_name = LOWER(REPLACE(REPLACE(f.employee_name, '.', ''), ' ', ''))
            OR a.name LIKE '%' || f.employee_name || '%'
            OR f.employee_name LIKE '%' || a.name || '%'
        )
        ORDER BY ss.total_citations DESC
        LIMIT 20
    """
    for r in conn.execute(query).fetchall():
        try:
            print(f"Auth: {r['author_name']} | Fac: {r['employee_name']} | Dept: {r['department']} | Citations: {r['total_citations']} | h-index: {r['h_index']}")
        except Exception as e:
            print("Encoding error printing row")

if __name__ == '__main__':
    main()
