import sqlite3

def main():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    
    print("=== SCHOLARS WITH 'NUTRITION' IN AFFILIATION OR DEPARTMENT ===")
    query = """
        SELECT a.id, a.name, sp.affiliation, sp.department, sp.designation, ss.total_papers, ss.total_citations, ss.h_index
        FROM authors a
        JOIN scholar_profiles sp ON a.id = sp.author_id
        JOIN scholar_stats ss ON a.id = ss.author_id
        WHERE sp.affiliation LIKE '%nutrition%' 
           OR sp.department LIKE '%nutrition%'
           OR sp.affiliation LIKE '%animal%'
        ORDER BY ss.total_citations DESC
        LIMIT 20
    """
    for r in conn.execute(query).fetchall():
        print(f"Name: {r['name']} | Dept: {r['department']} | Affil: {r['affiliation']} | Citations: {r['total_citations']} | h-index: {r['h_index']}")

    print("\n=== AUTHORS WITH THE MOST PAPERS IN ANIMAL/RUMINANT NUTRITION TOPICS ===")
    query_top_papers = """
        SELECT a.id, a.name, a.is_bau_faculty,
               COUNT(p.id) as topic_papers,
               SUM(p.citations) as topic_citations,
               ss.total_papers, ss.total_citations, ss.h_index
        FROM authors a
        JOIN paper_authors pa ON a.id = pa.author_id
        JOIN papers p ON pa.paper_id = p.id
        LEFT JOIN scholar_stats ss ON a.id = ss.author_id
        WHERE p.topic_slug IN ('animal_nutrition', 'ruminant_nutrition')
        GROUP BY a.id, a.name, a.is_bau_faculty
        ORDER BY topic_papers DESC, topic_citations DESC
        LIMIT 20
    """
    for r in conn.execute(query_top_papers).fetchall():
        print(f"Name: {r['name']} | Topic Papers: {r['topic_papers']} | Topic Citations: {r['topic_citations']} | Total Citations: {r['total_citations']} | h-index: {r['h_index']}")

    # Let's search papers specifically for "Department of Animal Nutrition"
    print("\n=== PAPERS MENTIONING 'ANIMAL NUTRITION' IN TEXT ===")
    query_papers = """
        SELECT id, title, year, citations, summary
        FROM papers
        WHERE title LIKE '%animal nutrition%' OR summary LIKE '%animal nutrition%' OR methodology LIKE '%animal nutrition%'
        ORDER BY citations DESC
        LIMIT 10
    """
    for r in conn.execute(query_papers).fetchall():
        print(f"Title: {r['title']} | Year: {r['year']} | Citations: {r['citations']}")

if __name__ == '__main__':
    main()
