"""Deep audit of the BAU Research Engine database and data pipeline."""
import sqlite3
import json
import os
from pathlib import Path

DB = "database/bau_research.db"
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

print("=" * 70)
print("  DEEP AUDIT: BAU Research Intelligence Engine")
print("=" * 70)

# 1. Core table counts
print("\n[1] CORE TABLE COUNTS")
for t in ['papers','authors','topics','institutions','paper_institutions',
          'paper_authors','commercialization_opps','business_ideas',
          'funding_opportunities','customer_segments','statistical_methods',
          'keywords','paper_keywords','scholar_stats','topic_stats']:
    try:
        n = c.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]
        print(f"  {t:30s} {n:>8,}")
    except:
        print(f"  {t:30s}  MISSING!")

# 2. Analysis coverage
print("\n[2] ANALYSIS COVERAGE")
total = c.execute('SELECT COUNT(*) FROM papers').fetchone()[0]
analyzed = c.execute("SELECT COUNT(*) FROM papers WHERE summary IS NOT NULL AND summary != ''").fetchone()[0]
print(f"  Total papers:     {total:,}")
print(f"  Analyzed:         {analyzed:,}")
print(f"  Unanalyzed:       {total - analyzed:,}")
print(f"  Analysis rate:    {analyzed/total*100:.1f}%")

# 3. Orphan / unlinked data
print("\n[3] DATA INTEGRITY (Orphans & Missing Links)")
no_topic = c.execute('SELECT COUNT(*) FROM papers WHERE topic_slug IS NULL').fetchone()[0]
no_authors = c.execute('SELECT COUNT(*) FROM papers WHERE id NOT IN (SELECT DISTINCT paper_id FROM paper_authors)').fetchone()[0]
no_inst = c.execute('SELECT COUNT(*) FROM papers WHERE id NOT IN (SELECT DISTINCT paper_id FROM paper_institutions)').fetchone()[0]
no_comops = c.execute("SELECT COUNT(*) FROM papers WHERE summary != '' AND summary IS NOT NULL AND id NOT IN (SELECT DISTINCT paper_id FROM commercialization_opps)").fetchone()[0]
no_keywords = c.execute('SELECT COUNT(*) FROM papers WHERE id NOT IN (SELECT DISTINCT paper_id FROM paper_keywords)').fetchone()[0]
empty_findings = c.execute("SELECT COUNT(*) FROM papers WHERE findings IS NULL OR findings = '' OR findings = '[]'").fetchone()[0]
empty_gaps = c.execute("SELECT COUNT(*) FROM papers WHERE research_gaps IS NULL OR research_gaps = '' OR research_gaps = '[]'").fetchone()[0]

print(f"  Papers with NO topic_slug:           {no_topic:,}")
print(f"  Papers with NO authors linked:       {no_authors:,}")
print(f"  Papers with NO institution linked:   {no_inst:,}")
print(f"  Papers with NO keywords:             {no_keywords:,}")
print(f"  Analyzed papers w/o commerc. opps:   {no_comops:,}")
print(f"  Papers with empty findings:          {empty_findings:,}")
print(f"  Papers with empty research_gaps:     {empty_gaps:,}")

# 4. Topic stats coverage
print("\n[4] TOPIC STATS COVERAGE")
topic_total = c.execute('SELECT COUNT(*) FROM topics').fetchone()[0]
topic_stats_count = c.execute('SELECT COUNT(*) FROM topic_stats').fetchone()[0]
print(f"  Topics registered:  {topic_total}")
print(f"  Topics with stats:  {topic_stats_count}")
print(f"  Topics MISSING stats: {topic_total - topic_stats_count}")

zero_topics = c.execute("""
    SELECT t.slug, t.name FROM topics t
    LEFT JOIN topic_stats ts ON t.slug=ts.topic_slug
    WHERE ts.total_papers IS NULL OR ts.total_papers=0
""").fetchall()
print(f"  Topics with 0 analyzed papers: {len(zero_topics)}")
for r in zero_topics[:15]:
    print(f"    - {r[0]}")

# 5. Scholar stats
print("\n[5] SCHOLAR STATS")
total_authors = c.execute('SELECT COUNT(*) FROM authors').fetchone()[0]
authors_with_stats = c.execute('SELECT COUNT(*) FROM scholar_stats').fetchone()[0]
h0 = c.execute('SELECT COUNT(*) FROM scholar_stats WHERE h_index = 0').fetchone()[0]
print(f"  Total authors:         {total_authors:,}")
print(f"  Authors with stats:    {authors_with_stats:,}")
print(f"  Authors MISSING stats: {total_authors - authors_with_stats:,}")
print(f"  Scholars with h=0:     {h0:,}")

# h_index_5yr and i10_index populated?
h5 = c.execute('SELECT COUNT(*) FROM scholar_stats WHERE h_index_5yr > 0').fetchone()[0]
i10 = c.execute('SELECT COUNT(*) FROM scholar_stats WHERE i10_index > 0').fetchone()[0]
vel = c.execute('SELECT COUNT(*) FROM scholar_stats WHERE velocity_score > 0').fetchone()[0]
cis = c.execute('SELECT COUNT(*) FROM scholar_stats WHERE commercial_impact_score > 0').fetchone()[0]
print(f"  Scholars with h_index_5yr > 0:       {h5:,}")
print(f"  Scholars with i10_index > 0:         {i10:,}")
print(f"  Scholars with velocity_score > 0:    {vel:,}")
print(f"  Scholars with commercial_impact > 0: {cis:,}")

# 6. Commercialization Opportunities quality
print("\n[6] COMMERCIALIZATION OPPS QUALITY")
total_opps = c.execute('SELECT COUNT(*) FROM commercialization_opps').fetchone()[0]
print(f"  Total opps: {total_opps:,}")
type_dist = c.execute("SELECT type, COUNT(*) as cnt FROM commercialization_opps GROUP BY type ORDER BY cnt DESC").fetchall()
for r in type_dist:
    print(f"    {r[0]:40s} {r[1]:>6,}")

empty_idea = c.execute("SELECT COUNT(*) FROM commercialization_opps WHERE idea IS NULL OR idea = ''").fetchone()[0]
empty_type = c.execute("SELECT COUNT(*) FROM commercialization_opps WHERE type IS NULL OR type = ''").fetchone()[0]
print(f"  Opps with empty idea: {empty_idea}")
print(f"  Opps with empty type: {empty_type}")

# 7. Funding quality
print("\n[7] FUNDING DATA QUALITY")
total_fund = c.execute('SELECT COUNT(*) FROM funding_opportunities').fetchone()[0]
empty_fund = c.execute("SELECT COUNT(*) FROM funding_opportunities WHERE funder_name IS NULL OR funder_name = ''").fetchone()[0]
unique_funders = c.execute("SELECT COUNT(DISTINCT funder_name) FROM funding_opportunities WHERE funder_name != ''").fetchone()[0]
print(f"  Total funding mentions:    {total_fund:,}")
print(f"  Empty funder names:        {empty_fund:,}")
print(f"  Unique funders:            {unique_funders:,}")

# 8. Data pipeline - raw/processed/intelligence file counts
print("\n[8] DATA PIPELINE FILE COUNTS")
raw_dir = Path("data/raw")
proc_dir = Path("data/processed")
intel_dir = Path("data/intelligence")

raw_files = list(raw_dir.glob("*_raw.json")) if raw_dir.exists() else []
proc_files = list(proc_dir.glob("*_processed.json")) if proc_dir.exists() else []
intel_files = list(intel_dir.glob("*_intelligence.json")) if intel_dir.exists() else []

raw_inst = list((raw_dir / "institutes").glob("*_raw.json")) if (raw_dir / "institutes").exists() else []
proc_inst = list((proc_dir / "institutes").glob("*_processed.json")) if (proc_dir / "institutes").exists() else []
intel_inst = list((intel_dir / "institutes").glob("*_intelligence.json")) if (intel_dir / "institutes").exists() else []

print(f"  Topic RAW files:       {len(raw_files)}")
print(f"  Topic PROCESSED files: {len(proc_files)}")
print(f"  Topic INTEL files:     {len(intel_files)}")
print(f"  Inst RAW files:        {len(raw_inst)}")
print(f"  Inst PROCESSED files:  {len(proc_inst)}")
print(f"  Inst INTEL files:      {len(intel_inst)}")

# Topics that have been crawled but NOT analyzed
crawled_slugs = {f.stem.replace("_raw", "") for f in raw_files}
processed_slugs = {f.stem.replace("_processed", "") for f in proc_files}
intel_slugs = {f.stem.replace("_intelligence", "") for f in intel_files}

not_processed = crawled_slugs - processed_slugs
not_analyzed = processed_slugs - intel_slugs

print(f"\n  Crawled but NOT processed:  {len(not_processed)}")
for s in sorted(not_processed)[:10]: print(f"    - {s}")
print(f"  Processed but NOT analyzed: {len(not_analyzed)}")
for s in sorted(not_analyzed)[:10]: print(f"    - {s}")

# 9. Sample intelligence quality check
print("\n[9] INTELLIGENCE QUALITY SPOT CHECK")
sample = c.execute("""
    SELECT p.id, p.title, p.summary, p.methodology, p.findings, p.research_gaps,
           p.research_to_product_pathway, p.bangladesh_context
    FROM papers p
    WHERE p.summary IS NOT NULL AND p.summary != ''
    ORDER BY RANDOM() LIMIT 5
""").fetchall()

for i, r in enumerate(sample):
    title = (r[1] or "")[:60]
    summary_len = len(r[2] or "")
    methodology_len = len(r[3] or "")
    try:
        findings = json.loads(r[4] or "[]")
    except:
        findings = []
    try:
        gaps = json.loads(r[5] or "[]")
    except:
        gaps = []
    pathway_len = len(r[6] or "")
    bd_len = len(r[7] or "")
    
    print(f"\n  Paper {i+1}: {title}...")
    print(f"    Summary:     {summary_len} chars")
    print(f"    Methodology: {methodology_len} chars")
    print(f"    Findings:    {len(findings)} items")
    print(f"    Gaps:        {len(gaps)} items")
    print(f"    Pathway:     {pathway_len} chars")
    print(f"    BD Context:  {bd_len} chars")

# 10. Year distribution
print("\n[10] YEAR DISTRIBUTION (papers)")
rows = c.execute('SELECT year, COUNT(*) as cnt FROM papers WHERE year IS NOT NULL GROUP BY year ORDER BY year').fetchall()
for r in rows:
    bar = "#" * min(r[1]//20, 50)
    print(f"  {r[0]}: {r[1]:>5} {bar}")

# 11. Institution paper counts
print("\n[11] INSTITUTION PAPER COUNTS")
inst_rows = c.execute("""
    SELECT i.slug, i.name, COUNT(DISTINCT pi.paper_id) as cnt
    FROM institutions i
    LEFT JOIN paper_institutions pi ON i.slug = pi.institution_slug
    GROUP BY i.slug ORDER BY cnt DESC
""").fetchall()
for r in inst_rows:
    print(f"  {r[0]:25s} {r[1]:45s} {r[2]:>6,}")

# 12. DB size
print(f"\n[12] DATABASE SIZE")
db_size = os.path.getsize(DB) / (1024*1024)
print(f"  {DB}: {db_size:.1f} MB")

# 13. Frontend pages vs API endpoints
print("\n[13] FRONTEND PAGES (from app/src/app)")
app_dir = Path("app/src/app")
if app_dir.exists():
    for d in sorted(app_dir.iterdir()):
        if d.is_dir() and not d.name.startswith('.'):
            has_page = (d / "page.tsx").exists()
            has_slug = any(dd.is_dir() and dd.name.startswith("[") for dd in d.iterdir()) if d.is_dir() else False
            print(f"  /{d.name:20s} page.tsx={'YES' if has_page else 'NO ':3s}  dynamic={'YES' if has_slug else 'NO ':3s}")

# 14. Check for HTML tags in text fields
print("\n[14] HTML TAG CONTAMINATION CHECK")
html_in_summary = c.execute("SELECT COUNT(*) FROM papers WHERE summary LIKE '%<i>%' OR summary LIKE '%<b>%' OR summary LIKE '%<sub>%' OR summary LIKE '%<sup>%'").fetchone()[0]
html_in_findings = c.execute("SELECT COUNT(*) FROM papers WHERE findings LIKE '%<i>%' OR findings LIKE '%<b>%'").fetchone()[0]
html_in_titles = c.execute("SELECT COUNT(*) FROM papers WHERE title LIKE '%<i>%' OR title LIKE '%<b>%' OR title LIKE '%<sub>%' OR title LIKE '%<sup>%'").fetchone()[0]
html_in_opps = c.execute("SELECT COUNT(*) FROM commercialization_opps WHERE idea LIKE '%<i>%' OR idea LIKE '%<b>%'").fetchone()[0]
print(f"  Papers with HTML in title:    {html_in_titles}")
print(f"  Papers with HTML in summary:  {html_in_summary}")
print(f"  Papers with HTML in findings: {html_in_findings}")
print(f"  Opps with HTML in idea:       {html_in_opps}")

# Sample titles with HTML
if html_in_titles > 0:
    samples = c.execute("SELECT title FROM papers WHERE title LIKE '%<i>%' OR title LIKE '%<sub>%' LIMIT 5").fetchall()
    print("  Sample HTML-contaminated titles:")
    for r in samples:
        print(f"    - {r[0][:100]}")

print("\n" + "=" * 70)
print("  AUDIT COMPLETE")
print("=" * 70)
c.close()
