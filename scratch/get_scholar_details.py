import sqlite3
import json

def clean_str(s):
    if s is None:
        return ""
    return s.encode('ascii', errors='ignore').decode('ascii')

def main():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    
    target_names = [
        "Mohammad Al-Mamun",
        "Khan Md Shaiful Islam",
        "S. D. Chowdhury",
        "Md. Emran Hossain",
        "Nasrin Sultana",
        "Nasima Akter"
    ]
    
    print("=== DETAILS FOR SELECTED TOP NUTRITIONISTS ===")
    for name in target_names:
        # Search by name in authors
        author = conn.execute("SELECT * FROM authors WHERE name LIKE ?", (f"%{name}%",)).fetchone()
        if not author:
            # try normalized name
            clean_name = name.replace(".", "").replace(" ", "").lower()
            author = conn.execute("SELECT * FROM authors WHERE normalized_name LIKE ?", (f"%{clean_name}%",)).fetchone()
            
        if author:
            auth_id = author['id']
            stats = conn.execute("SELECT * FROM scholar_stats WHERE author_id = ?", (auth_id,)).fetchone()
            profile = conn.execute("SELECT * FROM scholar_profiles WHERE author_id = ?", (auth_id,)).fetchone()
            
            print(f"\nName: {clean_str(author['name'])} (ID: {auth_id})")
            if stats:
                print(f"  Total Papers: {stats['total_papers']} | Total Citations: {stats['total_citations']} | h-index: {stats['h_index']}")
            if profile:
                print(f"  Affiliation: {clean_str(profile['affiliation'])} | Department: {clean_str(profile['department'])} | Designation: {clean_str(profile['designation'])}")
                print(f"  Google Scholar: {profile['google_scholar_url']}")
            
            # Let's list some of their top papers in nutrition
            papers_query = """
                SELECT p.title, p.year, p.citations, p.topic_slug
                FROM papers p
                JOIN paper_authors pa ON p.id = pa.paper_id
                WHERE pa.author_id = ? AND p.topic_slug IN ('animal_nutrition', 'ruminant_nutrition')
                ORDER BY p.citations DESC
                LIMIT 5
            """
            print("  Top Nutrition Papers:")
            for p in conn.execute(papers_query, (auth_id,)).fetchall():
                print(f"    - [{p['year']}] {clean_str(p['title'])} (Citations: {p['citations']}, Topic: {p['topic_slug']})")
        else:
            print(f"\nCould not find author matching: {name}")

if __name__ == '__main__':
    main()
