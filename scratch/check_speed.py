import os
import json
import time
from pathlib import Path

ROOT = Path("d:/bau-research-engine")
INTELLIGENCE_DIR = ROOT / "data" / "intelligence"

def main():
    # Find all log files in INTELLIGENCE_DIR and its subdirectories
    log_files = list(INTELLIGENCE_DIR.glob("*_intelligence_log.json"))
    inst_log_dir = INTELLIGENCE_DIR / "institutes"
    if inst_log_dir.exists():
        log_files.extend(list(inst_log_dir.glob("*_intelligence_log.json")))
        
    print(f"Found {len(log_files)} log files.")
    
    # Let's count total processed ids and see the most recent modified time
    total_processed = 0
    recent_files = []
    
    for f in log_files:
        try:
            mtime = f.stat().st_mtime
            with open(f, "r", encoding="utf-8") as file:
                data = json.load(file)
                count = len(data.get("processed_ids", []))
                total_processed += count
                if time.time() - mtime < 300: # modified in last 5 minutes
                    recent_files.append((f.name, count, time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mtime))))
        except Exception as e:
            pass
            
    print(f"Total processed papers across all logs: {total_processed}")
    print(f"Log files updated in the last 5 minutes: {len(recent_files)}")
    for name, count, mtime in sorted(recent_files, key=lambda x: x[2], reverse=True):
        print(f"  - {name}: {count} papers (last updated at {mtime})")

if __name__ == "__main__":
    main()
