import urllib.request, json, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

print("=== EXTREME AUDIT FOR /api/methods/{slug} ===")

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

test_slugs = ['multiple-linear-regression', 'spss', 'descriptive-statistics']

for slug in test_slugs:
    print(f"\n--- AUDITING METHOD: {slug} ---")
    try:
        with urllib.request.urlopen(f'http://localhost:8000/api/methods/{slug}', timeout=15) as r:
            api_data = json.loads(r.read())
            
        print("API Response Structure:")
        print(f"  name: {api_data.get('name')}")
        print(f"  usage_count: {api_data.get('usage_count')}")
        
        canonical_name = api_data.get('name')
        
        # Check DB without limits
        db_usage = conn.execute("SELECT COUNT(*) FROM statistical_methods WHERE method_name=?", (canonical_name,)).fetchone()[0]
        db_papers = conn.execute("""
            SELECT COUNT(DISTINCT p.id) 
            FROM statistical_methods sm JOIN papers p ON sm.paper_id=p.id 
            WHERE sm.method_name=?
        """, (canonical_name,)).fetchone()[0]
        
        db_topics = conn.execute("""
            SELECT COUNT(DISTINCT p.topic_slug) 
            FROM statistical_methods sm JOIN papers p ON sm.paper_id=p.id 
            WHERE sm.method_name=? AND p.topic_slug IS NOT NULL
        """, (canonical_name,)).fetchone()[0]
        
        print("\nDB Cross-Check:")
        print(f"  DB Usage Count: {db_usage} (Match: {db_usage == api_data.get('usage_count')})")
        print(f"  DB Distinct Papers: {db_papers}")
        print(f"  API Top Papers array length: {len(api_data.get('top_papers', []))}")
        print(f"  DB Distinct Topics: {db_topics}")
        print(f"  API Top Topics array length: {len(api_data.get('top_topics', []))}")
        
    except Exception as e:
        print(f"Error fetching {slug}: {e}")

conn.close()
print("\n=== AUDIT COMPLETE ===")
