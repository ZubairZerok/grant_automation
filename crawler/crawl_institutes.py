"""
crawler/crawl_institutes.py
===========================
OpenAlex crawler for multi-institution agricultural research papers.
Queries works by ROR or raw affiliation name, and saves raw JSON responses.

Usage:
    python crawler/crawl_institutes.py                    # crawl all institutes
    python crawler/crawl_institutes.py --slug habiganj_agri # crawl a single institute
    python crawler/crawl_institutes.py --skip-existing    # skip already crawled files
"""

import argparse
import json
import sys
import time
from pathlib import Path
import requests
import urllib.parse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.institutions import INSTITUTIONS, get_institution
from engine.topics import TOPICS

RAW_DIR = ROOT / "data" / "raw" / "institutes"
RAW_DIR.mkdir(parents=True, exist_ok=True)

PER_PAGE = 200
RATE_DELAY = 0.25
USER_AGENT = "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"


def crawl_institute(inst: dict, topic_ids: set) -> list[dict]:
    """Fetch all works for a given institution using cursor pagination."""
    slug = inst["slug"]
    inst_type = inst["type"]
    
    # Construct base filter
    if inst_type == "ror":
        base_filter = f"institutions.ror:{inst['ror']}"
    elif inst_type == "raw_affiliation":
        base_filter = f"raw_affiliation_strings.search:{inst['query']}"
    else:
        raise ValueError(f"Unknown institution type: {inst_type}")
        
    all_papers = []
    cursor = "*"
    page = 1
    
    print(f"  Crawling {inst['name']} ({inst_type})...")
    
    while True:
        escaped_filter = urllib.parse.quote(base_filter)
        url = f"https://api.openalex.org/works?filter={escaped_filter}&per_page={PER_PAGE}&cursor={cursor}"
        
        try:
            resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
            resp.raise_for_status()
        except requests.RequestException as e:
            print(f"    [err] Request failed for {slug} page {page}: {e}")
            break
            
        data = resp.json()
        results = data.get("results", [])
        if not results:
            break
            
        # Add results
        all_papers.extend(results)
        print(f"    Page {page}: Fetched {len(results)} works (Total cumulative: {len(all_papers)})")
        
        # Get next cursor
        next_cursor = data.get("meta", {}).get("next_cursor")
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
        page += 1
        time.sleep(RATE_DELAY)
        
    # Apply local filtering if topics_only is set (for PSTU and IUBAT)
    if inst.get("topics_only"):
        original_count = len(all_papers)
        filtered_papers = []
        for p in all_papers:
            topic_obj = p.get("primary_topic") or {}
            topic_id = topic_obj.get("id")
            if topic_id and topic_id in topic_ids:
                filtered_papers.append(p)
        all_papers = filtered_papers
        print(f"    [filter] Filtered from {original_count} down to {len(all_papers)} papers matching our topics.")
        
    return all_papers


def main():
    parser = argparse.ArgumentParser(description="Crawl multi-institution papers from OpenAlex")
    parser.add_argument("--slug", type=str, help="Crawl a single institution by slug")
    parser.add_argument("--skip-existing", action="store_true", help="Skip institutions with existing raw files")
    args = parser.parse_args()

    # Get set of all registered topic IDs
    topic_ids = {t["topic_id"] for t in TOPICS if t.get("topic_id")}

    if args.slug:
        inst_to_crawl = [get_institution(args.slug)]
    else:
        # Crawl all new ones, excluding the default 'bau' which has been analyzed
        inst_to_crawl = [inst for inst in INSTITUTIONS if inst["slug"] != "bau"]

    print(f"\n{'='*60}")
    print(f"Multi-Institution OpenAlex Crawler — {len(inst_to_crawl)} target(s)")
    print(f"{'='*60}\n")

    total_crawled = 0
    for inst in inst_to_crawl:
        slug = inst["slug"]
        out_file = RAW_DIR / f"{slug}_raw.json"
        
        if args.skip_existing and out_file.exists():
            print(f"  [skip] Skipping {inst['name']} -- raw file exists")
            continue
            
        start_time = time.time()
        papers = crawl_institute(inst, topic_ids)
        duration = time.time() - start_time
        
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(papers, f, indent=4, ensure_ascii=False)
            
        print(f"  [ok] Saved {len(papers)} papers -> {out_file.name} ({duration:.1f}s)\n")
        total_crawled += len(papers)

    print(f"\n{'='*60}")
    print(f"Crawl completed. Total papers fetched: {total_crawled}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
