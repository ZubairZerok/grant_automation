import sqlite3
conn = sqlite3.connect('database/bau_research.db')
conn.execute("UPDATE scholar_profiles SET is_bau=0, use_bau_logo=0 WHERE affiliation != 'Bangladesh Agricultural University'")
conn.commit()
