import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

topics = conn.execute("SELECT slug FROM topics").fetchall()

for t in topics:
    slug = t['slug']
    
    # Base stats
    row = conn.execute("""
        SELECT COUNT(*) as total_papers,
               SUM(citations) as total_citations,
               MIN(year) as year_min,
               MAX(year) as year_max
        FROM papers WHERE topic_slug = ?
    """, (slug,)).fetchone()
    
    total_papers = row['total_papers'] or 0
    total_citations = row['total_citations'] or 0
    year_min = row['year_min'] or 0
    year_max = row['year_max'] or 0
    avg_citations = round(total_citations / total_papers, 2) if total_papers > 0 else 0
    
    # Gap count
    gaps_raw = conn.execute("SELECT research_gaps FROM papers WHERE topic_slug = ? AND research_gaps IS NOT NULL", (slug,)).fetchall()
    gap_count = 0
    for r in gaps_raw:
        try:
            gaps = json.loads(r['research_gaps'] or "[]")
            gap_count += len([g for g in gaps if str(g).strip()])
        except:
            pass
            
    # Biz idea count
    biz_count = conn.execute("""
        SELECT COUNT(*) FROM commercialization_opps co
        JOIN papers p ON co.paper_id = p.id
        WHERE p.topic_slug = ?
    """, (slug,)).fetchone()[0] or 0
    
    # SaaS idea count
    saas_count = conn.execute("""
        SELECT COUNT(*) FROM commercialization_opps co
        JOIN papers p ON co.paper_id = p.id
        WHERE p.topic_slug = ? AND (LOWER(co.type) LIKE '%saas%' OR LOWER(co.idea) LIKE '%saas%')
    """, (slug,)).fetchone()[0] or 0
    
    # Upsert into topic_stats
    conn.execute("""
        INSERT INTO topic_stats (topic_slug, total_papers, total_citations, avg_citations, year_min, year_max, gap_count, biz_idea_count, saas_idea_count)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(topic_slug) DO UPDATE SET
            total_papers = excluded.total_papers,
            total_citations = excluded.total_citations,
            avg_citations = excluded.avg_citations,
            year_min = excluded.year_min,
            year_max = excluded.year_max,
            gap_count = excluded.gap_count,
            biz_idea_count = excluded.biz_idea_count,
            saas_idea_count = excluded.saas_idea_count
    """, (slug, total_papers, total_citations, avg_citations, year_min, year_max, gap_count, biz_count, saas_count))

conn.commit()
print("Topic stats recomputed.")
