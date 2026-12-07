import sqlite3

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

try:
    print("--- DB TABLE CHECKS ---")
    tables = [
        "papers", "authors", "topics", "commercialization_opps", "business_ideas", "institutions"
    ]
    for table in tables:
        try:
            count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count}")
        except Exception as e:
            print(f"{table}: ERROR - {e}")
            
    print("\n--- SPECIFIC COUNTS ---")
    
    # Scholars logic
    total_authors = cursor.execute("""
        SELECT COUNT(*) FROM (
            SELECT CAST(id AS TEXT) FROM authors WHERE is_bau_faculty = 1
            UNION
            SELECT author_id FROM author_institutions ai
            JOIN institutions i ON i.slug = ai.institution_slug
        )
    """).fetchone()[0]
    print(f"Total Authors (Logic): {total_authors}")
    
    # Gaps logic
    total_gaps = cursor.execute("""
        SELECT SUM(json_array_length(research_gaps))
        FROM papers
        WHERE research_gaps IS NOT NULL AND research_gaps != '[]' AND research_gaps != 'null'
    """).fetchone()[0] or 0
    print(f"Total Gaps (Logic): {total_gaps}")

except Exception as e:
    print(e)
finally:
    conn.close()
