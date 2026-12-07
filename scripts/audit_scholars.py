import sqlite3
c = sqlite3.connect('database/bau_research.db')

# Check author_institutions
ai = c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='author_institutions'").fetchone()
print('Has author_institutions:', ai)

if ai:
    r = c.execute('SELECT COUNT(DISTINCT author_id) FROM author_institutions').fetchone()
    print('author_institutions distinct authors:', r[0])
    
    # Per institution
    slugs = c.execute('SELECT DISTINCT institution_slug FROM author_institutions ORDER BY institution_slug').fetchall()
    for s in slugs:
        cnt = c.execute('SELECT COUNT(DISTINCT author_id) FROM author_institutions WHERE institution_slug=?', (s[0],)).fetchone()[0]
        print(f'  {s[0]}: {cnt} authors')

# Institutions table
r2 = c.execute('SELECT COUNT(*) FROM institutions').fetchone()
print(f'\nInstitutions table: {r2[0]}')
slugs2 = c.execute('SELECT slug, name FROM institutions ORDER BY slug').fetchall()
for s in slugs2:
    print(f'  {s[0]}: {s[1]}')

# Scholar profiles
sp = c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='scholar_profiles'").fetchone()
print(f'\nHas scholar_profiles: {sp is not None}')
if sp:
    cnt = c.execute('SELECT COUNT(*) FROM scholar_profiles').fetchone()[0]
    print(f'  Total profiles: {cnt}')
    is_bau = c.execute('SELECT COUNT(*) FROM scholar_profiles WHERE is_bau=1').fetchone()[0]
    print(f'  is_bau=1: {is_bau}')

# How many scholars have no institution link at all?
no_link = c.execute("""
    SELECT COUNT(*) FROM scholar_stats ss
    JOIN authors a ON ss.author_id = a.id
    WHERE a.is_bau_faculty = 0
    AND NOT EXISTS (SELECT 1 FROM author_institutions ai WHERE ai.author_id = a.id)
""").fetchone()[0]
print(f'\nScholars with NO institution link and NOT bau_faculty: {no_link}')

# Sample foreign scholars
print('\nTop 15 foreign scholars (no institution, not BAU):')
rows = c.execute("""
    SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index
    FROM scholar_stats ss
    JOIN authors a ON ss.author_id = a.id
    WHERE a.is_bau_faculty = 0
    AND NOT EXISTS (SELECT 1 FROM author_institutions ai WHERE ai.author_id = a.id)
    ORDER BY ss.total_citations DESC
    LIMIT 15
""").fetchall()
for r in rows:
    print(f'  id={r[0]}, name={r[1]}, papers={r[2]}, citations={r[3]}, h={r[4]}')

c.close()
