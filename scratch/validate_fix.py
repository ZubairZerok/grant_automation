import urllib.request, json, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

with urllib.request.urlopen('http://localhost:8000/api/topics', timeout=15) as r:
    topics = json.loads(r.read())

print(f"API topics count: {len(topics)}")
print()
print("Top 5 topics (post-fix):")
for t in topics[:5]:
    slug = t["slug"]
    tp = t["total_papers"]
    tc = t["total_citations"]
    gc = t["gap_count"]
    biz = t["biz_idea_count"]
    saas = t["saas_idea_count"]
    inst = [i["slug"] for i in t["top_institutions"][:3]]
    print(f"  [{slug[:45]}]")
    print(f"     papers={tp:,} | citations={tc:,} | gaps={gc:,} | biz={biz:,} | saas={saas:,}")
    print(f"     institutions: {inst}")

print()

# Cross-check vs DB
conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

print("Cross-check vs actual DB for rice_cultivation:")
rice = next((t for t in topics if t["slug"] == "rice_cultivation"), None)
if rice:
    db_papers = conn.execute('SELECT COUNT(*) FROM papers WHERE topic_slug="rice_cultivation"').fetchone()[0]
    db_cites = conn.execute('SELECT SUM(citations) FROM papers WHERE topic_slug="rice_cultivation"').fetchone()[0] or 0
    db_gaps = conn.execute('SELECT SUM(json_array_length(research_gaps)) FROM papers WHERE topic_slug="rice_cultivation" AND research_gaps IS NOT NULL AND research_gaps != "[]" AND research_gaps != "null"').fetchone()[0] or 0
    db_biz = conn.execute('SELECT COUNT(*) FROM commercialization_opps co JOIN papers p ON co.paper_id=p.id WHERE p.topic_slug="rice_cultivation"').fetchone()[0]

    paper_ok = "OK" if rice["total_papers"] == db_papers else f"FAIL(api={rice['total_papers']},db={db_papers})"
    cite_ok = "OK" if rice["total_citations"] == db_cites else f"FAIL(api={rice['total_citations']},db={db_cites})"
    gap_ok = "OK" if rice["gap_count"] == db_gaps else f"FAIL(api={rice['gap_count']},db={db_gaps})"
    biz_ok = "OK" if rice["biz_idea_count"] == db_biz else f"FAIL(api={rice['biz_idea_count']},db={db_biz})"

    print(f"  papers: {paper_ok}")
    print(f"  citations: {cite_ok}")
    print(f"  gaps: {gap_ok}")
    print(f"  biz: {biz_ok}")

print()
print("Cross-check vs actual DB for fish_biology:")
fish = next((t for t in topics if t["slug"] == "fish_biology"), None)
if fish:
    db_papers = conn.execute('SELECT COUNT(*) FROM papers WHERE topic_slug="fish_biology"').fetchone()[0]
    db_cites = conn.execute('SELECT SUM(citations) FROM papers WHERE topic_slug="fish_biology"').fetchone()[0] or 0
    paper_ok = "OK" if fish["total_papers"] == db_papers else f"FAIL(api={fish['total_papers']},db={db_papers})"
    cite_ok = "OK" if fish["total_citations"] == db_cites else f"FAIL(api={fish['total_citations']},db={db_cites})"
    print(f"  papers: {paper_ok}")
    print(f"  citations: {cite_ok}")

conn.close()
print()
print("VALIDATION COMPLETE")
