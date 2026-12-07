import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')

tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
schema = {}

for t in tables:
    table_name = t[0]
    cols = [col[1] for col in conn.execute(f"PRAGMA table_info({table_name})").fetchall()]
    schema[table_name] = cols

print(json.dumps(schema, indent=2))
