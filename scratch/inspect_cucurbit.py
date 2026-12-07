import sqlite3
import json
from pathlib import Path

# Let's inspect advances_in_cucurbitaceae_rese in DB vs JSON
conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

json_path = Path("data/intelligence/advances_in_cucurbitaceae_rese_intelligence.json")
if json_path.exists():
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"JSON has {len(data)} items")
    json_with_summary = [p for p in data if p.get("summary")]
    print(f"JSON items with summary: {len(json_with_summary)}")
    
    db_items = cursor.execute("""
        SELECT COUNT(*), 
               SUM(CASE WHEN summary IS NOT NULL AND summary != '' AND summary != '[]' THEN 1 ELSE 0 END)
        FROM papers 
        WHERE topic_slug = 'advances_in_cucurbitaceae_rese'
    """).fetchone()
    print(f"DB items for this topic: total={db_items[0]}, with_summary={db_items[1]}")

conn.close()
