import sqlite3
import json
import sys

def main():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    
    output = []
    
    # 1. Top Authors
    output.append("# Top Authors in Animal and Ruminant Nutrition\n")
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
        LIMIT 30
    """
    authors = conn.execute(query_authors).fetchall()
    for i, auth in enumerate(authors, 1):
        is_faculty = "BAU Faculty" if auth['is_bau_faculty'] == 1 else "External/Other"
        output.append(f"### {i}. {auth['name']} (ID: {auth['id']}, {is_faculty})")
        output.append(f"- **Papers in these topics**: {auth['paper_count']}")
        output.append(f"- **Citations in these topics**: {auth['total_citations']}")
        output.append(f"- **Overall Scholar Stats**: h-index: {auth['h_index']}, 5yr h-index: {auth['h_index_5yr']}")
        
        if auth['is_bau_faculty'] == 1:
            # Look up faculty detail
            simplified_name = auth['name'].replace(".", " ").replace("Dr", "").strip()
            words = [w for w in simplified_name.split() if len(w) > 2]
            fac_info = None
            if words:
                like_pattern = f"%{words[0]}%"
                fac_info = conn.execute("SELECT employee_name, designation, department, email FROM bau_faculty WHERE employee_name LIKE ?", (like_pattern,)).fetchone()
            if fac_info:
                output.append(f"- **Faculty Details**: {fac_info['employee_name']} | {fac_info['designation']} | {fac_info['department']} | {fac_info['email']}")
            else:
                output.append("- **Faculty Details**: No exact match in bau_faculty table.")
        output.append("")
        
    # 2. Research Gaps
    output.append("\n# Research Gaps in Animal and Ruminant Nutrition (from BAU Database)\n")
    query_gaps = """
        SELECT id, title, year, citations, topic_slug, research_gaps, bangladesh_context
        FROM papers
        WHERE topic_slug IN ('animal_nutrition', 'ruminant_nutrition')
          AND research_gaps IS NOT NULL AND research_gaps != '[]'
        ORDER BY citations DESC, year DESC
        LIMIT 40
    """
    papers = conn.execute(query_gaps).fetchall()
    for p in papers:
        output.append(f"## {p['title']} ({p['year']})")
        output.append(f"- **Topic**: `{p['topic_slug']}` | **Citations**: {p['citations']}")
        try:
            gaps = json.loads(p['research_gaps'])
            output.append("- **Gaps Identified**:")
            for g in gaps:
                output.append(f"  - {g}")
        except Exception as e:
            output.append(f"- **Gaps Identified**: Raw text: {p['research_gaps']}")
        
        if p['bangladesh_context']:
            output.append(f"- **Bangladesh Context**: {p['bangladesh_context']}")
        output.append("")
        
    # Write output to file
    with open('scratch/nutrition_report.md', 'w', encoding='utf-8') as f:
        f.write("\n".join(output))
        
    print("Report written successfully to scratch/nutrition_report.md")

if __name__ == '__main__':
    main()
