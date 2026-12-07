import sqlite3

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='statistical_methods'")
schema = cursor.fetchone()[0]

print("Schema for statistical_methods:")
print(schema)

conn.close()
