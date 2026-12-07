import json
import os
from engine.topics import TOPICS

def check_progress():
    intelligence_dir = "data/intelligence"
    
    group_stats = {
        "aqua": {"total_expected": 0, "processed": 0, "topics_done": 0, "total_topics": 0},
        "A": {"total_expected": 0, "processed": 0, "topics_done": 0, "total_topics": 0},
        "B": {"total_expected": 0, "processed": 0, "topics_done": 0, "total_topics": 0},
        "C": {"total_expected": 0, "processed": 0, "topics_done": 0, "total_topics": 0},
        "D": {"total_expected": 0, "processed": 0, "topics_done": 0, "total_topics": 0},
        "E": {"total_expected": 0, "processed": 0, "topics_done": 0, "total_topics": 0},
        "F": {"total_expected": 0, "processed": 0, "topics_done": 0, "total_topics": 0},
        "G": {"total_expected": 0, "processed": 0, "topics_done": 0, "total_topics": 0},
    }
    
    print(f"{'Group':<6} | {'Topic Slug':<25} | {'Progress':<12} | {'%':<5} | {'Status':<10}")
    print("-" * 68)
    
    for t in TOPICS:
        if "legacy_files" in t:
            continue
            
        slug = t["slug"]
        expected = t.get("expected_count", 0)
        group = t.get("group", "unknown")
        
        if group not in group_stats:
            group_stats[group] = {"total_expected": 0, "processed": 0, "topics_done": 0, "total_topics": 0}
            
        group_stats[group]["total_expected"] += expected
        group_stats[group]["total_topics"] += 1
        
        # Check log file
        log_path = os.path.join(intelligence_dir, f"{slug}_intelligence_log.json")
        processed_count = 0
        if os.path.exists(log_path):
            try:
                with open(log_path, "r", encoding="utf-8") as f:
                    log_data = json.load(f)
                    processed_count = len(log_data.get("processed_ids", []))
            except Exception:
                pass
                
        group_stats[group]["processed"] += processed_count
        
        pct = (processed_count / expected * 100) if expected > 0 else 0
        status = "Pending"
        if processed_count >= expected:
            status = "Completed"
            group_stats[group]["topics_done"] += 1
        elif processed_count > 0:
            status = "Running"
            
        print(f"{group:<6} | {slug:<25} | {processed_count:>5}/{expected:<5} | {pct:>3.0f}% | {status:<10}")
        
    print("\n" + "=" * 68)
    print("SUMMARY BY GROUP")
    print("=" * 68)
    print(f"{'Group':<6} | {'Topics Done':<11} | {'Papers Done':<11} | {'Overall %'}")
    print("-" * 68)
    for grp, stats in group_stats.items():
        topics_str = f"{stats['topics_done']}/{stats['total_topics']}"
        papers_str = f"{stats['processed']}/{stats['total_expected']}"
        pct = (stats['processed'] / stats['total_expected'] * 100) if stats['total_expected'] > 0 else 0
        print(f"{grp:<6} | {topics_str:<11} | {papers_str:<11} | {pct:>5.1f}%")

    # Calculate overall stats
    overall_expected = sum(stats['total_expected'] for stats in group_stats.values())
    overall_processed = sum(stats['processed'] for stats in group_stats.values())
    overall_left = overall_expected - overall_processed
    overall_paper_pct = (overall_processed / overall_expected * 100) if overall_expected > 0 else 0
    
    overall_topics_total = sum(stats['total_topics'] for stats in group_stats.values())
    overall_topics_done = sum(stats['topics_done'] for stats in group_stats.values())
    overall_topics_left = overall_topics_total - overall_topics_done
    overall_topic_pct = (overall_topics_done / overall_topics_total * 100) if overall_topics_total > 0 else 0

    print("=" * 68)
    print("OVERALL SUMMARY")
    print("=" * 68)
    print(f"Total Papers Done: {overall_processed}/{overall_expected} ({overall_paper_pct:.1f}%) | Remaining: {overall_left}")
    print(f"Total Topics Done: {overall_topics_done}/{overall_topics_total} ({overall_topic_pct:.1f}%) | Remaining: {overall_topics_left}")

if __name__ == "__main__":
    check_progress()
