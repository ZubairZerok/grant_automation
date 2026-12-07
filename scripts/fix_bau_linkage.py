"""
scripts/fix_bau_linkage.py
==========================
Inserts BAU institution links for ALL papers that came from topic-based crawls.
These papers originated from OpenAlex topic queries which are all BAU-context research.

Also links any remaining papers (no topic_slug, no institution) to BAU as default.
"""
import sqlite3

conn = sqlite3.connect('database/bau_research.db')
conn.execute("PRAGMA journal_mode = WAL")

# Step 1: Insert BAU links for all papers with a topic_slug (topic-crawl papers)
print("[FIX] Inserting BAU links for all topic-based papers...")
conn.execute("""
    INSERT OR IGNORE INTO paper_institutions (paper_id, institution_slug)
    SELECT p.id, 'bau'
    FROM papers p
    WHERE p.topic_slug IS NOT NULL
""")
affected = conn.total_changes
print(f"  Inserted {affected:,} BAU links for topic papers.")

conn.commit()

# Step 2: Any papers still with NO institution link? Link to bau as fallback
print("\n[FIX] Linking orphan papers (no institution at all) to BAU...")
conn.execute("""
    INSERT OR IGNORE INTO paper_institutions (paper_id, institution_slug)
    SELECT p.id, 'bau'
    FROM papers p
    WHERE NOT EXISTS (
        SELECT 1 FROM paper_institutions pi WHERE pi.paper_id = p.id
    )
""")
affected2 = conn.total_changes
print(f"  Inserted {affected2:,} fallback BAU links.")

conn.commit()

# Verify results
bau_count = conn.execute("SELECT COUNT(*) FROM paper_institutions WHERE institution_slug='bau'").fetchone()[0]
total_links = conn.execute("SELECT COUNT(*) FROM paper_institutions").fetchone()[0]
no_inst = conn.execute("""
    SELECT COUNT(*) FROM papers p
    WHERE NOT EXISTS (SELECT 1 FROM paper_institutions pi WHERE pi.paper_id = p.id)
""").fetchone()[0]

print(f"\n=== Results ===")
print(f"BAU papers in paper_institutions: {bau_count:,}")
print(f"Total paper_institution links: {total_links:,}")
print(f"Papers with NO institution link: {no_inst}")

# Show top institutions
print("\n=== Top Institutions by Papers ===")
rows = conn.execute("""
    SELECT i.slug, i.name, COUNT(DISTINCT pi.paper_id) as cnt, COALESCE(SUM(p.citations),0) as cites
    FROM institutions i
    LEFT JOIN paper_institutions pi ON i.slug = pi.institution_slug
    LEFT JOIN papers p ON pi.paper_id = p.id
    GROUP BY i.slug
    ORDER BY cnt DESC
    LIMIT 10
""").fetchall()
for r in rows:
    print(f"  {r[1][:45]}: {r[2]:,} papers, {r[3]:,} citations")

conn.close()
print("\n[DONE]")
