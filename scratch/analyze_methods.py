import sqlite3
import json

c = sqlite3.connect('database/bau_research.db')

print("--- SCHEMA ---")
schema = c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='methods'").fetchone()
print(schema[0] if schema else 'No methods table')

print("\n--- TOP 30 METHODS ---")
for row in c.execute('SELECT name, category, count FROM methods ORDER BY count DESC LIMIT 30'):
    print(row)

print("\n--- EXACT CASE DUPLICATES ---")
for row in c.execute('SELECT LOWER(name), count(*), SUM(count) FROM methods GROUP BY LOWER(name) HAVING count(*) > 1 ORDER BY SUM(count) DESC LIMIT 10'):
    print(row)
    
print("\n--- TOTAL COUNT ---")
count = c.execute('SELECT count(*) FROM methods').fetchone()[0]
print(count)
