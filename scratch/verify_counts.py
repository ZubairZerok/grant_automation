"""
verify_counts.py
================
Triple-check all numbers: source JSON files vs SQLite DB vs API endpoint.
Prints a clear report of everything shown on the website dashboard.
"""

import sys
import json
import glob
import sqlite3
import urllib.request
from pathlib import Path

# Force UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DB_PATH = ROOT / "database" / "bau_research.db"
INTEL_DIR = ROOT / "data" / "intelligence"
PROC_DIR = ROOT / "data" / "processed"

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

def q(sql, *args):
    return conn.execute(sql, args).fetchone()[0]

def qr(sql, *args):
    return conn.execute(sql, args).fetchall()

print("=" * 70)
print("   BAU RESEARCH ENGINE — TRIPLE-CHECK VERIFICATION REPORT")
print("=" * 70)

# ── 1. SOURCE FILE COUNTS ────────────────────────────────────────────────
print("\n[1] SOURCE FILE ANALYSIS")
print("-" * 50)

# Legacy topic files
topic_files = list(INTEL_DIR.glob("*_intelligence.json"))
# Exclude subdirectory (institutes/)
topic_files = [f for f in topic_files if f.parent == INTEL_DIR]

total_from_topic_jsons = 0
empty_files = []
blank_papers = 0
enriched_papers = 0

for f in topic_files:
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        total_from_topic_jsons += len(data)
        for p in data:
            if p.get("summary") and p.get("research_gaps") and p["research_gaps"] != []:
                enriched_papers += 1
            else:
                blank_papers += 1
        if not data:
            empty_files.append(f.name)
    except Exception as e:
        print(f"  ERROR reading {f.name}: {e}")

# Institute files
inst_intel_dir = INTEL_DIR / "institutes"
inst_files = list(inst_intel_dir.glob("*_intelligence.json")) if inst_intel_dir.exists() else []
total_from_inst_jsons = 0
for f in inst_files:
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        total_from_inst_jsons += len(data)
    except:
        pass

# Processed files (base papers, with full metadata)
proc_files = list(PROC_DIR.glob("*_processed.json"))
total_from_proc = 0
for f in proc_files:
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        total_from_proc += len(data)
    except:
        pass

inst_proc_dir = PROC_DIR / "institutes"
total_from_inst_proc = 0
if inst_proc_dir.exists():
    for f in inst_proc_dir.glob("*_processed.json"):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            total_from_inst_proc += len(data)
        except:
            pass

print(f"  Topic intelligence files: {len(topic_files)}")
print(f"  Total papers in topic JSONs: {total_from_topic_jsons:,}")
print(f"    -> Enriched (has summary + gaps): {enriched_papers:,}")
print(f"    -> Blank/Error stubs: {blank_papers:,}")
print(f"  Empty intelligence files: {len(empty_files)} {empty_files[:3] if empty_files else ''}")
print(f"  Institute intelligence files: {len(inst_files)}")
print(f"  Total papers in institute JSONs: {total_from_inst_jsons:,}")
print(f"  Topic processed (base) files: {len(proc_files)}")
print(f"  Total papers in topic processed: {total_from_proc:,}")
print(f"  Institute processed files: {len(list(inst_proc_dir.glob('*_processed.json'))) if inst_proc_dir.exists() else 0}")
print(f"  Total papers in institute processed: {total_from_inst_proc:,}")

# ── 2. DATABASE COUNTS ───────────────────────────────────────────────────
print("\n[2] DATABASE COUNTS (what the API queries)")
print("-" * 50)

db_total_papers = q("SELECT COUNT(*) FROM papers")
db_enriched = q("SELECT COUNT(*) FROM papers WHERE research_gaps IS NOT NULL AND research_gaps != '[]'")
db_blank = q("SELECT COUNT(*) FROM papers WHERE research_gaps IS NULL OR research_gaps = '[]'")
db_total_citations = q("SELECT SUM(citations) FROM papers") or 0
db_avg_citations = round(db_total_citations / db_total_papers, 1) if db_total_papers else 0

db_total_authors = q("""
    SELECT COUNT(*) FROM (
        SELECT CAST(id AS TEXT) FROM authors WHERE is_bau_faculty = 1
        UNION
        SELECT author_id FROM author_institutions ai
        JOIN institutions i ON i.slug = ai.institution_slug
    )
""")
db_total_all_authors = q("SELECT COUNT(*) FROM authors")

db_total_topics = q("SELECT COUNT(*) FROM topics")
db_topics_with_stats = q("SELECT COUNT(*) FROM topic_stats WHERE total_papers > 0")
db_total_biz_ideas = q("SELECT COUNT(*) FROM commercialization_opps")
db_total_saas = q("SELECT COUNT(*) FROM business_ideas WHERE is_saas=1")
db_total_gaps_from_stats = q("SELECT SUM(gap_count) FROM topic_stats") or 0
db_total_gaps_direct = q("""
    SELECT SUM(json_array_length(research_gaps))
    FROM papers
    WHERE research_gaps IS NOT NULL AND research_gaps != '[]' AND research_gaps != 'null'
""") or 0
db_total_institutions = q("SELECT COUNT(*) FROM institutions")
db_total_keywords = q("SELECT COUNT(DISTINCT keyword_id) FROM paper_keywords")

print(f"  Total papers in DB: {db_total_papers:,}")
print(f"    -> With research gaps (enriched): {db_enriched:,}")
print(f"    -> Blank/no gaps: {db_blank:,}")
print(f"  Total citations: {db_total_citations:,}")
print(f"  Avg citations per paper: {db_avg_citations}")
print(f"  Researchers (BAU + affiliated): {db_total_authors:,}  (all authors incl co-authors: {db_total_all_authors:,})")
print(f"  Topics in DB: {db_total_topics:,}")
print(f"    -> Topics with stats (papers > 0): {db_topics_with_stats:,}")
print(f"  Business/Commercialization ideas: {db_total_biz_ideas:,}")
print(f"  SaaS ideas: {db_total_saas:,}")
print(f"  Research gaps (from topic_stats SUM): {db_total_gaps_from_stats:,}")
print(f"  Research gaps (direct COUNT from papers): {db_total_gaps_direct:,}")
print(f"  Institutions: {db_total_institutions:,}")
print(f"  Unique keywords indexed: {db_total_keywords:,}")

# Paper-institution breakdown
print("\n  Paper-institution link breakdown:")
rows = qr("SELECT institution_slug, COUNT(*) as cnt FROM paper_institutions GROUP BY institution_slug ORDER BY cnt DESC LIMIT 10")
for r in rows:
    print(f"    {r[0]}: {r[1]:,} papers")

# ── 3. API LIVE CHECK ────────────────────────────────────────────────────
print("\n[3] LIVE API CHECK (what the website actually shows)")
print("-" * 50)
try:
    with urllib.request.urlopen("http://localhost:8000/api/dashboard", timeout=5) as resp:
        api_data = json.loads(resp.read())
    stats = api_data["stats"]
    print(f"  total_papers:    {stats['total_papers']:,}   {'✓' if stats['total_papers'] == db_total_papers else '✗ MISMATCH'}")
    print(f"  total_citations: {stats['total_citations']:,}   {'✓' if stats['total_citations'] == db_total_citations else '✗ MISMATCH'}")
    print(f"  total_authors:   {stats['total_authors']:,}   {'✓' if stats['total_authors'] == db_total_authors else '✗ MISMATCH'}")
    print(f"  total_topics:    {stats['total_topics']:,}   {'✓' if stats['total_topics'] == db_total_topics else '✗ MISMATCH'}")
    print(f"  total_biz_ideas: {stats['total_biz_ideas']:,}   {'✓' if stats['total_biz_ideas'] == db_total_biz_ideas else '✗ MISMATCH'}")
    print(f"  total_saas_ideas:{stats['total_saas_ideas']:,}   {'✓' if stats['total_saas_ideas'] == db_total_saas else '✗ MISMATCH'}")
    print(f"  total_gaps:      {stats['total_gaps']:,}   {'✓' if stats['total_gaps'] == db_total_gaps_from_stats else '✗ MISMATCH'}")
    print(f"  avg_citations (derived): {stats['total_citations'] // max(stats['total_papers'], 1)}")
except Exception as e:
    print(f"  Could not reach API: {e}")

# ── 4. DISCREPANCY ANALYSIS ──────────────────────────────────────────────
print("\n[4] DISCREPANCY ANALYSIS")
print("-" * 50)
# Papers in topic JSONs but not in DB
print(f"  Papers in topic JSONs (enriched): {enriched_papers:,}")
print(f"  Papers in DB (enriched):           {db_enriched:,}")
diff = enriched_papers - db_enriched
if diff == 0:
    print("  -> ✓ All enriched papers are in the DB!")
elif diff > 0:
    print(f"  -> ✗ {diff:,} papers in JSONs not yet in DB — run migration!")
else:
    print(f"  -> ✗ DB has {abs(diff):,} more enriched papers than JSONs (possible reprocess/update)")

print(f"\n  topic_stats gap count (sum): {db_total_gaps_from_stats:,}")
print(f"  Direct count from papers:    {db_total_gaps_direct:,}")
if db_total_gaps_from_stats == db_total_gaps_direct:
    print("  -> ✓ Gap counts match!")
else:
    diff_gaps = db_total_gaps_direct - db_total_gaps_from_stats
    print(f"  -> ✗ topic_stats is stale by {diff_gaps:,} gaps — needs migration refresh")

print("\n[5] TOP 10 TOPICS BY PAPERS IN DB")
print("-" * 50)
top_topics = qr("""
    SELECT t.slug, t.name, ts.total_papers, ts.total_citations, ts.gap_count, ts.biz_idea_count
    FROM topics t JOIN topic_stats ts ON t.slug = ts.topic_slug
    ORDER BY ts.total_papers DESC LIMIT 10
""")
for r in top_topics:
    print(f"  {r['slug'][:45]:<45} {r['total_papers']:>5} papers | {r['total_citations']:>8} cites | {r['gap_count']:>5} gaps")

conn.close()
print("\n" + "=" * 70)
print("   VERIFICATION COMPLETE")
print("=" * 70)
