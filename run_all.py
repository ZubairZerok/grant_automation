"""
run_all.py
==========
Full pipeline orchestrator: crawl → process → analyze.

Usage:
    python run_all.py                         # full pipeline, all new topics
    python run_all.py --step crawl            # only crawl
    python run_all.py --step process          # only process
    python run_all.py --step analyze          # only analyze
    python run_all.py --topic vibrio          # full pipeline for one topic
    python run_all.py --include-legacy        # include fish_biology in pipeline
    python run_all.py --step analyze --limit 2  # smoke test analyze
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = str(ROOT / ".venv" / "Scripts" / "python")


def run_step(script: str, extra_args: list[str] = None):
    """Run a Python script with optional extra arguments."""
    cmd = [PYTHON, script] + (extra_args or [])
    print(f"\n  -> Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=str(ROOT))
    if result.returncode != 0:
        print(f"  [err] {script} failed with exit code {result.returncode}")
        sys.exit(result.returncode)


def main():
    parser = argparse.ArgumentParser(description="Full BAU Research Pipeline: crawl → process → analyze")
    parser.add_argument("--step", choices=["crawl", "process", "analyze"], help="Run only one step")
    parser.add_argument("--topic", type=str, help="Run pipeline for one topic only")
    parser.add_argument("--include-legacy", action="store_true", help="Include fish_biology (legacy) topic")
    parser.add_argument("--limit", type=int, help="Limit papers per topic in analyze step")
    parser.add_argument("--reset", action="store_true", help="Reset analysis progress")
    args = parser.parse_args()

    steps = [args.step] if args.step else ["crawl", "process", "analyze"]

    print(f"\n{'='*60}")
    print(f"BAU Research Intelligence Pipeline")
    print(f"Steps: {', '.join(steps)}")
    print(f"{'='*60}")

    # ── Crawl ──────────────────────────────────────────────────────
    if "crawl" in steps:
        crawl_args = []
        if args.topic:
            crawl_args += ["--topic", args.topic]
        elif args.include_legacy:
            crawl_args += ["--all"]
        # else: default crawls only new topics
        run_step("crawler/crawl_topics.py", crawl_args)

    # ── Process ────────────────────────────────────────────────────
    if "process" in steps:
        proc_args = []
        if args.topic:
            proc_args += ["--topic", args.topic]
        elif args.include_legacy:
            proc_args += ["--all"]
        run_step("analyzer/process_topics.py", proc_args)

    # ── Analyze ────────────────────────────────────────────────────
    if "analyze" in steps:
        analyze_args = []
        if args.topic:
            analyze_args += ["--topic", args.topic]
        else:
            analyze_args += ["--all-topics"]
        if args.limit:
            analyze_args += ["--limit", str(args.limit)]
        if args.reset:
            analyze_args += ["--reset"]
        run_step("run_engine.py", analyze_args)

    print(f"\n{'='*60}")
    print(f"Pipeline complete!")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
