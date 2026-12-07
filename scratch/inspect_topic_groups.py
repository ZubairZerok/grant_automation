import sqlite3
import json
from collections import defaultdict, Counter
import sys

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

# We can group topics into the 7 requested faculties
# Let's inspect topic group_codes and topic slugs
topics_info = c.execute("SELECT slug, name, group_code FROM topics").fetchall()
print(f"Total topics: {len(topics_info)}")

# Group codes in topics:
# Let's check group_codes
grps = c.execute("SELECT group_code, count(*) FROM topics GROUP BY group_code").fetchall()
print("Topic Group Codes:")
for g, cnt in grps:
    print(f"  {g}: {cnt} topics")

# Let's inspect some topics per group code
for g, _ in grps:
    sample = c.execute("SELECT slug, name FROM topics WHERE group_code = ? LIMIT 3", (g,)).fetchall()
    print(f"\nGroup {g} sample:")
    for s in sample:
        print(f"  {s[0]}: {s[1]}")

conn.close()
