import sqlite3
import json

DB_PATH = "database/bau_research.db"

def generate_summary(db, topic):
    slug = topic['slug']
    name = topic['name']
    
    # Fetch stats
    stats = db.execute("""
        SELECT COUNT(id) as total_papers, SUM(citations) as total_citations, MIN(year) as year_min, MAX(year) as year_max 
        FROM papers WHERE topic_slug = ?
    """, (slug,)).fetchone()
    
    total_papers = stats['total_papers'] or 0
    total_citations = stats['total_citations'] or 0
    year_min = stats['year_min'] or "N/A"
    year_max = stats['year_max'] or "N/A"

    if total_papers == 0:
        return f"### Overview\n\nNo detailed data available for **{name}**."

    # Top institutions
    top_institutions = db.execute("""
        SELECT i.name, COUNT(pi.paper_id) as count
        FROM paper_institutions pi
        JOIN institutions i ON pi.institution_slug = i.slug
        JOIN papers p ON pi.paper_id = p.id
        WHERE p.topic_slug = ?
        GROUP BY i.slug ORDER BY count DESC LIMIT 3
    """, (slug,)).fetchall()
    
    inst_bullets = "\n".join([f"- **{i['name']}** ({i['count']} papers)" for i in top_institutions])
    
    # Top keywords
    keywords = db.execute("""
        SELECT k.keyword FROM paper_keywords pk
        JOIN keywords k ON pk.keyword_id = k.id
        JOIN papers p ON pk.paper_id = p.id
        WHERE p.topic_slug = ?
        GROUP BY k.id ORDER BY COUNT(*) DESC LIMIT 5
    """, (slug,)).fetchall()
    kw_list = ", ".join([k['keyword'] for k in keywords])

    # Top tech
    tech = db.execute("""
        SELECT sm.method_name, COUNT(*) as count
        FROM statistical_methods sm
        JOIN papers p ON sm.paper_id = p.id
        WHERE p.topic_slug = ? AND sm.method_name != ''
        GROUP BY sm.method_name ORDER BY count DESC LIMIT 3
    """, (slug,)).fetchall()
    
    tech_bullets = "\n".join([f"- **{t['method_name']}**" for t in tech]) if tech else "Various analytical and theoretical methods."

    # Top gaps
    gaps_raw = db.execute("""
        SELECT research_gaps FROM papers 
        WHERE topic_slug = ? AND research_gaps IS NOT NULL AND research_gaps != '[]'
        LIMIT 5
    """, (slug,)).fetchall()
    
    gaps = []
    for r in gaps_raw:
        try:
            g = json.loads(r['research_gaps'])
            if g and isinstance(g, list):
                gaps.append(g[0])
        except:
            pass

    gap_bullets = "\n".join([f"- {g}" for g in gaps[:3]]) if gaps else "No specific critical gaps isolated in the current dataset."

    # Assemble Markdown
    markdown = f"""### 📊 Executive Overview

**{name}** represents a highly influential area of research within our academic landscape. Analyzed across **{total_papers:,}** peer-reviewed papers and academic outputs, this domain has garnered significant scientific attention, accumulating **{total_citations:,}** citations to date. The documented research footprint spans from **{year_min}** to **{year_max}**, highlighting both its enduring historical relevance and dynamic evolution over the years.

### 🏛️ Institutional Coverage

The research effort is robustly collaborative but spearheaded by several leading institutions that define the field's trajectory. Prominent contributors anchoring this domain include:

{inst_bullets}

### 🔬 Core Themes & Trajectories

At its structural core, this topic heavily explores intersecting themes of **{kw_list}**. The trajectory of this research is deeply aligned with solving practical, high-impact industry and socio-economic challenges, continually pushing the boundaries of existing knowledge frameworks.

### ⚙️ Methodological Trends

The methodological landscape of this topic demonstrates a rigorous application of both established and advanced techniques. Primary analytical drivers include:

{tech_bullets}

### 🚀 Critical Gaps & Forward Look

While significant milestones have been achieved, the field continues to identify compelling gaps that demand future exploration:

{gap_bullets}

As the sector matures, **{name}** remains a prime candidate for translational research and potential commercialization opportunities.
"""

    return markdown


def main():
    with sqlite3.connect(DB_PATH) as db:
        db.row_factory = sqlite3.Row
        topics = db.execute("SELECT slug, name FROM topics").fetchall()
        
        print(f"Generating summaries for {len(topics)} topics...")
        
        for t in topics:
            summary = generate_summary(db, t)
            db.execute("UPDATE topics SET ai_summary = ? WHERE slug = ?", (summary, t['slug']))
            
        db.commit()
        print("Done!")

if __name__ == "__main__":
    main()
