"""
analyzer/process_topics.py
==========================
Generic processor: converts raw OpenAlex JSON → clean processed JSON.

Applies to any topic. Extracts: id, title, year, citations, doi,
journal, authors, keywords, abstract (reconstructed from inverted index).

Usage:
    python analyzer/process_topics.py                    # process all new topics
    python analyzer/process_topics.py --topic vibrio     # process one topic
    python analyzer/process_topics.py --all              # include legacy fish_biology
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.topics import TOPICS, get_topic, new_slugs

RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def reconstruct_abstract(inverted_index: dict | None) -> str:
    """Rebuild abstract text from OpenAlex inverted index format."""
    if not inverted_index:
        return ""
    words = []
    for word, positions in inverted_index.items():
        for pos in positions:
            words.append((pos, word))
    words.sort()
    return " ".join(word for _, word in words)


def process_paper(paper: dict, topic_slug: str) -> dict:
    """Extract clean fields from a single raw OpenAlex paper dict."""
    # Authors
    authors = []
    for authorship in paper.get("authorships", []):
        author = authorship.get("author", {})
        name = author.get("display_name")
        if name:
            authors.append(name)

    # Journal
    primary_location = paper.get("primary_location") or {}
    source = primary_location.get("source") or {}
    journal = source.get("display_name", "")

    # Keywords
    keywords = []
    for kw in paper.get("keywords", []):
        name = kw.get("display_name")
        if name:
            keywords.append(name)

    # Abstract
    abstract = reconstruct_abstract(paper.get("abstract_inverted_index"))

    return {
        "id": paper.get("id"),
        "title": paper.get("title"),
        "year": paper.get("publication_year"),
        "citations": paper.get("cited_by_count"),
        "doi": paper.get("doi"),
        "journal": journal,
        "authors": authors,
        "keywords": keywords,
        "abstract": abstract,
        "topic_slug": topic_slug,
    }


def process_topic(topic: dict):
    """Process all papers for a single topic."""
    slug = topic["slug"]

    # Determine file paths
    if "legacy_files" in topic:
        raw_file = RAW_DIR / topic["legacy_files"]["raw"]
        out_file = PROC_DIR / topic["legacy_files"]["processed"]
    else:
        raw_file = RAW_DIR / f"{slug}_raw.json"
        out_file = PROC_DIR / f"{slug}_processed.json"

    if not raw_file.exists():
        print(f"  [skip] Skipping {slug} -- raw file not found: {raw_file.name}")
        return 0

    with open(raw_file, "r", encoding="utf-8") as f:
        papers = json.load(f)

    processed = [process_paper(p, slug) for p in papers]

    # Stats
    with_abstract = sum(1 for p in processed if p["abstract"])
    no_abstract = len(processed) - with_abstract

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(processed, f, indent=4, ensure_ascii=False)

    print(f"  [ok] {slug}: {len(processed)} papers -> {out_file.name}  "
          f"(abstracts: {with_abstract}, no abstract: {no_abstract})")
    return len(processed)


def main():
    parser = argparse.ArgumentParser(description="Process raw OpenAlex data → clean JSON")
    parser.add_argument("--topic", type=str, help="Process a single topic by slug")
    parser.add_argument("--all", action="store_true", help="Include legacy fish_biology topic")
    args = parser.parse_args()

    if args.topic:
        topics = [get_topic(args.topic)]
    elif args.all:
        topics = TOPICS
    else:
        topics = [t for t in TOPICS if "legacy_files" not in t]

    print(f"\n{'='*60}")
    print(f"Processing {len(topics)} topics")
    print(f"{'='*60}\n")

    total = 0
    for t in topics:
        total += process_topic(t)

    print(f"\n{'='*60}")
    print(f"Done. Total papers processed: {total}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
