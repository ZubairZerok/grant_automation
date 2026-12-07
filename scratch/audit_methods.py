import urllib.request, json, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

print("=== ULTRA INSANE AUDIT FOR /api/methods ===")

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

# 1. Total methods in DB vs Hidden by `COUNT(*) > 1`
db_total = conn.execute("SELECT COUNT(DISTINCT method_name) FROM statistical_methods").fetchone()[0]
db_hidden = conn.execute("SELECT COUNT(*) FROM (SELECT method_name FROM statistical_methods GROUP BY method_name HAVING COUNT(*) = 1)").fetchone()[0]

print(f"Total Unique Methods in DB: {db_total}")
print(f"Methods Hidden by 'HAVING COUNT(*) > 1': {db_hidden}")
print(f"Methods that should be shown: {db_total}")

# 2. Check API responses for each group
groups = ['libraries', 'software', 'methods']
for group in groups:
    print(f"\n--- AUDITING GROUP: {group} ---")
    try:
        # fetch page 1
        with urllib.request.urlopen(f'http://localhost:8000/api/methods?group={group}&limit=50', timeout=15) as r:
            api_data = json.loads(r.read())
            
        print("API Response Structure:")
        print(f"  total_methods: {api_data.get('total_methods')}")
        
        # Check DB for this group without the filter
        cats = []
        if group == 'libraries': cats = ('python_lib', 'r_package')
        elif group == 'software': cats = ('software', 'gis')
        elif group == 'methods': cats = ('method', 'ai_ml', 'other')
        
        placeholders = ",".join("?" for _ in cats)
        db_group_total = conn.execute(f"SELECT COUNT(DISTINCT method_name) FROM statistical_methods WHERE category IN ({placeholders})", cats).fetchone()[0]
        
        print(f"  DB total unique for group (No Filter): {db_group_total}")
        
        if api_data.get('total_methods') != db_group_total:
            print(f"  [ERROR] API shows {api_data.get('total_methods')} but DB has {db_group_total} (MISSING {db_group_total - api_data.get('total_methods')})")
            
    except Exception as e:
        print(f"Error fetching {group}: {e}")

conn.close()
print("\n=== AUDIT COMPLETE ===")
