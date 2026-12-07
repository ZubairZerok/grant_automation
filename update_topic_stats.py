import sqlite3

DB_PATH = 'database/bau_research.db'
conn = sqlite3.connect(DB_PATH)

# Clear existing topic stats
conn.execute("DELETE FROM topic_stats")

# Re-aggregate topic stats from papers
# Wait, gap_count, biz_idea_count, saas_idea_count need to be calculated too.
query = """
    INSERT INTO topic_stats (
        topic_slug, total_papers, total_citations, avg_citations,
        year_min, year_max, gap_count, biz_idea_count, saas_idea_count
    )
    SELECT 
        p.topic_slug,
        COUNT(p.id) as total_papers,
        SUM(p.citations) as total_citations,
        AVG(p.citations) as avg_citations,
        MIN(p.year) as year_min,
        MAX(p.year) as year_max,
        (SELECT COUNT(*) FROM papers p2 WHERE p2.topic_slug = p.topic_slug AND json_array_length(p2.research_gaps) > 0) as gap_count,
        (SELECT COUNT(*) FROM commercialization_opp_papers cop JOIN papers p3 ON cop.paper_id = p3.id WHERE p3.topic_slug = p.topic_slug) as biz_idea_count,
        (SELECT COUNT(*) FROM business_ideas b JOIN papers p4 ON b.paper_id = p4.id WHERE p4.topic_slug = p.topic_slug AND b.is_saas = 1) as saas_idea_count
    FROM papers p
    WHERE p.topic_slug IS NOT NULL
    GROUP BY p.topic_slug
"""
conn.execute(query)
conn.commit()

# Print a few to verify
print("Sample updated topic_stats:")
for row in conn.execute("SELECT topic_slug, total_papers, total_citations FROM topic_stats LIMIT 5"):
    print(dict(zip(['topic_slug', 'total_papers', 'total_citations'], row)))

# Also let's check fungal_plant_pathogen_control
r = conn.execute("SELECT * FROM topic_stats WHERE topic_slug='fungal_plant_pathogen_control'").fetchone()
if r:
    print("Fungal Plant Pathogen Control stats:", dict(zip(['topic_slug', 'total_papers', 'total_citations', 'avg_citations'], r)))
else:
    print("Still missing fungal_plant_pathogen_control")

conn.close()
