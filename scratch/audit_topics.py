"""
audit_topics.py — FULL TOPICS AUDIT
Cross-matches DB, API, topic_stats, topic registry, and frontend expectations.
"""
import sys, json, sqlite3, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DB = ROOT / "database" / "bau_research.db"
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

SEP = "=" * 72

# ─── 1. TOPICS REGISTRY vs DB ───────────────────────────────────────────
print(SEP)
print("  AUDIT 1: TOPICS REGISTRY vs DATABASE")
print(SEP)
try:
    from engine.topics import TOPICS
    reg_slugs = {t["slug"] for t in TOPICS}
    db_slugs = {r[0] for r in conn.execute("SELECT slug FROM topics").fetchall()}
    in_reg_not_db = reg_slugs - db_slugs
    in_db_not_reg = db_slugs - reg_slugs
    print(f"Topics in registry: {len(reg_slugs)}")
    print(f"Topics in DB: {len(db_slugs)}")
    print(f"In registry but NOT in DB: {sorted(in_reg_not_db)}")
    print(f"In DB but NOT in registry: {sorted(in_db_not_reg)}")
except Exception as e:
    print(f"Could not load TOPICS registry: {e}")

# ─── 2. TOPIC_STATS vs ACTUAL PAPERS TABLE ──────────────────────────────
print()
print(SEP)
print("  AUDIT 2: TOPIC_STATS ACCURACY vs ACTUAL papers TABLE")
print(SEP)
mismatches = conn.execute("""
    SELECT t.slug, t.name,
           COALESCE(ts.total_papers, 0) AS stats_papers,
           COUNT(p.id) AS actual_papers,
           COALESCE(ts.total_citations, 0) AS stats_citations,
           COALESCE(SUM(p.citations), 0) AS actual_citations,
           COALESCE(ts.gap_count, 0) AS stats_gaps,
           COALESCE(ts.biz_idea_count, 0) AS stats_biz,
           COUNT(co.id) AS actual_biz
    FROM topics t
    LEFT JOIN topic_stats ts ON t.slug = ts.topic_slug
    LEFT JOIN papers p ON p.topic_slug = t.slug
    LEFT JOIN commercialization_opps co ON co.paper_id = p.id
    GROUP BY t.slug
    ORDER BY ABS(COALESCE(ts.total_papers, 0) - COUNT(p.id)) DESC
""").fetchall()

paper_mismatches = [r for r in mismatches if abs(r["stats_papers"] - r["actual_papers"]) > 0]
citation_mismatches = [r for r in mismatches if abs(r["stats_citations"] - r["actual_citations"]) > 50]
biz_mismatches = [r for r in mismatches if abs(r["stats_biz"] - r["actual_biz"]) > 0]

print(f"Topics with paper count mismatch: {len(paper_mismatches)}")
for r in paper_mismatches[:15]:
    diff = r["actual_papers"] - r["stats_papers"]
    print(f"  [{r['slug'][:40]}] stats={r['stats_papers']}, actual={r['actual_papers']}, diff={diff:+d}")

print(f"\nTopics with citation mismatch > 50: {len(citation_mismatches)}")
for r in citation_mismatches[:10]:
    diff = r["actual_citations"] - r["stats_citations"]
    print(f"  [{r['slug'][:40]}] stats={r['stats_citations']:,}, actual={r['actual_citations']:,}, diff={diff:+,}")

print(f"\nTopics with biz_idea_count mismatch: {len(biz_mismatches)}")
for r in biz_mismatches[:10]:
    diff = r["actual_biz"] - r["stats_biz"]
    print(f"  [{r['slug'][:40]}] stats={r['stats_biz']}, actual={r['actual_biz']}, diff={diff:+d}")

# ─── 3. TOPICS WITH ZERO PAPERS ─────────────────────────────────────────
print()
print(SEP)
print("  AUDIT 3: TOPICS WITH 0 PAPERS IN DB")
print(SEP)
zero_paper_topics = conn.execute("""
    SELECT t.slug, t.name, t.group_code, COALESCE(ts.total_papers, 0) as stat_papers
    FROM topics t
    LEFT JOIN topic_stats ts ON t.slug = ts.topic_slug
    WHERE COALESCE(ts.total_papers, 0) = 0
    ORDER BY t.slug
""").fetchall()
print(f"Topics with 0 papers: {len(zero_paper_topics)}")
for r in zero_paper_topics:
    print(f"  {r['slug']} [{r['group_code']}]")

# ─── 4. PAPERS WITH NULL TOPIC_SLUG ─────────────────────────────────────
print()
print(SEP)
print("  AUDIT 4: PAPERS WITH NO TOPIC ASSIGNED")
print(SEP)
null_topic_count = conn.execute("SELECT COUNT(*) FROM papers WHERE topic_slug IS NULL").fetchone()[0]
total_papers = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
enriched_no_topic = conn.execute("""
    SELECT COUNT(*) FROM papers 
    WHERE topic_slug IS NULL 
    AND research_gaps IS NOT NULL AND research_gaps != '[]'
""").fetchone()[0]
print(f"Total papers: {total_papers:,}")
print(f"Papers with no topic: {null_topic_count:,} ({100*null_topic_count/total_papers:.1f}%)")
print(f"  -> Of those, enriched with gaps: {enriched_no_topic:,}")

# ─── 5. GAP COUNT STALE CHECK ───────────────────────────────────────────
print()
print(SEP)
print("  AUDIT 5: GAP COUNT ACCURACY (topic_stats.gap_count vs REAL)")
print(SEP)
gap_stats = conn.execute("""
    SELECT t.slug,
           COALESCE(ts.gap_count, 0) AS stats_gaps,
           COALESCE(SUM(json_array_length(p.research_gaps)), 0) AS actual_gaps
    FROM topics t
    LEFT JOIN topic_stats ts ON t.slug = ts.topic_slug
    LEFT JOIN papers p ON p.topic_slug = t.slug 
        AND p.research_gaps IS NOT NULL AND p.research_gaps != '[]' AND p.research_gaps != 'null'
    GROUP BY t.slug
    HAVING ABS(COALESCE(ts.gap_count, 0) - COALESCE(SUM(json_array_length(p.research_gaps)), 0)) > 0
    ORDER BY ABS(COALESCE(ts.gap_count, 0) - COALESCE(SUM(json_array_length(p.research_gaps)), 0)) DESC
    LIMIT 20
""").fetchall()
print(f"Topics with stale gap_count: {len(gap_stats)}")
total_stats_gaps = conn.execute("SELECT SUM(gap_count) FROM topic_stats").fetchone()[0] or 0
total_real_gaps = conn.execute("""
    SELECT SUM(json_array_length(research_gaps)) FROM papers 
    WHERE topic_slug IS NOT NULL AND research_gaps IS NOT NULL AND research_gaps != '[]' AND research_gaps != 'null'
""").fetchone()[0] or 0
print(f"Sum of topic_stats.gap_count: {total_stats_gaps:,}")
print(f"Real total gaps (topic papers only): {total_real_gaps:,}")
print(f"Delta: {total_real_gaps - total_stats_gaps:+,}")
for r in gap_stats[:10]:
    print(f"  [{r['slug'][:40]}] stats={r['stats_gaps']}, real={r['actual_gaps']}, diff={r['actual_gaps']-r['stats_gaps']:+d}")

# ─── 6. API ENDPOINT CHECK ──────────────────────────────────────────────
print()
print(SEP)
print("  AUDIT 6: LIVE API /api/topics SAMPLE CHECK")
print(SEP)
try:
    with urllib.request.urlopen("http://localhost:8000/api/topics", timeout=5) as resp:
        api_topics = json.loads(resp.read())
    print(f"API returned {len(api_topics)} topics")
    
    # Compare first 5 topics with DB
    print("  Sample cross-check (top 5 by papers):")
    for t in api_topics[:5]:
        db_actual = conn.execute(
            "SELECT COUNT(*) FROM papers WHERE topic_slug=?", (t["slug"],)
        ).fetchone()[0]
        actual_biz = conn.execute(
            "SELECT COUNT(*) FROM commercialization_opps co JOIN papers p ON co.paper_id = p.id WHERE p.topic_slug=?",
            (t["slug"],)
        ).fetchone()[0]
        actual_gaps = conn.execute(
            """SELECT SUM(json_array_length(research_gaps)) FROM papers 
               WHERE topic_slug=? AND research_gaps IS NOT NULL AND research_gaps != '[]' AND research_gaps != 'null'""",
            (t["slug"],)
        ).fetchone()[0] or 0
        
        paper_ok = "OK" if t["total_papers"] == db_actual else f"MISMATCH(api={t['total_papers']},db={db_actual})"
        biz_ok = "OK" if t["biz_idea_count"] == actual_biz else f"MISMATCH(api={t['biz_idea_count']},db={actual_biz})"
        gap_ok = "OK" if t["gap_count"] == actual_gaps else f"MISMATCH(api={t['gap_count']},db={actual_gaps})"
        
        print(f"  [{t['slug'][:35]}]")
        print(f"     papers: {paper_ok} | biz: {biz_ok} | gaps: {gap_ok}")
        
    # Missing fields check
    print("\n  Checking for missing fields in API response (sample row):")
    if api_topics:
        sample = api_topics[0]
        required_fields = ["slug","name","group_code","total_papers","total_citations","avg_citations",
                           "year_min","year_max","gap_count","biz_idea_count","saas_idea_count","top_institutions"]
        for f in required_fields:
            val = sample.get(f)
            status = "OK" if f in sample else "MISSING"
            null_str = " (NULL)" if val is None else ""
            print(f"     {f}: {status}{null_str}")
except Exception as e:
    print(f"  Could not reach API: {e}")

# ─── 7. TOP_INSTITUTIONS DATA QUALITY ───────────────────────────────────
print()
print(SEP)
print("  AUDIT 7: TOP_INSTITUTIONS DATA QUALITY per topic")
print(SEP)
topics_no_inst = conn.execute("""
    SELECT p.topic_slug, COUNT(DISTINCT pi.institution_slug) as inst_count, COUNT(*) as papers
    FROM papers p
    LEFT JOIN paper_institutions pi ON p.id = pi.paper_id
    WHERE p.topic_slug IS NOT NULL
    GROUP BY p.topic_slug
    HAVING inst_count = 0
""").fetchall()
print(f"Topics with papers but 0 institution links: {len(topics_no_inst)}")
for r in topics_no_inst:
    print(f"  {r['topic_slug']}: {r['papers']} papers, 0 institutions")

# ─── 8. FRONTEND ISSUES ─────────────────────────────────────────────────
print()
print(SEP)
print("  AUDIT 8: FRONTEND LOGIC BUGS IDENTIFIED")
print(SEP)
print("""
  BUG-1: topics/page.tsx stat cards only show 3 global stats (Topics, Papers, Citations).
         Missing: Business Ideas count, Research Gaps count, Institutions count.
         These are available in /api/stats/global but unused.

  BUG-2: topics/page.tsx gap_count column uses topic_stats.gap_count which is STALE 
         (only counts from topic-pipeline papers, NOT institute-pipeline papers).
         The API /api/topics returns topic_stats.gap_count directly without recomputing.
         Fix: API should recompute gap_count from actual papers.research_gaps JSON array.

  BUG-3: topics/page.tsx biz_idea_count uses topic_stats.biz_idea_count which is stale  
         for the same reason — misses institute-pipeline papers' commercialization opps.

  BUG-4: topic/[slug]/page.tsx uses dangerouslySetInnerHTML for paper titles and summaries.
         This is an XSS risk since titles are scraped from external sources.

  BUG-5: topic/[slug]/page.tsx Total Citations shows raw number with no toLocaleString() 
         formatting (data.total_citations has no comma formatting — shows '6645' not '6,645').

  BUG-6: topic/[slug]/page.tsx viability score on list page uses (saas + biz) / papers ratio.
         Since biz_idea_count is stale, viability badge will be wrong for many topics.

  BUG-7: topic/[slug]/page.tsx — the drawer (floating sidebar) has no close-on-Escape key support.
         Only the backdrop of modals handles Escape.

  BUG-8: topics/page.tsx has NO search/filter bar — user cannot search by topic name.
         DataTable has no built-in search row for 199 topics.

  BUG-9: topic/[slug]/page.tsx — 'total_papers' comes from topic_stats (JOIN topic_stats),
         but institute-based papers with that topic_slug ARE in the papers table 
         and contribute to actual counts — so total_papers on detail page could also be understated.

  BUG-10: topics/page.tsx — 'group_code' column is never shown to the user — 
          there's no domain/group filter. With 199 topics, browsing is very hard.
""")

# ─── 9. API ENDPOINT BUG: gap_count comes from topic_stats ──────────────
print(SEP)
print("  AUDIT 9: QUANTIFYING THE STALE gap_count IMPACT")
print(SEP)
stale_gap_rows = conn.execute("""
    SELECT t.slug, ts.gap_count as stale, 
           COALESCE(SUM(json_array_length(p.research_gaps)), 0) as real_count
    FROM topics t
    JOIN topic_stats ts ON t.slug = ts.topic_slug
    LEFT JOIN papers p ON p.topic_slug = t.slug 
        AND p.research_gaps IS NOT NULL AND p.research_gaps != '[]' AND p.research_gaps != 'null'
    GROUP BY t.slug
    ORDER BY (COALESCE(SUM(json_array_length(p.research_gaps)), 0) - ts.gap_count) DESC
    LIMIT 10
""").fetchall()
print("  Top 10 topics most underreporting their gap count:")
for r in stale_gap_rows:
    diff = r["real_count"] - r["stale"]
    if diff != 0:
        print(f"  [{r['slug'][:40]}] showing={r['stale']}, real={r['real_count']}, UNDER by {diff}")

# ─── 10. SUMMARY SCORECARD ──────────────────────────────────────────────
print()
print(SEP)
print("  FINAL SCORECARD")
print(SEP)
print(f"  Total topics in DB:            {len(mismatches)}")
print(f"  Topics with 0 papers:          {len(zero_paper_topics)}")
print(f"  Topics with stale paper count: {len(paper_mismatches)}")
print(f"  Topics with stale biz count:   {len(biz_mismatches)}")
print(f"  Topics with stale gap count:   {len(gap_stats)}")
print(f"  Papers with no topic slug:     {null_topic_count:,}")
print(f"  topic_stats gap undercount:    {total_real_gaps - total_stats_gaps:+,}")
print()
print("  Critical issues to fix:")
print("  1. API /api/topics returns stale gap_count and biz_idea_count from topic_stats")
print("  2. API topic detail: total_papers/citations comes from topic_stats JOIN,")
print("     but actual papers table has more (institute papers also carry topic_slug)")
print("  3. Frontend: no search/filter on 199-row topic list")
print("  4. Frontend: dangerouslySetInnerHTML XSS risk in paper titles")
print("  5. Frontend: no number formatting on citations in detail page")
print("  6. Frontend: drawer has no keyboard close support")

conn.close()
print(SEP)
print("  AUDIT COMPLETE")
print(SEP)
