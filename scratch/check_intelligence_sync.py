import sqlite3
import json
from pathlib import Path

# Check data/intelligence/*.json and data/intelligence/institutes/*.json
intel_dir = Path("data/intelligence")
inst_intel_dir = Path("data/intelligence/institutes")

topic_analyzed_ids = set()
for log_file in intel_dir.glob("*_intelligence_log.json"):
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            topic_analyzed_ids.update(data.get("processed_ids", []))
    except Exception as e:
        pass

inst_analyzed_ids = set()
for log_file in inst_intel_dir.glob("*_intelligence_log.json"):
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            inst_analyzed_ids.update(data.get("processed_ids", []))
    except Exception as e:
        pass

all_json_analyzed_ids = topic_analyzed_ids.union(inst_analyzed_ids)

print(f"Unique paper IDs in topic intelligence logs: {len(topic_analyzed_ids)}")
print(f"Unique paper IDs in institute intelligence logs: {len(inst_analyzed_ids)}")
print(f"Total unique paper IDs in all intelligence logs: {len(all_json_analyzed_ids)}")

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

db_analyzed_ids = set(r[0] for r in cursor.execute("SELECT id FROM papers WHERE summary IS NOT NULL AND summary != '' AND summary != '[]'").fetchall())
print(f"Unique paper IDs with summary in DB: {len(db_analyzed_ids)}")

# Check overlap
in_json_not_db = all_json_analyzed_ids - db_analyzed_ids
in_db_not_json = db_analyzed_ids - all_json_analyzed_ids
print(f"In JSON logs but NOT in DB as analyzed: {len(in_json_not_db)}")
print(f"In DB as analyzed but NOT in JSON logs: {len(in_db_not_json)}")

# Also check what processed_at means for papers without summary
no_summary_has_processed = cursor.execute("""
    SELECT COUNT(*) FROM papers 
    WHERE (summary IS NULL OR summary = '' OR summary = '[]')
      AND (processed_at IS NOT NULL AND processed_at != '')
""").fetchone()[0]
print(f"Papers with no summary but having processed_at: {no_summary_has_processed}")

# Let's inspect a few sample papers with processed_at but no summary
sample = cursor.execute("""
    SELECT id, title, year, topic_slug, processed_at, summary, findings 
    FROM papers 
    WHERE (summary IS NULL OR summary = '' OR summary = '[]')
      AND (processed_at IS NOT NULL AND processed_at != '')
    LIMIT 3
""").fetchall()
print(f"Sample of no-summary with processed_at: {sample}")

conn.close()
