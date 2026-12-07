import sqlite3
import json
from collections import Counter

def main():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    
    topics = ['animal_nutrition', 'ruminant_nutrition']
    
    print("=== TOP AUTHORS IN ANIMAL / RUMINANT NUTRITION ===")
    query_authors = """
        SELECT a.id, a.name, a.normalized_name, a.is_bau_faculty,
               COUNT(p.id) as paper_count,
               SUM(p.citations) as total_citations,
               ss.h_index, ss.h_index_5yr
        FROM authors a
        JOIN paper_authors pa ON a.id = pa.author_id
        JOIN papers p ON pa.paper_id = p.id
        LEFT JOIN scholar_stats ss ON a.id = ss.author_id
        WHERE p.topic_slug IN ('animal_nutrition', 'ruminant_nutrition')
        GROUP BY a.id, a.name, a.normalized_name, a.is_bau_faculty
        ORDER BY total_citations DESC, paper_count DESC
        LIMIT 20
    """
    authors = conn.execute(query_authors).fetchall()
    for i, auth in enumerate(authors, 1):
        is_faculty = "BAU Faculty" if auth['is_bau_faculty'] == 1 else "External/Other"
        print(f"{i}. {auth['name']} (ID: {auth['id']}, {is_faculty})")
        print(f"   Papers in these topics: {auth['paper_count']}, Citations in these topics: {auth['total_citations']}")
        print(f"   Overall Scholar Stats -> h-index: {auth['h_index']}, 5yr h-index: {auth['h_index_5yr']}")
        
        # If BAU Faculty, let's see their department
        if auth['is_bau_faculty'] == 1:
            fac_info = conn.execute("SELECT designation, department, email FROM bau_faculty WHERE employee_name LIKE ?", (f"%{auth['name']}%",)).fetchone()
            if not fac_info:
                # Try normalized name search or simpler
                simplified_name = auth['name'].replace(".", " ").replace("Dr", "").strip()
                words = [w for w in simplified_name.split() if len(w) > 2]
                if words:
                    like_pattern = f"%{words[0]}%"
                    fac_info = conn.execute("SELECT employee_name, designation, department, email FROM bau_faculty WHERE employee_name LIKE ?", (like_pattern,)).fetchone()
            
            if fac_info:
                print(f"   Faculty Match: {dict(fac_info)}")
            else:
                print("   No direct faculty detail match found.")
        print("-" * 50)
        
    print("\n=== EXTRACTING RECENT AND HIGH-CITATION RESEARCH GAPS ===")
    query_gaps = """
        SELECT id, title, year, citations, topic_slug, research_gaps, bangladesh_context
        FROM papers
        WHERE topic_slug IN ('animal_nutrition', 'ruminant_nutrition')
          AND research_gaps IS NOT NULL AND research_gaps != '[]'
        ORDER BY citations DESC, year DESC
        LIMIT 15
    """
    papers = conn.execute(query_gaps).fetchall()
    
    all_gaps = []
    for p in papers:
        print(f"\nPaper: {p['title']} ({p['year']}) | Citations: {p['citations']} | Topic: {p['topic_slug']}")
        try:
            gaps = json.loads(p['research_gaps'])
            print("Gaps:")
            for g in gaps:
                print(f" - {g}")
                all_gaps.append((g, p['title'], p['year'], p['topic_slug']))
        except Exception as e:
            print(f" Error parsing gaps: {e}. Raw: {p['research_gaps']}")
        
        if p['bangladesh_context']:
            print(f"Bangladesh Context: {p['bangladesh_context']}")
            
    print("\n=== RAW STATS FOR ALL PAPERS UNDER NUTRITION ===")
    num_papers_with_gaps = conn.execute("""
        SELECT COUNT(*) FROM papers 
        WHERE topic_slug IN ('animal_nutrition', 'ruminant_nutrition') 
          AND research_gaps IS NOT NULL AND research_gaps != '[]'
    """).fetchone()[0]
    print(f"Total papers under animal/ruminant nutrition with research gaps listed: {num_papers_with_gaps}")

if __name__ == '__main__':
    main()
