"""
run_batch_prep.py
=================
Phase 2+3 helper: crawls and processes a set of topic groups.

Usage:
    python run_batch_prep.py              # crawl + process all 43 new topics
    python run_batch_prep.py --group A    # only Group A topics
    python run_batch_prep.py --group B C  # Groups B and C
    python run_batch_prep.py --skip-crawl # only process (if already crawled)
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.topics import TOPICS

PYTHON = str(ROOT / ".venv" / "Scripts" / "python")


def get_slugs_for_groups(groups: list[str]) -> list[str]:
    """Return slugs for topics belonging to the given groups."""
    out = []
    for t in TOPICS:
        if "legacy_files" in t:
            continue  # skip fish_biology
        grp = t.get("group")
        if grp and grp in groups:
            out.append(t["slug"])
    return out


def main():
    parser = argparse.ArgumentParser(description="Crawl + Process BAU topic groups")
    parser.add_argument(
        "--group", nargs="*", metavar="G",
        help="Groups to process (A, B, C, D, E, F, G). Default: all."
    )
    parser.add_argument(
        "--skip-crawl", action="store_true",
        help="Skip crawl step (use if raw files already exist)"
    )
    parser.add_argument(
        "--skip-process", action="store_true",
        help="Skip process step"
    )
    args = parser.parse_args()

    groups = args.group if args.group else ["A", "B", "C", "D", "E", "F", "G"]
    slugs = get_slugs_for_groups(groups)

    if not slugs:
        print(f"No topics found for groups: {groups}")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"Batch Prep -- Groups: {groups}  Topics: {len(slugs)}")
    print(f"Slugs: {', '.join(slugs)}")
    print(f"{'='*60}\n")

    # ── CRAWL ──────────────────────────────────────────────────────
    if not args.skip_crawl:
        print(f"[CRAWL] Fetching {len(slugs)} topics from OpenAlex...\n")
        for slug in slugs:
            print(f"  Crawling: {slug}")
            result = subprocess.run(
                [PYTHON, "crawler/crawl_topics.py", "--topic", slug],
                cwd=ROOT, capture_output=False
            )
            if result.returncode != 0:
                print(f"  [ERR] Crawl failed for {slug}")

    # ── PROCESS ────────────────────────────────────────────────────
    if not args.skip_process:
        print(f"\n[PROCESS] Cleaning {len(slugs)} raw topic files...\n")
        for slug in slugs:
            print(f"  Processing: {slug}")
            result = subprocess.run(
                [PYTHON, "analyzer/process_topics.py", "--topic", slug],
                cwd=ROOT, capture_output=False
            )
            if result.returncode != 0:
                print(f"  [ERR] Process failed for {slug}")

    print(f"\n{'='*60}")
    print(f"Batch prep complete for groups: {groups}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
