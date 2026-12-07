import sqlite3
import json
from pathlib import Path
import sys

ROOT = Path("d:/bau-research-engine")
conn = sqlite3.connect(ROOT / "database/bau_research.db")

cols = [r[1] for r in conn.execute("PRAGMA table_info(papers)").fetchall()]

rows = conn.execute("""
    SELECT 
        topic_slug,
        COUNT(*) as total,
        SUM(CASE WHEN findings IS NOT NULL AND findings != '[]' AND findings != '' THEN 1 ELSE 0 END) as analyzed,
        SUM(CASE WHEN findings IS NULL OR findings = '[]' OR findings = '' THEN 1 ELSE 0 END) as unanalyzed
    FROM papers
    GROUP BY topic_slug
    ORDER BY unanalyzed DESC
""").fetchall()

print(f"\nPapers by topic_slug (Total {len(rows)} topic slugs):")
print(f"{'Topic Slug':<45} | {'Total':<8} | {'Analyzed':<10} | {'Unanalyzed':<12}")
print("-" * 82)
for r in rows[:40]:
    t, total, analyzed, unanalyzed = r
    print(f"{str(t)[:45]:<45} | {total:<8} | {analyzed:<10} | {unanalyzed:<12}")

total_all = sum(r[1] for r in rows)
total_analyzed = sum(r[2] for r in rows)
total_unanalyzed = sum(r[3] for r in rows)
print("-" * 82)
print(f"{'TOTAL':<45} | {total_all:<8} | {total_analyzed:<10} | {total_unanalyzed:<12}")

# Also check how many papers have summary or methodology
with_summary = conn.execute("SELECT COUNT(*) FROM papers WHERE summary IS NOT NULL AND summary != ''").fetchone()[0]
with_method = conn.execute("SELECT COUNT(*) FROM papers WHERE methodology IS NOT NULL AND methodology != ''").fetchone()[0]
print(f"\nPapers with summary: {with_summary}")
print(f"Papers with methodology: {with_method}")
