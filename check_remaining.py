import json
import os
from engine.topics import TOPICS

def check_remaining():
    intelligence_dir = "data/intelligence"
    pending_topics = []
    
    for t in TOPICS:
        if "legacy_files" in t:
            continue
            
        slug = t["slug"]
        expected = t.get("expected_count", 0)
        group = t.get("group", "unknown")
        
        # Check log file
        log_path = os.path.join(intelligence_dir, f"{slug}_intelligence_log.json")
        processed_count = 0
        if os.path.exists(log_path):
            try:
                with open(log_path, "r", encoding="utf-8") as f:
                    log_data = json.load(f)
                    processed_count = len(log_data.get("processed_ids", []))
            except Exception:
                pass
                
        if processed_count < expected:
            pending_topics.append({
                "group": group,
                "slug": slug,
                "processed": processed_count,
                "expected": expected,
            })
            
    print(f"Total pending topics: {len(pending_topics)}")
    for p in pending_topics:
        print(f"{p['group']:<6} | {p['slug']:<35} | {p['processed']:>4}/{p['expected']:<4}")

if __name__ == "__main__":
    check_remaining()
