import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

r = conn.execute("SELECT * FROM topic_stats WHERE topic_slug='fungal_plant_pathogen_control'").fetchone()
if r:
    print(dict(r))
else:
    print("No topic stats found for 'fungal_plant_pathogen_control'.")

r = conn.execute("SELECT COUNT(*) as c FROM papers WHERE topic_slug='fungal_plant_pathogen_control'").fetchone()
print(f"Papers count: {r['c']}")
