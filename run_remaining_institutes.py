"""
run_remaining_institutes.py
===========================
Orchestrates the parallel analysis for all remaining agricultural institutions.
Prioritizes totally untouched (0% analyzed) institutes first, then running/partial ones.
Runs at 100 concurrency with the provided API key.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.institutions import INSTITUTIONS

PROCESSED_DIR = ROOT / "data" / "processed" / "institutes"
INTELLIGENCE_DIR = ROOT / "data" / "intelligence" / "institutes"

import os

API_KEY = os.environ.get("GEMINI_API_KEY", "")
CONCURRENCY = 20

def get_progress():
    untouched = []
    partial = []
    
    for inst in INSTITUTIONS:
        slug = inst["slug"]
        if slug == "bau": # Skip legacy
            continue
            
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
                
        if expected == 0:
            continue # No papers to process
            
        if analyzed >= expected:
            continue # Already completed
            
        record = {
            "slug": slug,
            "name": inst["name"],
            "expected": expected,
            "analyzed": analyzed,
            "pct": (analyzed / expected * 100) if expected > 0 else 0
        }
        
        if analyzed == 0:
            untouched.append(record)
        else:
            partial.append(record)
            
    return untouched, partial

def main():
    untouched, partial = get_progress()
    
    # Prioritize untouched first
    queue = untouched + partial
    
    if not queue:
        print("No remaining institutes to analyze!")
        return

    print("=" * 70)
    print("RESUMING INSTITUTE ANALYSIS PIPELINE")
    print(f"Concurrency: {CONCURRENCY}")
    print(f"Total Institutes to process: {len(queue)}")
    print(f"  - Untouched: {len(untouched)}")
    print(f"  - Partial: {len(partial)}")
    print("=" * 70)
    
    print("\nQueue Priority List:")
    for idx, inst in enumerate(queue, 1):
        status = "Untouched" if inst["analyzed"] == 0 else f"Partial ({inst['analyzed']}/{inst['expected']} - {inst['pct']:.0f}%)"
        print(f"  {idx:2d}. {inst['name']} ({inst['slug']}) - {status}")
    print("=" * 70)
    
    time.sleep(3) # Give user a moment to review the plan

    for idx, inst in enumerate(queue, 1):
        slug = inst["slug"]
        name = inst["name"]
        print(f"\n[{idx}/{len(queue)}] Starting analysis for {name} ({slug})...")
        
        cmd = [
            sys.executable,
            "run_parallel_analysis.py",
            "--slug", slug,
            "--concurrency", str(CONCURRENCY),
            "--api-key", API_KEY
        ]
        
        start_time = time.time()
        try:
            result = subprocess.run(cmd, cwd=str(ROOT))
            elapsed = time.time() - start_time
            
            if result.returncode == 0:
                print(f"[{idx}/{len(queue)}] [OK] Finished {slug} in {elapsed:.1f}s")
            else:
                print(f"[{idx}/{len(queue)}] [FAIL] Failed/Aborted {slug} (exit code {result.returncode}) after {elapsed:.1f}s")
                print("Stopping orchestrator execution pool due to non-zero exit code.")
                sys.exit(result.returncode)
                
        except Exception as e:
            print(f"[{idx}/{len(queue)}] [FAIL] Exception running {slug}: {e}")
            sys.exit(1)

    print("\n" + "=" * 70)
    print("All targeted institutes processed successfully!")
    print("=" * 70)

if __name__ == "__main__":
    main()
