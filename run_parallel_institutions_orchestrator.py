import json
import subprocess
import sys
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.institutions import INSTITUTIONS

PROCESSED_DIR = ROOT / "data" / "processed" / "institutes"
INTELLIGENCE_DIR = ROOT / "data" / "intelligence" / "institutes"

API_KEY = "fe_oa_f521928572465fbea8ae1fa4546d546c4f62e776018970ae"
CONCURRENCY = 20
MAX_PARALLEL_PROCESSES = 3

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

def run_analysis(inst, idx, total):
    slug = inst["slug"]
    name = inst["name"]
    print(f"[{idx}/{total}] Launching parallel analysis for {name} ({slug})...")
    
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
            print(f"[OK] Finished {name} ({slug}) in {elapsed:.1f}s")
            return slug, True, elapsed
        else:
            print(f"[FAIL] Failed/Aborted {name} ({slug}) (exit code {result.returncode}) after {elapsed:.1f}s")
            return slug, False, elapsed
            
    except Exception as e:
        print(f"[FAIL] Exception running {name} ({slug}): {e}")
        return slug, False, 0

def main():
    untouched, partial = get_progress()
    queue = untouched + partial
    
    if not queue:
        print("No remaining institutes to analyze!")
        return

    print("=" * 70)
    print("RESUMING PARALLEL INSTITUTE ANALYSIS PIPELINE")
    print(f"Max Parallel Processes: {MAX_PARALLEL_PROCESSES}")
    print(f"Concurrency per process: {CONCURRENCY}")
    print(f"Total Institutes to process: {len(queue)}")
    print(f"  - Untouched: {len(untouched)}")
    print(f"  - Partial: {len(partial)}")
    print("=" * 70)
    
    print("\nQueue Priority List:")
    for idx, inst in enumerate(queue, 1):
        status = "Untouched" if inst["analyzed"] == 0 else f"Partial ({inst['analyzed']}/{inst['expected']} - {inst['pct']:.0f}%)"
        print(f"  {idx:2d}. {inst['name']} ({inst['slug']}) - {status}")
    print("=" * 70)
    
    time.sleep(3)

    print("\nStarting ThreadPoolExecutor for concurrent process execution...")
    
    completed_results = []
    with ThreadPoolExecutor(max_workers=MAX_PARALLEL_PROCESSES) as executor:
        futures = {
            executor.submit(run_analysis, inst, idx, len(queue)): inst
            for idx, inst in enumerate(queue, 1)
        }
        
        for future in as_completed(futures):
            inst = futures[future]
            try:
                slug, success, elapsed = future.result()
                completed_results.append((slug, success, elapsed))
            except Exception as e:
                print(f"[ERROR] Worker future for {inst['slug']} raised exception: {e}")
                completed_results.append((inst["slug"], False, 0))

    print("\n" + "=" * 70)
    print("All targeted processes executed.")
    print("Summary of results:")
    for slug, success, elapsed in completed_results:
        status = "OK" if success else "FAIL"
        print(f"  - {slug:<25}: {status:<5} ({elapsed:.1f}s)")
    print("=" * 70)

if __name__ == "__main__":
    main()
