import sqlite3, re

conn = sqlite3.connect('database/bau_research.db')

def strip_html(text):
    if not text:
        return text
    clean = re.sub(r'<[^>]+>', '', text)
    clean = clean.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    clean = clean.replace('&quot;', '"').replace('&#39;', "'").replace('&nbsp;', ' ')
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean

rows = conn.execute("SELECT id, title FROM papers WHERE title LIKE '%<%'").fetchall()
print(f'Found {len(rows)} papers with HTML in titles')
fixed = 0
for paper_id, title in rows:
    clean = strip_html(title)
    if clean != title:
        conn.execute("UPDATE papers SET title=? WHERE id=?", (clean, paper_id))
        fixed += 1
conn.commit()
print(f'Fixed {fixed} paper titles')
remaining = conn.execute("SELECT COUNT(*) FROM papers WHERE title LIKE '%<%'").fetchone()[0]
print(f'Remaining: {remaining}')
conn.close()
