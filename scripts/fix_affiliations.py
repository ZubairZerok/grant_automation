import sqlite3
import logging

logging.basicConfig(level=logging.INFO)

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

# Get all true affiliations from author_institutions
cursor.execute('''
    SELECT ai.author_id, ai.institution_slug, ai.raw_affiliation_string, i.name
    FROM author_institutions ai
    JOIN institutions i ON ai.institution_slug = i.slug
    WHERE ai.is_primary = 1
''')

updates = []
for row in cursor.fetchall():
    author_id, slug, raw_affil, inst_name = row
    
    is_bau = 1 if slug == 'bau' else 0
    use_bau_logo = 1 if slug == 'bau' else 0
    
    # If raw_affil is available use it, otherwise use the canonical inst_name
    best_affil = raw_affil if (raw_affil and len(raw_affil) > 3) else inst_name
    
    updates.append((best_affil, is_bau, use_bau_logo, author_id))

# Also set everything to non-BAU by default if they are not in the primary list as BAU
cursor.execute("UPDATE scholar_profiles SET is_bau = 0, use_bau_logo = 0, affiliation = 'Unknown Affiliation' WHERE author_id NOT IN (SELECT author_id FROM author_institutions WHERE institution_slug = 'bau')")

# Update those we found
cursor.executemany('''
    UPDATE scholar_profiles
    SET affiliation = ?, is_bau = ?, use_bau_logo = ?
    WHERE author_id = ?
''', updates)

conn.commit()
logging.info(f"Updated {len(updates)} profiles with their true affiliations!")

# Let's check Akbar Hossain
cursor.execute("SELECT name, id FROM authors WHERE name LIKE '%Akbar Hossain%'")
for r in cursor.fetchall():
    cursor.execute("SELECT affiliation FROM scholar_profiles WHERE author_id=?", (r[1],))
    logging.info(f"{r[0]} ({r[1]}): {cursor.fetchone()[0]}")

conn.close()
