import json
import time
import sqlite3
import random
from pathlib import Path

# Need to install if missing: pip install googlesearch-python
try:
    from googlesearch import search
except ImportError:
    import sys
    print("Please install googlesearch-python: pip install googlesearch-python")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
JSON_PATH = ROOT / "artifacts" / "bau_faculty_profiles.json"

def find_scholar_url(name, department):
    query = f"{name} {department} Bangladesh Agricultural University site:scholar.google.com/citations"
    try:
        results = list(search(query, num_results=3, lang="en"))
        for url in results:
            if "scholar.google.com/citations?user=" in url:
                return url
        return None
    except Exception as e:
        print(f"Error searching for {name}: {e}")
        return None

def main():
    if not JSON_PATH.exists():
        print(f"File not found: {JSON_PATH}")
        return

    with open(JSON_PATH, "r", encoding="utf-8") as f:
        faculty_list = json.load(f)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print(f"Loaded {len(faculty_list)} faculty members from {JSON_PATH}")

    updated = 0
    not_found = 0

    for i, faculty in enumerate(faculty_list):
        name = faculty.get("name")
        department = faculty.get("department", "")
        
        print(f"[{i+1}/{len(faculty_list)}] Searching for {name} ({department})...")
        
        url = find_scholar_url(name, department)
        
        if url:
            print(f"  -> Found: {url}")
            # Update database
            # we need to find the author_id for this name
            cur.execute("SELECT id FROM authors WHERE name LIKE ?", (f"%{name}%",))
            authors = cur.fetchall()
            for author in authors:
                author_id = author[0]
                cur.execute("""
                    UPDATE scholar_profiles 
                    SET google_scholar_url = ? 
                    WHERE author_id = ?
                """, (url, author_id))
            conn.commit()
            updated += 1
        else:
            print("  -> Not found")
            not_found += 1
            
        # Delay to avoid rate limiting
        time.sleep(random.uniform(2.5, 4.0))

    print(f"\nFinished. Updated {updated} profiles. {not_found} not found.")

if __name__ == "__main__":
    main()
