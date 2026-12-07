"""
check_analysis_gaps.py — finds topics with 0 or partial analysis
"""
import sqlite3, sys

sys.stdout.reconfigure(encoding='utf-8')
conn = sqlite3.connect('database/bau_research.db')

topics_db = conn.execute('''
    SELECT t.slug, t.name, t.group_code,
           COUNT(p.id) as total_papers,
           SUM(CASE WHEN p.summary IS NOT NULL AND p.summary != '' THEN 1 ELSE 0 END) as analyzed
    FROM topics t
    LEFT JOIN papers p ON p.topic_slug = t.slug
    GROUP BY t.slug
    ORDER BY t.group_code, total_papers DESC
''').fetchall()

print(f"Total topics in DB: {len(topics_db)}")
print()

unanalyzed = []
partial = []
done = []

for row in topics_db:
    slug, name, grp, total, analyzed = row
    pct = round(analyzed/total*100, 1) if total > 0 else 0.0
    if analyzed == 0:
        unanalyzed.append(row)
    elif pct < 95:
        partial.append(row)
    else:
        done.append(row)

print(f"DONE (>=95%): {len(done)}")
print(f"PARTIAL (<95%): {len(partial)}")
print(f"UNANALYZED (0%): {len(unanalyzed)}")
print()

print("=" * 80)
print("UNANALYZED TOPICS (need full analysis):")
print("=" * 80)
for slug, name, grp, total, analyzed in unanalyzed:
    print(f"  Group {grp or '?'}  {slug:<45}  {total} papers")

print()
print("=" * 80)
print("PARTIAL TOPICS (need to resume):")
print("=" * 80)
for slug, name, grp, total, analyzed in partial:
    pct = round(analyzed/total*100, 1) if total > 0 else 0.0
    print(f"  Group {grp or '?'}  {slug:<45}  {analyzed}/{total} ({pct}%)")

conn.close()
