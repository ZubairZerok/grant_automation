import sqlite3
import json

def search():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    results = {}

    # Topic 1: Satellite + ML + Energy Poverty Mapping
    q1 = """
    SELECT id, title, year, journal, summary, bangladesh_context
    FROM papers
    WHERE (title LIKE '%satellite%' OR summary LIKE '%satellite%')
      AND (title LIKE '%machine learning%' OR summary LIKE '%machine learning%' OR title LIKE '% ML %' OR summary LIKE '% ML %')
    """
    cursor.execute(q1)
    results['Topic1_Satellite_ML'] = [dict(r) for r in cursor.fetchall()]

    q1_energy = """
    SELECT id, title, year, journal, summary, bangladesh_context
    FROM papers
    WHERE title LIKE '%energy poverty%' OR summary LIKE '%energy poverty%'
    """
    cursor.execute(q1_energy)
    results['Topic1_Energy_Poverty'] = [dict(r) for r in cursor.fetchall()]
    
    # Topic 2: IoT/Tech/AgriTech/AI Readiness and Adoption among Farmers
    q2_iot = """
    SELECT id, title, year, journal, summary, bangladesh_context
    FROM papers
    WHERE (title LIKE '%IoT%' OR summary LIKE '%IoT%' OR title LIKE '%Internet of Things%' OR summary LIKE '%Internet of Things%')
      AND (title LIKE '%farm%' OR summary LIKE '%farm%' OR title LIKE '%agricultur%' OR summary LIKE '%agricultur%')
    """
    cursor.execute(q2_iot)
    results['Topic2_IoT_Agriculture'] = [dict(r) for r in cursor.fetchall()]

    q2_agritech = """
    SELECT id, title, year, journal, summary, bangladesh_context
    FROM papers
    WHERE title LIKE '%AgriTech%' OR summary LIKE '%AgriTech%'
       OR title LIKE '%Precision Agriculture%' OR summary LIKE '%Precision Agriculture%'
       OR title LIKE '%smart farm%' OR summary LIKE '%smart farm%'
    """
    cursor.execute(q2_agritech)
    results['Topic2_AgriTech'] = [dict(r) for r in cursor.fetchall()]

    q2_ai_readiness = """
    SELECT id, title, year, journal, summary, bangladesh_context
    FROM papers
    WHERE title LIKE '%Readiness%' OR summary LIKE '%Readiness%' OR title LIKE '%adoption%' OR summary LIKE '%adoption%'
    """
    cursor.execute(q2_ai_readiness)
    all_readiness = [dict(r) for r in cursor.fetchall()]
    
    # filter readiness for tech/farmers
    tech_keywords = ['ai ', 'artificial intelligence', 'tech', 'iot', 'digital']
    results['Topic2_Tech_Readiness'] = [
        r for r in all_readiness 
        if any(k in (r['title'] or '').lower() or k in (r['summary'] or '').lower() for k in tech_keywords)
        and ('farm' in (r['title'] or '').lower() or 'farm' in (r['summary'] or '').lower() or 'agri' in (r['title'] or '').lower() or 'agri' in (r['summary'] or '').lower())
    ]

    with open('search_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=4)

if __name__ == '__main__':
    search()
