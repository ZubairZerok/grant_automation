import sqlite3
import json
from pathlib import Path
import sys

ROOT = Path("d:/bau-research-engine")
sys.path.insert(0, str(ROOT))
from engine.topics import TOPICS

conn = sqlite3.connect(ROOT / "database/bau_research.db")
total_db_papers = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
analyzed_db_papers = conn.execute("SELECT COUNT(*) FROM papers WHERE findings IS NOT NULL AND findings != '[]' AND findings != ''").fetchone()[0]
un_analyzed_db_papers = total_db_papers - analyzed_db_papers

print(f"Total papers in SQLite DB: {total_db_papers}")
print(f"Analyzed papers in SQLite DB: {analyzed_db_papers}")
print(f"Unanalyzed papers in SQLite DB: {un_analyzed_db_papers}")

# Check all topics
proc_dir = ROOT / "data" / "processed"
intel_dir = ROOT / "data" / "intelligence"

topic_stats = []
total_proc_papers = 0
total_intel_papers = 0

for t in TOPICS:
    slug = t["slug"]
    if "legacy_files" in t:
        p_file = proc_dir / t["legacy_files"]["processed"]
        i_file = intel_dir / t["legacy_files"]["intelligence"]
        l_file = intel_dir / t["legacy_files"]["log"]
    else:
        p_file = proc_dir / f"{slug}_processed.json"
        i_file = intel_dir / f"{slug}_intelligence.json"
        l_file = intel_dir / f"{slug}_intelligence_log.json"
    
    p_count = 0
    if p_file.exists():
        try:
            p_data = json.loads(p_file.read_text(encoding="utf-8"))
            p_count = len(p_data)
        except:
            pass
    total_proc_papers += p_count

    i_count = 0
    if i_file.exists():
        try:
            i_data = json.loads(i_file.read_text(encoding="utf-8"))
            i_count = len(i_data)
        except:
            pass
    total_intel_papers += i_count

    l_count = 0
    if l_file.exists():
        try:
            l_data = json.loads(l_file.read_text(encoding="utf-8"))
            l_count = len(l_data.get("processed_ids", []))
        except:
            pass

    if p_count != i_count or p_count == 0 or i_count == 0:
        topic_stats.append((slug, p_count, i_count, l_count))

print(f"\nTotal papers across all processed topics: {total_proc_papers}")
print(f"Total papers across all intelligence topic files: {total_intel_papers}")
print(f"Topics with discrepancy or 0 (p_count, intel_count, log_count): {len(topic_stats)}")
for s in topic_stats[:30]:
    print(f"  {s[0]}: processed={s[1]}, intel={s[2]}, log={s[3]}")
