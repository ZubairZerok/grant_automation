import sqlite3
import json
from pathlib import Path

ROOT = Path("d:/bau-research-engine")

conn = sqlite3.connect(ROOT / "database/bau_research.db")
total_db = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
analyzed_db = conn.execute("SELECT COUNT(*) FROM papers WHERE findings IS NOT NULL AND findings != '[]' AND findings != ''").fetchone()[0]
unanalyzed_db = total_db - analyzed_db

print(f"Total in DB: {total_db}")
print(f"Analyzed in DB: {analyzed_db}")
print(f"Unanalyzed in DB: {unanalyzed_db}")

# Check institute files
inst_dir = ROOT / "data" / "processed" / "institutes"
inst_intel_dir = ROOT / "data" / "intelligence" / "institutes"
inst_stats = []
if inst_dir.exists():
    for f in inst_dir.glob("*_processed.json"):
        slug = f.name.replace("_processed.json", "")
        log_f = inst_intel_dir / f"{slug}_intelligence_log.json"
        
        proc_count = len(json.loads(f.read_text(encoding="utf-8")))
        done_count = 0
        if log_f.exists():
            try:
                log_data = json.loads(log_f.read_text(encoding="utf-8"))
                done_count = len(log_data.get("processed_ids", []))
            except:
                pass
        remaining = proc_count - done_count
        inst_stats.append((slug, proc_count, done_count, remaining))

total_inst_proc = sum(s[1] for s in inst_stats)
total_inst_done = sum(s[2] for s in inst_stats)
total_inst_rem = sum(s[3] for s in inst_stats)

print(f"\nInstitutes: Total papers={total_inst_proc}, Done={total_inst_done}, Remaining={total_inst_rem}")
print("Top institutes with remaining papers:")
for s in sorted(inst_stats, key=lambda x: x[3], reverse=True)[:15]:
    print(f"  {s[0]}: total={s[1]}, done={s[2]}, remaining={s[3]}")
