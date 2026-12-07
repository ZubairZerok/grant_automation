import sqlite3
import json

def search():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    results = {}

    queries = {
        "xai": "SELECT title, year, journal FROM papers WHERE title LIKE '%explainable AI%' OR summary LIKE '%explainable AI%' OR title LIKE '% XAI %' OR summary LIKE '% XAI %' OR title LIKE '%interpretabl%'",
        "energy_poverty": "SELECT title, year, journal FROM papers WHERE title LIKE '%energy poverty%' OR summary LIKE '%energy poverty%'",
        "satellite_poverty": "SELECT title, year, journal FROM papers WHERE (title LIKE '%satellite%' OR summary LIKE '%satellite%') AND (title LIKE '%poverty%' OR summary LIKE '%poverty%' OR title LIKE '%socioeconomic%' OR summary LIKE '%socioeconomic%')",
        "multi_source_satellite": "SELECT title, year, journal FROM papers WHERE (title LIKE '%satellite%' OR summary LIKE '%satellite%') AND (title LIKE '%multi-source%' OR summary LIKE '%multi-source%' OR title LIKE '%nighttime light%' OR summary LIKE '%nighttime light%')",
        "bd_poverty": "SELECT title, year, journal FROM papers WHERE (title LIKE '%poverty%' OR summary LIKE '%poverty%') AND (title LIKE '%Bangladesh%' OR summary LIKE '%Bangladesh%' OR bangladesh_context LIKE '%poverty%')"
    }
    
    for key, q in queries.items():
        cursor.execute(q)
        results[key] = [dict(r) for r in cursor.fetchall()]

    for key, res in results.items():
        print(f"--- {key} ({len(res)} matches) ---")
        for r in res[:10]:
            print(f"  - {r['title']} ({r['year']})")

if __name__ == '__main__':
    search()
