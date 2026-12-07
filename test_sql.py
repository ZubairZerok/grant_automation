import sqlite3

def main():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = """
WITH inst_papers AS (
    SELECT pi.institution_slug, p.id as paper_id, p.citations, p.topic_slug, p.year
    FROM paper_institutions pi
    JOIN papers p ON pi.paper_id = p.id
),
inst_stats AS (
    SELECT institution_slug,
           COUNT(DISTINCT paper_id) as total_papers,
           SUM(citations) as total_citations,
           COUNT(DISTINCT topic_slug) as topic_count,
           SUM(CASE WHEN year >= 2021 THEN 1 ELSE 0 END) as recent_papers,
           SUM(CASE WHEN year >= 2016 AND year < 2021 THEN 1 ELSE 0 END) as prior_papers
    FROM (SELECT DISTINCT institution_slug, paper_id, citations, topic_slug, year FROM inst_papers)
    GROUP BY institution_slug
),
inst_authors AS (
    SELECT pi.institution_slug, COUNT(DISTINCT pa.author_id) as researcher_count
    FROM paper_institutions pi
    JOIN paper_authors pa ON pi.paper_id = pa.paper_id
    GROUP BY pi.institution_slug
),
inst_opps AS (
    SELECT pi.institution_slug, COUNT(DISTINCT co.id) as total_opportunities
    FROM paper_institutions pi
    JOIN commercialization_opps co ON pi.paper_id = co.paper_id
    GROUP BY pi.institution_slug
)
SELECT i.slug, i.name, i.ror, i.query, i.type,
       COALESCE(s.total_papers, 0) as total_papers,
       COALESCE(s.total_citations, 0) as total_citations,
       COALESCE(o.total_opportunities, 0) as total_opportunities,
       COALESCE(s.topic_count, 0) as topic_count,
       COALESCE(a.researcher_count, 0) as researcher_count,
       COALESCE(s.recent_papers, 0) as recent_papers,
       COALESCE(s.prior_papers, 0) as prior_papers
FROM institutions i
LEFT JOIN inst_stats s ON i.slug = s.institution_slug
LEFT JOIN inst_authors a ON i.slug = a.institution_slug
LEFT JOIN inst_opps o ON i.slug = o.institution_slug
ORDER BY total_papers DESC LIMIT 5
    """
    rows = cursor.execute(query).fetchall()
    for r in rows:
        print(dict(r))

if __name__ == "__main__":
    main()
