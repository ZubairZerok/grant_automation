"""
crawler/crawl_topics.py
=======================
Multi-topic OpenAlex crawler for BAU research papers.

Fetches papers for each topic in the registry and saves raw JSON files.

Usage:
    python crawler/crawl_topics.py                     # crawl all new topics
    python crawler/crawl_topics.py --topic vibrio       # crawl one topic
    python crawler/crawl_topics.py --all                # include legacy fish_biology
    python crawler/crawl_topics.py --skip-existing      # skip topics with existing raw files
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.topics import TOPICS, BAU_ROR, get_topic, new_slugs, all_slugs

import requests

RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

PER_PAGE = 200          # OpenAlex max per page
RATE_DELAY = 0.25       # Seconds between API calls (polite crawling)
USER_AGENT = "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"


def raw_path(slug: str) -> Path:
    """Return path to raw JSON file for a topic."""
    return RAW_DIR / f"{slug}_raw.json"


def crawl_topic(topic: dict) -> list[dict]:
    """
    Fetch all papers for a single topic from OpenAlex.
    Returns list of raw paper dicts.
    """
    slug = topic["slug"]
    topic_id = topic["topic_id"]
    expected = topic["expected_count"]

    pages = max(1, math.ceil(expected / PER_PAGE) + 1)  # +1 safety margin

    all_papers = []
    seen_ids = set()

    print(f"  Crawling {slug} (topic: {topic_id}, ~{expected} papers)...")

    for page in range(1, pages + 1):
        url = (
            "https://api.openalex.org/works"
            f"?filter=institutions.ror:{BAU_ROR},"
            f"primary_topic.id:{topic_id}"
            f"&per_page={PER_PAGE}&page={page}"
        )

        try:
            resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
            resp.raise_for_status()
        except requests.RequestException as e:
            print(f"    [err] Page {page} failed: {e}")
            break

        data = resp.json()
        papers = data.get("results", [])

        if not papers:
            break

        # Deduplicate within topic
        new_count = 0
        for p in papers:
            pid = p.get("id")
            if pid and pid not in seen_ids:
                seen_ids.add(pid)
                all_papers.append(p)
                new_count += 1

        print(f"    Page {page}: {new_count} new papers (total: {len(all_papers)})")
        time.sleep(RATE_DELAY)

    return all_papers


def main():
    parser = argparse.ArgumentParser(description="Crawl BAU papers from OpenAlex by topic")
    parser.add_argument("--topic", type=str, help="Crawl a single topic by slug")
    parser.add_argument("--all", action="store_true", help="Include legacy fish_biology topic")
    parser.add_argument("--skip-existing", action="store_true", help="Skip topics with existing raw files")
    args = parser.parse_args()

    if args.topic:
        topics_to_crawl = [get_topic(args.topic)]
    elif args.all:
        topics_to_crawl = TOPICS
    else:
        # Default: only new topics (skip legacy fish_biology)
        topics_to_crawl = [t for t in TOPICS if "legacy_files" not in t]

    total_fetched = 0

    print(f"\n{'='*60}")
    print(f"BAU OpenAlex Crawler — {len(topics_to_crawl)} topics to crawl")
    print(f"{'='*60}\n")

    for topic in topics_to_crawl:
        slug = topic["slug"]
        out = raw_path(slug)

        if args.skip_existing and out.exists():
            print(f"  [skip] Skipping {slug} -- raw file already exists")
            continue

        papers = crawl_topic(topic)
        total_fetched += len(papers)

        # Save
        with open(out, "w", encoding="utf-8") as f:
            json.dump(papers, f, indent=4, ensure_ascii=False)

        print(f"  [ok] Saved {len(papers)} papers -> {out.name}\n")

    print(f"\n{'='*60}")
    print(f"Crawl complete. Total papers fetched: {total_fetched}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
