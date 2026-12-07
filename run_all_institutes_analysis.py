"""
run_all_institutes_analysis.py
==============================
Orchestration script to run AI analysis sequentially for all 24 Bangladesh agricultural institutions.
Resumes automatically using the built-in pause/resume mechanism in run_parallel_analysis.py.
"""

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.institutions import INSTITUTIONS

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=999)
    parser.add_argument("--api-key", type=str, default="")
    parser.add_argument("--concurrency", type=int, default=50)
    args = parser.parse_args()

    print("=" * 60)
    print("Multi-Institution AI Analysis Orchestrator")
    print("=" * 60)

    # Filter out 'bau' and the ones running in resume_processes
    exclude = {"bau", "pstu", "exim_bank_agri", "barc", "bari"}
    institutes = [inst for inst in INSTITUTIONS if inst["slug"] not in exclude]
    
    # Apply slice
    institutes = institutes[args.start - 1 : args.end]
    
    print(f"Targeting {len(institutes)} institutions in sequence.")
    print("=" * 60)

    for idx, inst in enumerate(institutes, 1):
        slug = inst["slug"]
        name = inst["name"]
        
        print(f"\n[{idx}/{len(institutes)}] Starting analysis for {name} ({slug})...")
        
        cmd = [
            sys.executable,
            "run_parallel_analysis.py",
            "--slug", slug,
            "--concurrency", str(args.concurrency)
        ]
        if args.api_key:
            cmd.extend(["--api-key", args.api_key])
            
        start_time = time.time()
        try:
            result = subprocess.run(cmd, cwd=str(ROOT))
            elapsed = time.time() - start_time
            
            if result.returncode == 0:
                print(f"[{idx}/{len(institutes)}] [OK] Finished {slug} in {elapsed:.1f}s")
            else:
                print(f"[{idx}/{len(institutes)}] [FAIL] Failed/Aborted {slug} (exit code {result.returncode}) after {elapsed:.1f}s")
                print("Stopping orchestrator execution pool due to non-zero exit code.")
                sys.exit(result.returncode)
                
        except Exception as e:
            print(f"[{idx}/{len(institutes)}] [FAIL] Exception running {slug}: {e}")
            sys.exit(1)

    print("\n" + "=" * 60)
    print("Orchestrated analysis run complete across target institutions!")
    print("=" * 60)

if __name__ == "__main__":
    main()
