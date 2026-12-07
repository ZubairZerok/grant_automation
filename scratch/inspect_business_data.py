import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print("Tables in bau_research.db:")
for t in tables:
    name = t['name']
    if not name.startswith('sqlite_'):
        count = cursor.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
        cols = [c[1] for c in cursor.execute(f'PRAGMA table_info("{name}")').fetchall()]
        print(f" - {name} ({count} rows): {cols}")

print("\nChecking commercial_opportunities / business related tables:")
# Check tables that might contain business ideas
for name in [t['name'] for t in tables]:
    if 'opp' in name.lower() or 'biz' in name.lower() or 'business' in name.lower() or 'idea' in name.lower() or 'tool' in name.lower():
        print(f"\nDetails for table {name}:")
        sample = cursor.execute(f'SELECT * FROM "{name}" LIMIT 2').fetchall()
        for row in sample:
            print(dict(row))

# Also check distinct types or categories in commercial opportunities
if any(t['name'] == 'commercial_opportunities' for t in tables):
    print("\nDistinct types in commercial_opportunities:")
    types = cursor.execute("SELECT type, COUNT(*) as cnt FROM commercial_opportunities GROUP BY type ORDER BY cnt DESC").fetchall()
    for row in types:
        print(f" - {row['type']}: {row['cnt']}")
