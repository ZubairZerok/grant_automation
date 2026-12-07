import sqlite3
import json
import glob
import os
from pathlib import Path

DB_PATH = Path('database/bau_research.db')
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 60)
print("1. PAPERS TABLE AUDIT")
print("=" * 60)
total_papers = cursor.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
print(f"Total rows in papers: {total_papers}")

# Check nulls vs empty strings vs populated
summary_stats = cursor.execute("""
    SELECT 
        SUM(CASE WHEN summary IS NOT NULL AND summary != '' AND summary != '[]' THEN 1 ELSE 0 END) as has_summary,
        SUM(CASE WHEN methodology IS NOT NULL AND methodology != '' AND methodology != '[]' THEN 1 ELSE 0 END) as has_methodology,
        SUM(CASE WHEN findings IS NOT NULL AND findings != '' AND findings != '[]' THEN 1 ELSE 0 END) as has_findings,
        SUM(CASE WHEN research_gaps IS NOT NULL AND research_gaps != '' AND research_gaps != '[]' THEN 1 ELSE 0 END) as has_gaps,
        SUM(CASE WHEN research_to_product_pathway IS NOT NULL AND research_to_product_pathway != '' AND research_to_product_pathway != '[]' THEN 1 ELSE 0 END) as has_pathway,
        SUM(CASE WHEN bangladesh_context IS NOT NULL AND bangladesh_context != '' AND bangladesh_context != '[]' THEN 1 ELSE 0 END) as has_bgd_ctx,
        SUM(CASE WHEN processed_at IS NOT NULL AND processed_at != '' THEN 1 ELSE 0 END) as has_processed_at
    FROM papers
""").fetchone()

for key in summary_stats.keys():
    cnt = summary_stats[key]
    print(f"  {key:<20}: {cnt:>6} ({cnt/total_papers*100:.2f}%)")

# Detailed check of any analysis field being populated:
any_analysis = cursor.execute("""
    SELECT COUNT(*) FROM papers 
    WHERE (summary IS NOT NULL AND summary != '' AND summary != '[]')
       OR (methodology IS NOT NULL AND methodology != '' AND methodology != '[]')
       OR (findings IS NOT NULL AND findings != '' AND findings != '[]')
       OR (research_gaps IS NOT NULL AND research_gaps != '' AND research_gaps != '[]')
       OR (research_to_product_pathway IS NOT NULL AND research_to_product_pathway != '' AND research_to_product_pathway != '[]')
       OR (bangladesh_context IS NOT NULL AND bangladesh_context != '' AND bangladesh_context != '[]')
""").fetchone()[0]
print(f"Papers with AT LEAST ONE analysis field populated: {any_analysis} ({any_analysis/total_papers*100:.2f}%)")

all_analysis = cursor.execute("""
    SELECT COUNT(*) FROM papers 
    WHERE (summary IS NOT NULL AND summary != '' AND summary != '[]')
      AND (methodology IS NOT NULL AND methodology != '' AND methodology != '[]')
      AND (findings IS NOT NULL AND findings != '' AND findings != '[]')
      AND (research_gaps IS NOT NULL AND research_gaps != '' AND research_gaps != '[]')
      AND (research_to_product_pathway IS NOT NULL AND research_to_product_pathway != '' AND research_to_product_pathway != '[]')
      AND (bangladesh_context IS NOT NULL AND bangladesh_context != '' AND bangladesh_context != '[]')
""").fetchone()[0]
print(f"Papers with ALL SIX core analysis fields populated: {all_analysis} ({all_analysis/total_papers*100:.2f}%)")

no_analysis = cursor.execute("""
    SELECT COUNT(*) FROM papers 
    WHERE (summary IS NULL OR summary = '' OR summary = '[]')
      AND (methodology IS NULL OR methodology = '' OR methodology = '[]')
      AND (findings IS NULL OR findings = '' OR findings = '[]')
      AND (research_gaps IS NULL OR research_gaps = '' OR research_gaps = '[]')
      AND (research_to_product_pathway IS NULL OR research_to_product_pathway = '' OR research_to_product_pathway = '[]')
      AND (bangladesh_context IS NULL OR bangladesh_context = '' OR bangladesh_context = '[]')
""").fetchone()[0]
print(f"Papers with ZERO analysis fields (completely unanalyzed): {no_analysis} ({no_analysis/total_papers*100:.2f}%)")

# Check commercialization links
papers_linked_to_opps = cursor.execute("""
    SELECT COUNT(DISTINCT paper_id) FROM commercialization_opp_papers
""").fetchone()[0]
print(f"Papers linked to commercialization opportunities: {papers_linked_to_opps} ({papers_linked_to_opps/total_papers*100:.2f}%)")

print("\n" + "=" * 60)
print("2. PAPERS BY INSTITUTION & TOPIC AFFILIATION")
print("=" * 60)
papers_with_topic = cursor.execute("SELECT COUNT(*) FROM papers WHERE topic_slug IS NOT NULL AND topic_slug != ''").fetchone()[0]
papers_without_topic = cursor.execute("SELECT COUNT(*) FROM papers WHERE topic_slug IS NULL OR topic_slug = ''").fetchone()[0]
print(f"Papers with topic_slug: {papers_with_topic}")
print(f"Papers without topic_slug: {papers_without_topic}")

# Papers with institution link
papers_with_inst_link = cursor.execute("SELECT COUNT(DISTINCT paper_id) FROM paper_institutions").fetchone()[0]
print(f"Papers with institution link in paper_institutions: {papers_with_inst_link}")

# Check breakdown of analyzed vs unanalyzed by institution
print("\nInstitutions Breakdown (Papers total vs analyzed with summary):")
inst_rows = cursor.execute("""
    SELECT i.slug, i.name, COUNT(pi.paper_id) as total,
           SUM(CASE WHEN p.summary IS NOT NULL AND p.summary != '' AND p.summary != '[]' THEN 1 ELSE 0 END) as analyzed
    FROM institutions i
    LEFT JOIN paper_institutions pi ON i.slug = pi.institution_slug
    LEFT JOIN papers p ON pi.paper_id = p.id
    GROUP BY i.slug
    ORDER BY total DESC
""").fetchall()
for r in inst_rows:
    pct = (r['analyzed'] / r['total'] * 100) if r['total'] > 0 else 0
    print(f"  {r['slug']:<15} | Total: {r['total']:>5} | Analyzed: {r['analyzed']:>5} ({pct:>5.1f}%) | {r['name']}")

print("\n" + "=" * 60)
print("3. CHECKING RAW CRAWLS AND INTELLIGENCE FILES ON DISK")
print("=" * 60)
# Look into data/raw, data/processed, data/intelligence
for folder in ["data/raw", "data/raw/institutes", "data/processed", "data/processed/institutes", "data/intelligence", "data/intelligence/institutes"]:
    p = Path(folder)
    if p.exists():
        files = list(p.glob("*.json"))
        total_size = sum(f.stat().st_size for f in files)
        print(f"  {folder:<30}: {len(files):>4} files ({total_size / (1024*1024):.2f} MB)")
    else:
        print(f"  {folder:<30}: DOES NOT EXIST")

conn.close()
