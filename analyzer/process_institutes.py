"""
analyzer/process_institutes.py
==============================
Processor: converts raw institution OpenAlex JSON → clean processed JSON.
Extracts: id, title, year, citations, doi, journal, authors, keywords, abstract, and mapped topic_slug.

Usage:
    python analyzer/process_institutes.py                     # process all raw files
    python analyzer/process_institutes.py --slug habiganj_agri # process single institute
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.institutions import INSTITUTIONS, get_institution
from engine.topics import TOPICS
from analyzer.process_topics import process_paper

RAW_DIR = ROOT / "data" / "raw" / "institutes"
PROC_DIR = ROOT / "data" / "processed" / "institutes"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def process_institute(inst: dict, topic_map: dict) -> int:
    """Clean all papers for a single institution."""
    slug = inst["slug"]
    raw_file = RAW_DIR / f"{slug}_raw.json"
    out_file = PROC_DIR / f"{slug}_processed.json"

    if not raw_file.exists():
        print(f"  [skip] Skipping {inst['name']} -- raw file not found: {raw_file.name}")
        return 0

    with open(raw_file, "r", encoding="utf-8") as f:
        papers = json.load(f)

    processed = []
    for p in papers:
        # Determine topic slug based on OpenAlex primary topic
        primary_topic_id = (p.get("primary_topic") or {}).get("id")
        topic_slug = topic_map.get(primary_topic_id)
        
        # Process using generic fields extractor
        clean_paper = process_paper(p, topic_slug)
        processed.append(clean_paper)

    with_abstract = sum(1 for p in processed if p["abstract"])
    no_abstract = len(processed) - with_abstract

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(processed, f, indent=4, ensure_ascii=False)

    print(f"  [ok] {inst['name']}: {len(processed)} papers -> {out_file.name} "
          f"(abstracts: {with_abstract}, no abstract: {no_abstract})")
    return len(processed)


def main():
    parser = argparse.ArgumentParser(description="Process raw institution data → clean JSON")
    parser.add_argument("--slug", type=str, help="Process a single institution by slug")
    args = parser.parse_args()

    # Create mapping from OpenAlex topic ID to our topic slug
    topic_map = {t["topic_id"]: t["slug"] for t in TOPICS if t.get("topic_id")}

    if args.slug:
        insts = [get_institution(args.slug)]
    else:
        insts = [inst for inst in INSTITUTIONS if inst["slug"] != "bau"]

    print(f"\n{'='*60}")
    print(f"Processing raw data for {len(insts)} institution(s)")
    print(f"{'='*60}\n")

    total = 0
    for inst in insts:
        total += process_institute(inst, topic_map)

    print(f"\n{'='*60}")
    print(f"Done. Total papers processed: {total}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
