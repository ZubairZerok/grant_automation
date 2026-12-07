import sys
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from api.main import trends

# 1. List some institutions and count their papers
DB_PATH = ROOT / "database" / "bau_research.db"
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
print("Available institutions and their paper counts:")
insts = conn.execute("""
    SELECT i.slug, i.name, COUNT(pi.paper_id) as paper_count 
    FROM institutions i
    JOIN paper_institutions pi ON i.slug = pi.institution_slug
    GROUP BY i.slug ORDER BY paper_count DESC LIMIT 5
""").fetchall()
for inst in insts:
    print(f"  {inst['slug']}: {inst['name']} ({inst['paper_count']} papers)")

if insts:
    test_slug = insts[0]['slug']
    print(f"\nSelected test slug: '{test_slug}'")
else:
    test_slug = "bsmrau"
    print(f"\nNo institutions with papers found. Using fallback slug: '{test_slug}'")
conn.close()

print("\nTesting trends() without filter...")
try:
    res = trends()
    print("Default call success!")
    print("Keys returned:", list(res.keys()))
    print("Yearly counts count:", len(res["yearly_by_group"]))
    print("Hot topics count:", len(res["hot_topics"]))
    print("Keywords count:", len(res["top_keywords"]))
    print("Citations count:", len(res["citations_over_time"]))
except Exception as e:
    print("Default call failed:", e)

print(f"\nTesting trends() with institution filter '{test_slug}'...")
try:
    res_filtered = trends(institution=test_slug)
    print("Filtered call success!")
    print("Keys returned:", list(res_filtered.keys()))
    print("Yearly counts count:", len(res_filtered["yearly_by_group"]))
    print("Hot topics count:", len(res_filtered["hot_topics"]))
    print("Keywords count:", len(res_filtered["top_keywords"]))
    print("Citations count:", len(res_filtered["citations_over_time"]))
    if len(res_filtered["yearly_by_group"]) > 0:
        print("Filtered Yearly counts sample:", res_filtered["yearly_by_group"][:2])
    if len(res_filtered["citations_over_time"]) > 0:
        print("Filtered Citations sample:", res_filtered["citations_over_time"][:2])
except Exception as e:
    print("Filtered call failed:", e)
