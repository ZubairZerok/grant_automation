import sqlite3
conn = sqlite3.connect('database/bau_research.db')
print(conn.execute("SELECT * FROM commercialization_opps WHERE paper_id='https://openalex.org/W2048736863'").fetchall())
