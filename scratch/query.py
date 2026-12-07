import sqlite3

c = sqlite3.connect('database/bau_research.db')
print('Papers with summary:', c.execute('SELECT COUNT(*) FROM papers WHERE summary IS NOT NULL AND summary != ""').fetchone()[0])
print('Papers with gaps:', c.execute('SELECT COUNT(*) FROM papers WHERE research_gaps IS NOT NULL AND research_gaps != "" AND research_gaps != "[]"').fetchone()[0])
print('Commercialization Opps:', c.execute('SELECT COUNT(*) FROM commercialization_opps').fetchone()[0])
