import sqlite3
import json
import glob
from pathlib import Path

# Collect ALL valid analyses across all topic intelligence JSON files
topic_intel_files = glob.glob("data/intelligence/*_intelligence.json")
valid_by_id = {}

for fpath in topic_intel_files:
    if "_log.json" in fpath or "institutes" in fpath:
        continue
    try:
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                for p in data:
                    pid = p.get("id")
                    summary = p.get("summary")
                    if pid and summary and summary.strip() and summary != '[]':
                        valid_by_id[pid] = p
    except Exception as e:
        pass

print(f"Loaded {len(valid_by_id)} valid analyzed papers from topic intelligence files.")

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

# Find which ones in DB currently have empty summary
cursor.execute("SELECT id FROM papers WHERE summary IS NULL OR summary = '' OR summary = '[]'")
empty_db_ids = set(r[0] for r in cursor.fetchall())
print(f"Total papers with empty summary in DB: {len(empty_db_ids)}")

to_restore = [pid for pid in valid_by_id if pid in empty_db_ids]
print(f"Papers that CAN BE RESTORED from topic JSONs into DB: {len(to_restore)}")

updated = 0
for pid in to_restore:
    p = valid_by_id[pid]
    summary = p.get("summary", "")
    methodology = p.get("methodology", "")
    findings_json = json.dumps(p.get("findings", []), ensure_ascii=False)
    gaps_json = json.dumps(p.get("research_gaps", []), ensure_ascii=False)
    pathway = p.get("research_to_product_pathway", "")
    bgd_ctx = p.get("bangladesh_context", "")
    processed_at = p.get("processed_at", "")
    
    cursor.execute("""
        UPDATE papers
        SET summary = ?,
            methodology = ?,
            findings = ?,
            research_gaps = ?,
            research_to_product_pathway = ?,
            bangladesh_context = ?,
            processed_at = CASE WHEN processed_at IS NULL OR processed_at = '' THEN ? ELSE processed_at END
        WHERE id = ?
    """, (summary, methodology, findings_json, gaps_json, pathway, bgd_ctx, processed_at, pid))
    updated += 1

conn.commit()
print(f"Successfully restored and committed {updated} papers in SQLite DB!")

# Re-check analyzed count in DB
new_analyzed = cursor.execute("SELECT COUNT(*) FROM papers WHERE summary IS NOT NULL AND summary != '' AND summary != '[]'").fetchone()[0]
total_papers = cursor.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
print(f"New DB Analyzed Papers count: {new_analyzed} / {total_papers} ({new_analyzed/total_papers*100:.2f}%)")

conn.close()
