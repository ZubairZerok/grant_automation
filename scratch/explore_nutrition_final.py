import sqlite3
import json

def main():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    
    # 1. Top Authors in Animal and Ruminant Nutrition
    print("=== TOP AUTHORS IN ANIMAL/RUMINANT NUTRITION ===")
    query_authors = """
        SELECT a.id, a.name, a.is_bau_faculty,
               COUNT(p.id) as paper_count,
               SUM(p.citations) as total_citations,
               ss.h_index
        FROM authors a
        JOIN paper_authors pa ON a.id = pa.author_id
        JOIN papers p ON pa.paper_id = p.id
        LEFT JOIN scholar_stats ss ON a.id = ss.author_id
        WHERE p.topic_slug IN ('animal_nutrition', 'ruminant_nutrition')
        GROUP BY a.id, a.name, a.is_bau_faculty
        ORDER BY total_citations DESC, paper_count DESC
        LIMIT 25
    """
    for i, auth in enumerate(conn.execute(query_authors).fetchall(), 1):
        is_faculty = "BAU Faculty/Linked" if auth['is_bau_faculty'] == 1 else "External/Other"
        # Let's see if we can get designation and department if matched in bau_faculty
        fac_detail = conn.execute("SELECT designation, department FROM bau_faculty WHERE author_id = ?", (auth['id'],)).fetchone()
        fac_str = ""
        if fac_detail:
            fac_str = f" ({fac_detail['designation']}, {fac_detail['department']})"
        print(f"{i}. Name: {auth['name']} | Status: {is_faculty}{fac_str} | Papers in Topic: {auth['paper_count']} | Citations in Topic: {auth['total_citations']} | h-index: {auth['h_index']}")

    # Let's also look at all authors with the highest citations whose primary field is animal/ruminant nutrition
    print("\n=== TOP SCHOLARS WHO HAVE ANIMAL/RUMINANT NUTRITION AS THEIR PRIMARY CITATION/PAPER DRIVER ===")
    query_all = """
        SELECT a.id, a.name, a.is_bau_faculty, ss.total_papers, ss.total_citations, ss.h_index
        FROM authors a
        JOIN scholar_stats ss ON a.id = ss.author_id
        WHERE a.id IN (
            SELECT DISTINCT pa.author_id
            FROM paper_authors pa
            JOIN papers p ON pa.paper_id = p.id
            WHERE p.topic_slug IN ('animal_nutrition', 'ruminant_nutrition')
        )
        ORDER BY ss.total_citations DESC
        LIMIT 15
    """
    for i, auth in enumerate(conn.execute(query_all).fetchall(), 1):
        is_faculty = "BAU Faculty/Linked" if auth['is_bau_faculty'] == 1 else "External/Other"
        fac_detail = conn.execute("SELECT designation, department FROM bau_faculty WHERE author_id = ?", (auth['id'],)).fetchone()
        fac_str = ""
        if fac_detail:
            fac_str = f" ({fac_detail['designation']}, {fac_detail['department']})"
        print(f"{i}. Name: {auth['name']} | Status: {is_faculty}{fac_str} | Overall Papers: {auth['total_papers']} | Overall Citations: {auth['total_citations']} | h-index: {auth['h_index']}")

if __name__ == '__main__':
    main()
