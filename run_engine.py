"""
run_engine.py
=============
Top-level entry point for the Research-to-Commercialization Engine.

Usage:
    python run_engine.py                          # process fish (legacy default)
    python run_engine.py --topic aqua_nutrition    # process one topic
    python run_engine.py --all-topics              # process ALL topics
    python run_engine.py --group A                 # process Group A topics
    python run_engine.py --group B C               # process Groups B and C
    python run_engine.py --all-topics --limit 2    # smoke test all topics
    python run_engine.py --limit 3 --reset         # reprocess fish from scratch
"""

import argparse
from engine.pipeline import run
from engine.topics import TOPICS, all_slugs


def group_slugs(groups: list[str]) -> list[str]:
    """Return slugs for topics belonging to the given groups."""
    out = []
    for t in TOPICS:
        if "legacy_files" in t:
            continue  # skip legacy fish_biology
        grp = t.get("group")
        if grp and grp in groups:
            out.append(t["slug"])
    return out


def run_migration(topic_slug=None):
    """Run database migration in-process."""
    try:
        from database.migrate import main as migrate_main
        print(f"\n[database] Ingesting new analysis data into SQLite for {topic_slug or 'all topics'}...")
        migrate_main(topic_slug=topic_slug)
    except Exception as e:
        print(f"\n[database] Migration failed: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Research-to-Commercialization Engine -- deep paper analysis with AI"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        metavar="N",
        help="Only process N papers per topic (useful for smoke testing)"
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Ignore the progress log and reprocess all papers from scratch"
    )
    parser.add_argument(
        "--topic",
        type=str,
        default=None,
        metavar="SLUG",
        help="Process a single topic by slug (e.g., aqua_nutrition, vibrio)"
    )
    parser.add_argument(
        "--all-topics",
        action="store_true",
        help="Process ALL topics sequentially"
    )
    parser.add_argument(
        "--group",
        nargs="+",
        metavar="G",
        help="Process topics in one or more groups: A, B, C, D, E, F, G"
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=30,
        help="Number of concurrent workers (default: 30)"
    )
    args = parser.parse_args()

    if args.group:
        # Process topics belonging to specified group(s)
        slugs = group_slugs(args.group)
        if not slugs:
            print(f"No topics found for group(s): {args.group}")
            return

        groups_label = "+".join(args.group)
        print(f"\n{'='*60}")
        print(f"Processing Group(s) {groups_label} -- {len(slugs)} topics")
        print(f"Slugs: {', '.join(slugs)}")
        print(f"{'='*60}\n")

        for i, slug in enumerate(slugs, 1):
            print(f"\n{'-'*60}")
            print(f"  Topic {i}/{len(slugs)}: {slug}")
            print(f"{'-'*60}")
            run(limit=args.limit, reset=args.reset, topic_slug=slug, concurrency=args.concurrency)
            run_migration(slug)

        print(f"\n{'='*60}")
        print(f"GROUP(S) {groups_label} COMPLETE")
        print(f"{'='*60}")

    elif args.all_topics:
        # Process every topic in registry
        slugs = all_slugs()
        print(f"\n{'='*60}")
        print(f"Processing ALL {len(slugs)} topics")
        print(f"{'='*60}\n")

        for i, slug in enumerate(slugs, 1):
            print(f"\n{'-'*60}")
            print(f"  Topic {i}/{len(slugs)}: {slug}")
            print(f"{'-'*60}")
            run(limit=args.limit, reset=args.reset, topic_slug=slug, concurrency=args.concurrency)
            run_migration(slug)

        print(f"\n{'='*60}")
        print(f"ALL TOPICS COMPLETE")
        print(f"{'='*60}")

    elif args.topic:
        # Process one specific topic
        run(limit=args.limit, reset=args.reset, topic_slug=args.topic, concurrency=args.concurrency)
        run_migration(args.topic)

    else:
        # Legacy default: process fish_biology
        run(limit=args.limit, reset=args.reset, concurrency=args.concurrency)
        run_migration()


if __name__ == "__main__":
    main()
