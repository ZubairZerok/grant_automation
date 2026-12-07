"""
check_institutes_progress.py
============================
Monitor progress of the multi-institution AI analysis pipeline.
Calculates number of papers processed, analyzed, and progress percentage.
"""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.institutions import INSTITUTIONS

PROCESSED_DIR = ROOT / "data" / "processed" / "institutes"
INTELLIGENCE_DIR = ROOT / "data" / "intelligence" / "institutes"

def main():
    institutes = [inst for inst in INSTITUTIONS if inst["slug"] != "bau"]
    
    print(f"\n{'='*75}")
    print("Multi-Institution AI Analysis Progress Tracker")
    print(f"{'='*75}\n")
    print(f"{'Institution Slug':<25} | {'Progress':<13} | {'%':<5} | {'Status':<10}")
    print("-" * 75)

    total_expected = 0
    total_analyzed = 0
    running_count = 0
    completed_count = 0
    pending_count = 0

    for inst in institutes:
        slug = inst["slug"]
        processed_file = PROCESSED_DIR / f"{slug}_processed.json"
        log_file = INTELLIGENCE_DIR / f"{slug}_intelligence_log.json"
        
        # Determine total expected papers from processed file
        expected = 0
        if processed_file.exists():
            try:
                with open(processed_file, "r", encoding="utf-8") as f:
                    expected = len(json.load(f))
            except Exception:
                pass
        
        # Determine analyzed papers count from intelligence log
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
        
        pct = (analyzed / expected * 100) if expected > 0 else 0
        
        if expected == 0:
            status = "No data"
            pending_count += 1
        elif analyzed >= expected:
            status = "Completed"
            completed_count += 1
        elif analyzed > 0:
            status = "Running"
            running_count += 1
        else:
            status = "Pending"
            pending_count += 1
            
        print(f"{slug:<25} | {analyzed:>5}/{expected:<7} | {pct:>3.0f}% | {status:<10}")

    overall_pct = (total_analyzed / total_expected * 100) if total_expected > 0 else 0
    
    print("\n" + "=" * 75)
    print("OVERALL SUMMARY")
    print("=" * 75)
    print(f"Total Papers Analyzed: {total_analyzed}/{total_expected} ({overall_pct:.2f}%) | Remaining: {total_expected - total_analyzed}")
    print(f"Institutions Summary : {completed_count} Completed | {running_count} Running | {pending_count} Pending/No-Data")
    print("=" * 75 + "\n")

if __name__ == "__main__":
    main()
