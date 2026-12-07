import sqlite3

conn = sqlite3.connect('database/bau_research.db')

replacements = {
    'â€”': '—',
    'â€“': '–',
    'â€™': '’',
    'â€˜': '‘',
    'â€œ': '“',
    'â€': '”',
    'â€': '”',
    'â™€': '♀',
    'â™‚': '♂',
    'âˆ’': '−',
    'â »': '⁻',
    'Â°': '°',
    'â‰¥': '≥',
    'âˆž': '∞',
    'Ã—': '×'
}

tables = ["papers", "commercialization_opps", "topics", "institutions", "scholars", "topic_stats"]

for t in tables:
    cols = [col[1] for col in conn.execute(f"PRAGMA table_info({t})").fetchall()]
    for col in cols:
        for bad, good in replacements.items():
            try:
                conn.execute(f"UPDATE {t} SET {col} = REPLACE({col}, ?, ?) WHERE {col} LIKE ?", (bad, good, f'%{bad}%'))
            except Exception as e:
                pass

conn.commit()
print("Database encoding artifacts fixed.")
