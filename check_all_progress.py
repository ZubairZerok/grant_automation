import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.topics import TOPICS
from engine.institutions import INSTITUTIONS

PROCESSED_DIR = ROOT / "data" / "processed" / "institutes"
INTELLIGENCE_DIR = ROOT / "data" / "intelligence" / "institutes"
LEGACY_INTELLIGENCE_DIR = ROOT / "data" / "intelligence"

def get_legacy_stats():
    overall_expected = 0
    overall_processed = 0
    topics_total = 0
    topics_done = 0
    running_topics = 0
    
    for t in TOPICS:
        if "legacy_files" in t:
            continue
            
        slug = t["slug"]
        expected = t.get("expected_count", 0)
        overall_expected += expected
        topics_total += 1
        
        # Check log file
        log_path = os.path.join(LEGACY_INTELLIGENCE_DIR, f"{slug}_intelligence_log.json")
        processed_count = 0
        if os.path.exists(log_path):
            try:
                with open(log_path, "r", encoding="utf-8") as f:
                    log_data = json.load(f)
                    processed_count = len(log_data.get("processed_ids", []))
            except Exception:
                pass
                
        overall_processed += processed_count
        if processed_count >= expected and expected > 0:
            topics_done += 1
        elif processed_count > 0:
            running_topics += 1
            
    return {
        "expected": overall_expected,
        "processed": overall_processed,
        "total_topics": topics_total,
        "topics_done": topics_done,
        "running_topics": running_topics
    }

def get_institute_stats():
    institutes = [inst for inst in INSTITUTIONS if inst["slug"] != "bau"]
    total_expected = 0
    total_analyzed = 0
    running_count = 0
    completed_count = 0
    
    for inst in institutes:
        slug = inst["slug"]
        processed_file = PROCESSED_DIR / f"{slug}_processed.json"
        log_file = INTELLIGENCE_DIR / f"{slug}_intelligence_log.json"
        
        expected = 0
        if processed_file.exists():
            try:
                with open(processed_file, "r", encoding="utf-8") as f:
                    expected = len(json.load(f))
            except Exception:
                pass
        
        analyzed = 0
        if log_file.exists():
            try:
                with open(log_file, "r", encoding="utf-8") as f:
                    log_data = json.load(f)
                    analyzed = len(log_data.get("processed_ids", []))
            except Exception:
                pass
                
        total_expected += expected
        total_analyzed += analyzed
        
        if expected > 0:
            if analyzed >= expected:
                completed_count += 1
            elif analyzed > 0:
                running_count += 1
                
    return {
        "expected": total_expected,
        "analyzed": total_analyzed,
        "completed_institutes": completed_count,
        "running_institutes": running_count,
        "total_institutes": len(institutes)
    }

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    try:
        while True:
            clear_screen()
            legacy = get_legacy_stats()
            insts = get_institute_stats()
            
            legacy_pct = (legacy["processed"] / legacy["expected"] * 100) if legacy["expected"] > 0 else 0
            legacy_topics_pct = (legacy["topics_done"] / legacy["total_topics"] * 100) if legacy["total_topics"] > 0 else 0
            
            inst_pct = (insts["analyzed"] / insts["expected"] * 100) if insts["expected"] > 0 else 0
            inst_institutes_pct = (insts["completed_institutes"] / insts["total_institutes"] * 100) if insts["total_institutes"] > 0 else 0
            
            print("=" * 70)
            print("            BAU-RESEARCH-ENGINE CONSOLIDATED LIVE PROGRESS")
            print("=" * 70)
            print(" [1] LEGACY TOPIC-BASED ANALYSIS PIPELINE")
            print(" --------------------------------------------------------------------")
            print(f"  Papers Analyzed : {legacy['processed']:>5} / {legacy['expected']:<5} ({legacy_pct:>5.2f}%)")
            print(f"  Remaining Papers: {legacy['expected'] - legacy['processed']:>5}")
            print(f"  Topics Completed: {legacy['topics_done']:>3} / {legacy['total_topics']:<3}   ({legacy_topics_pct:>5.2f}%) [{legacy['running_topics']} Running]")
            print()
            print(" [2] NEWER INSTITUTE-BASED ANALYSIS PIPELINE")
            print(" --------------------------------------------------------------------")
            print(f"  Papers Analyzed : {insts['analyzed']:>5} / {insts['expected']:<5} ({inst_pct:>5.2f}%)")
            print(f"  Remaining Papers: {insts['expected'] - insts['analyzed']:>5}")
            print(f"  Insts Completed : {insts['completed_institutes']:>3} / {insts['total_institutes']:<3}   ({inst_institutes_pct:>5.2f}%) [{insts['running_institutes']} Running]")
            print("=" * 70)
            print(f" Last updated: {time.strftime('%Y-%m-%d %H:%M:%S')} (Ctrl+C to exit)")
            print("=" * 70)
            
            time.sleep(15)
    except KeyboardInterrupt:
        print("\nProgress monitoring stopped.")

if __name__ == "__main__":
    main()
