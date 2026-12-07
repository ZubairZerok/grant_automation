import sqlite3, json
from pathlib import Path

ROOT = Path('.').resolve()
conn = sqlite3.connect('database/bau_research.db')

# 1. How many papers have topic_slug vs not
total = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
with_topic = conn.execute("SELECT COUNT(*) FROM papers WHERE topic_slug IS NOT NULL").fetchone()[0]
with_summary = conn.execute("SELECT COUNT(*) FROM papers WHERE summary != '' AND summary IS NOT NULL").fetchone()[0]
print(f"Total papers in DB: {total:,}")
print(f"Papers with topic_slug: {with_topic:,}")
print(f"Papers with AI summary: {with_summary:,}")

# 2. Check paper_institutions for BAU
bau_count = conn.execute("SELECT COUNT(*) FROM paper_institutions WHERE institution_slug='bau'").fetchone()[0]
print(f"\nBAU papers in paper_institutions: {bau_count}")

# 3. Which topic intelligence file papers are NOT linked to bau?
unlinked = conn.execute("""
    SELECT COUNT(*) FROM papers p
    WHERE p.topic_slug IS NOT NULL
    AND NOT EXISTS (
        SELECT 1 FROM paper_institutions pi WHERE pi.paper_id = p.id AND pi.institution_slug = 'bau'
    )
""").fetchone()[0]
print(f"Topic papers NOT linked to BAU: {unlinked:,}")

# 4. Which papers have NO institution link at all?
no_inst = conn.execute("""
    SELECT COUNT(*) FROM papers p
    WHERE NOT EXISTS (
        SELECT 1 FROM paper_institutions pi WHERE pi.paper_id = p.id
    )
""").fetchone()[0]
print(f"Papers with NO institution link: {no_inst:,}")

# 5. Sample of unlinked topic papers
rows = conn.execute("""
    SELECT p.id, p.topic_slug, p.title FROM papers p
    WHERE p.topic_slug IS NOT NULL
    AND NOT EXISTS (
        SELECT 1 FROM paper_institutions pi WHERE pi.paper_id = p.id AND pi.institution_slug = 'bau'
    )
    LIMIT 5
""").fetchall()
print("\nSample unlinked topic papers:")
for r in rows:
    print(f"  {r[2][:60]} | topic={r[1]}")

conn.close()
