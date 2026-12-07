import sqlite3, re

conn = sqlite3.connect('database/bau_research.db')

# Look at remaining "html" titles
rows = conn.execute("SELECT id, title FROM papers WHERE title LIKE '%<%' LIMIT 20").fetchall()
print('Remaining titles with <:')
for r in rows:
    print(f'  {r[1][:100]}')
conn.close()
