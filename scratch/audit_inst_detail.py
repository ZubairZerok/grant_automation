import urllib.request, json, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

print("=== ULTRA INSANE AUDIT FOR /api/institutions/{slug} ===")

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

test_slugs = ['bau', 'sylhet_agri', 'bari']

for slug in test_slugs:
    print(f"\n--- AUDITING INSTITUTION: {slug} ---")
    try:
        with urllib.request.urlopen(f'http://localhost:8000/api/institutions/{slug}', timeout=15) as r:
            api_data = json.loads(r.read())
            
        print("API Response Structure:")
        print(f"  total_papers (header): {api_data.get('total_papers')}")
        print(f"  total_citations (header): {api_data.get('total_citations')}")
        print(f"  total_opportunities (header): {api_data.get('total_opportunities')}")
        
        # Arrays
        papers = api_data.get('papers', [])
        print(f"  papers array length: {len(papers)}")
        
        topics = api_data.get('topics', [])
        print(f"  topics length: {len(topics)}")
        
        top_scholars = api_data.get('top_scholars', [])
        print(f"  top_scholars length: {len(top_scholars)}")
        
        business_opps = api_data.get('business_opps', [])
        print(f"  business_opps length: {len(business_opps)}")
        
        # DB checks
        db_papers = conn.execute("SELECT COUNT(*) FROM paper_institutions WHERE institution_slug=?", (slug,)).fetchone()[0]
        db_cites = conn.execute("SELECT SUM(p.citations) FROM paper_institutions pi JOIN papers p ON pi.paper_id=p.id WHERE pi.institution_slug=?", (slug,)).fetchone()[0] or 0
        db_opps = conn.execute("SELECT COUNT(*) FROM commercialization_opps co JOIN paper_institutions pi ON co.paper_id=pi.paper_id WHERE pi.institution_slug=?", (slug,)).fetchone()[0]
        
        print("\nDB Cross-Check:")
        print(f"  DB total_papers: {db_papers} (Match: {db_papers == api_data.get('total_papers')})")
        print(f"  DB total_citations: {db_cites} (Match: {db_cites == api_data.get('total_citations')})")
        print(f"  DB total_opportunities: {db_opps} (Match: {db_opps == api_data.get('total_opportunities')})")
        
        # Check papers returning
        if len(papers) < db_papers:
            print(f"  [ERROR] API returns {len(papers)} papers but DB has {db_papers}. MISSING {db_papers - len(papers)} PAPERS.")
            
    except Exception as e:
        print(f"Error fetching {slug}: {e}")

conn.close()
print("\n=== AUDIT COMPLETE ===")
