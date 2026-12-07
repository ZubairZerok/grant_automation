import sqlite3
from pathlib import Path

DB_PATH = Path("database/bau_research.db")

def query_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    print("=== Top Researchers in Animal/Ruminant Nutrition (Livestock/Poultry/Ruminants) ===")
    query_livestock = """
        SELECT a.name, COUNT(DISTINCT p.id) as paper_count, SUM(p.citations) as total_citations, ss.h_index
        FROM authors a
        JOIN paper_authors pa ON a.id = pa.author_id
        JOIN papers p ON pa.paper_id = p.id
        LEFT JOIN scholar_stats ss ON a.id = ss.author_id
        WHERE p.topic_slug IN ('animal_nutrition', 'ruminant_nutrition')
        GROUP BY a.id
        ORDER BY total_citations DESC, paper_count DESC
        LIMIT 10
    """
    for idx, r in enumerate(cursor.execute(query_livestock).fetchall(), 1):
        print(f"{idx}. {r['name']} - Papers: {r['paper_count']}, Citations: {r['total_citations']}, H-index: {r['h_index']}")
        
    print("\n=== Top Researchers in Aquaculture/Fish Nutrition ===")
    query_aqua = """
        SELECT a.name, COUNT(DISTINCT p.id) as paper_count, SUM(p.citations) as total_citations, ss.h_index
        FROM authors a
        JOIN paper_authors pa ON a.id = pa.author_id
        JOIN papers p ON pa.paper_id = p.id
        LEFT JOIN scholar_stats ss ON a.id = ss.author_id
        WHERE p.topic_slug = 'aqua_nutrition'
        GROUP BY a.id
        ORDER BY total_citations DESC, paper_count DESC
        LIMIT 10
    """
    for idx, r in enumerate(cursor.execute(query_aqua).fetchall(), 1):
        print(f"{idx}. {r['name']} - Papers: {r['paper_count']}, Citations: {r['total_citations']}, H-index: {r['h_index']}")
        
    conn.close()

if __name__ == "__main__":
    query_db()
