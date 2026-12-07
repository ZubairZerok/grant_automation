import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

conn = sqlite3.connect('database/bau_research.db')

# Check if papers belong to MULTIPLE institutions  
print('=== PAPERS WITH MULTIPLE INSTITUTIONS ===')
multi = conn.execute('''
    SELECT paper_id, COUNT(*) as inst_count 
    FROM paper_institutions 
    GROUP BY paper_id 
    HAVING inst_count > 1
    LIMIT 5
''').fetchall()
print(f"Papers with >1 institution: {len(multi)}")
for r in multi:
    print(f"  {r[0]}: {r[1]} institutions")

# Check if ALL papers have institution mapping
print()
print('=== PAPERS WITHOUT INSTITUTION MAPPING ===')
no_inst = conn.execute('''
    SELECT COUNT(*) FROM papers p 
    WHERE NOT EXISTS (SELECT 1 FROM paper_institutions pi WHERE pi.paper_id = p.id)
''').fetchone()[0]
print(f"Papers with NO institution: {no_inst}")

# How many papers are ONLY in BAU?
print()
print('=== PAPERS EXCLUSIVELY BAU ===')
bau_only = conn.execute('''
    SELECT COUNT(*) FROM paper_institutions pi1
    WHERE pi1.institution_slug = 'bau'
    AND NOT EXISTS (
        SELECT 1 FROM paper_institutions pi2 
        WHERE pi2.paper_id = pi1.paper_id AND pi2.institution_slug != 'bau'
    )
''').fetchone()[0]
print(f"Papers exclusively BAU: {bau_only}")

# BAU topics breakdown
print()
print('=== BAU TOPICS ===')
for r in conn.execute('''
    SELECT p.topic_slug, t.name, COUNT(*) as cnt
    FROM paper_institutions pi
    JOIN papers p ON pi.paper_id = p.id
    LEFT JOIN topics t ON p.topic_slug = t.slug
    WHERE pi.institution_slug = 'bau'
    GROUP BY p.topic_slug
    ORDER BY cnt DESC
    LIMIT 15
''').fetchall():
    print(f"  {r[1] or r[0]:50s} | {r[2]} papers")

# BAU scholars
print()
print('=== TOP BAU SCHOLARS ===')
for r in conn.execute('''
    SELECT a.name, COUNT(DISTINCT p.id) as papers, SUM(p.citations) as cites
    FROM paper_institutions pi
    JOIN papers p ON pi.paper_id = p.id
    JOIN paper_authors pa ON p.id = pa.paper_id
    JOIN authors a ON pa.author_id = a.id
    WHERE pi.institution_slug = 'bau'
    GROUP BY a.id
    ORDER BY cites DESC
    LIMIT 10
''').fetchall():
    print(f"  {r[0]:40s} | {r[1]} papers | {r[2]} citations")

# BAU business opportunities
print()
print('=== BAU COMMERCIALIZATION OPPS ===')
bau_opps = conn.execute('''
    SELECT COUNT(*) FROM commercialization_opps co
    JOIN paper_institutions pi ON co.paper_id = pi.paper_id
    WHERE pi.institution_slug = 'bau'
''').fetchone()[0]
print(f"BAU commercialization opportunities: {bau_opps}")

# Total business opps across all
total_opps = conn.execute('SELECT COUNT(*) FROM commercialization_opps').fetchone()[0]
print(f"Total commercialization opportunities: {total_opps}")

# BAU Faculty data
print()
print('=== BAU FACULTY ===')
fac_count = conn.execute('SELECT COUNT(*) FROM bau_faculty').fetchone()[0]
print(f"BAU Faculty records: {fac_count}")

conn.close()
