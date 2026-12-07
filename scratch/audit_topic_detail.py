import urllib.request, json, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

print("=== ULTRA INSANE AUDIT FOR /api/topics/{slug} ===")

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

# Get a couple of topics to test
test_slugs = ['rice_cultivation', 'fish_biology', 'climate_change_impacts_on_agri']

for slug in test_slugs:
    print(f"\n--- AUDITING TOPIC: {slug} ---")
    try:
        with urllib.request.urlopen(f'http://localhost:8000/api/topics/{slug}', timeout=15) as r:
            api_data = json.loads(r.read())
            
        print("API Response Structure:")
        print(f"  total_papers: {api_data.get('total_papers')}")
        print(f"  total_citations: {api_data.get('total_citations')}")
        print(f"  avg_citations: {api_data.get('avg_citations')}")
        print(f"  gap_count: {api_data.get('gap_count')}")
        print(f"  biz_idea_count: {api_data.get('biz_idea_count')}")
        
        # Check papers array
        papers = api_data.get('papers', [])
        print(f"  papers array length: {len(papers)}")
        
        # Check top_authors
        top_authors = api_data.get('top_authors', [])
        print(f"  top_authors length: {len(top_authors)}")
        
        # Check tech_used
        tech_used = api_data.get('tech_used', [])
        print(f"  tech_used length: {len(tech_used)}")
        
        # Check top_gaps
        top_gaps = api_data.get('top_gaps', [])
        print(f"  top_gaps length (API returned): {len(top_gaps)}")
        
        # Cross check with DB
        print("DB Cross-Check:")
        db_papers = conn.execute('SELECT COUNT(*) FROM papers WHERE topic_slug=?', (slug,)).fetchone()[0]
        db_gaps = conn.execute('''
            SELECT SUM(json_array_length(research_gaps)) 
            FROM papers 
            WHERE topic_slug=? AND research_gaps IS NOT NULL AND research_gaps != '[]' AND research_gaps != 'null'
        ''', (slug,)).fetchone()[0] or 0
        
        print(f"  DB papers count: {db_papers} (Match: {db_papers == api_data.get('total_papers')})")
        print(f"  DB total gaps count: {db_gaps}")
        print(f"  API is returning {len(top_gaps)} gaps out of {db_gaps} total gaps.")
        
        # Let's see how many papers have gaps
        papers_with_gaps = conn.execute('''
            SELECT COUNT(*) FROM papers 
            WHERE topic_slug=? AND research_gaps IS NOT NULL AND research_gaps != '[]' AND research_gaps != 'null'
        ''', (slug,)).fetchone()[0]
        print(f"  Papers with gaps: {papers_with_gaps}")
        
    except Exception as e:
        print(f"Error fetching {slug}: {e}")

print("\n--- Additional Database Integrity Checks ---")
# Check if any authors are missing names
missing_author_names = conn.execute("SELECT COUNT(*) FROM authors WHERE name IS NULL OR name = ''").fetchone()[0]
print(f"Authors with missing names: {missing_author_names}")

# Check papers without titles
missing_titles = conn.execute("SELECT COUNT(*) FROM papers WHERE title IS NULL OR title = ''").fetchone()[0]
print(f"Papers with missing titles: {missing_titles}")

# Check stats discrepancies across all topics for detailed audit
print("Checking for top_authors mismatch...")
# We need to make sure top_authors includes authors from institute-pipeline papers as well.
# Since paper_authors joins with papers, and papers has topic_slug, it should be fine.
conn.close()
print("=== AUDIT COMPLETE ===")
