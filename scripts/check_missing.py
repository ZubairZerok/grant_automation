import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
conn = sqlite3.connect('database/bau_research.db')
r = conn.execute("SELECT COUNT(*) FROM papers WHERE topic_slug='fish_biology'").fetchone()
print('fish_biology papers in DB:', r[0])
r2 = conn.execute("SELECT COUNT(*) FROM papers WHERE topic_slug='fish_biology' AND summary IS NOT NULL AND summary != ''").fetchone()
print('fish_biology analyzed:', r2[0])

# Also check what the user's listed topics map to in the DB
missing_names = ['Rice Cultivation and Yield Improvement', 'Agricultural Systems and Practices', 'Agricultural Science and Fertilization']
for name in missing_names:
    r3 = conn.execute("SELECT COUNT(*) FROM topics WHERE name=?", (name,)).fetchone()
    print(f'Topics with name [{name}]: {r3[0]}')

conn.close()
