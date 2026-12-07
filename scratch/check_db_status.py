import sqlite3
import json
from pathlib import Path

conn = sqlite3.connect("database/bau_research.db")
total_papers = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
analyzed_papers = conn.execute("SELECT COUNT(*) FROM papers WHERE findings IS NOT NULL AND findings != '[]' AND findings != ''").fetchone()[0]
with_gaps = conn.execute("SELECT COUNT(*) FROM papers WHERE research_gaps IS NOT NULL AND research_gaps != '[]' AND research_gaps != ''").fetchone()[0]
with_pathway = conn.execute("SELECT COUNT(*) FROM papers WHERE research_to_product_pathway IS NOT NULL AND research_to_product_pathway != ''").fetchone()[0]
total_opps = conn.execute("SELECT COUNT(*) FROM commercialization_opps").fetchone()[0]

print(f"Total papers in DB: {total_papers}")
print(f"Papers with findings: {analyzed_papers}")
print(f"Papers with research gaps: {with_gaps}")
print(f"Papers with pathway: {with_pathway}")
print(f"Total commercialization opps: {total_opps}")

# Check files in data/processed and data/intelligence
proc_dir = Path("data/processed")
if proc_dir.exists():
    print("\n--- data/processed ---")
    for f in proc_dir.glob("*.json"):
        try:
            items = json.loads(f.read_text(encoding="utf-8"))
            print(f"  {f.name}: {len(items)} papers")
        except Exception as e:
            print(f"  {f.name}: error {e}")

intel_dir = Path("data/intelligence")
if intel_dir.exists():
    print("\n--- data/intelligence ---")
    for f in intel_dir.glob("*.json"):
        if "log" not in f.name:
            try:
                items = json.loads(f.read_text(encoding="utf-8"))
                print(f"  {f.name}: {len(items)} items")
            except Exception as e:
                print(f"  {f.name}: error {e}")
        else:
            try:
                log_data = json.loads(f.read_text(encoding="utf-8"))
                print(f"  [LOG] {f.name}: {len(log_data.get('processed_ids', []))} processed")
            except Exception as e:
                print(f"  [LOG] {f.name}: error {e}")
