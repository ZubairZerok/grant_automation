import sqlite3
import re
import json

conn = sqlite3.connect('database/bau_research.db')
c = conn.cursor()

tables = ["papers", "commercialization_opps", "topics", "institutions", "scholars", "topic_stats"]
found = set()

for t in tables:
    cols = [col[1] for col in c.execute(f"PRAGMA table_info({t})").fetchall()]
    for col in cols:
        try:
            # Look for the â character
            rows = c.execute(f"SELECT {col} FROM {t} WHERE {col} LIKE '%â%' LIMIT 50").fetchall()
            for r in rows:
                if r[0]:
                    # Find all words containing 'â'
                    words = re.findall(r'\S*â\S*', str(r[0]))
                    for w in words:
                        found.add(w)
        except Exception as e:
            pass

with open('encoding_issues.json', 'w', encoding='utf-8') as f:
    json.dump(list(found), f, ensure_ascii=False, indent=2)
