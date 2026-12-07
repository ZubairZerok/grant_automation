import json
import time
import os
import re
import urllib.parse
import sqlite3
import random
import sys

# Ensure UTF-8 output on Windows
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

DB_PATH = 'database/bau_research.db'
FACULTY_FILE = 'artifacts/bau_faculty_profiles.json'

try:
    from googlesearch import search
except ImportError:
    print("googlesearch-python not installed. Run: pip install googlesearch-python")
    sys.exit(1)

def normalize_name(name):
    # Remove title prefixes like Dr., Prof., Mr., Mrs., Ms.
    name = re.sub(r'^(dr\.|mr\.|mrs\.|ms\.|prof\.|miss\.)\s*', '', name, flags=re.IGNORECASE)
    # Strip spaces
    return name.strip().lower()

def find_author_id(cursor, name):
    norm = normalize_name(name)
    # 1. Exact match
    cursor.execute("SELECT id FROM authors WHERE LOWER(name) = ?", (norm,))
    row = cursor.fetchone()
    if row:
        return row[0]
        
    # 2. Match without dots/punctuation and spaces
    norm_clean = re.sub(r'[.\s]+', ' ', norm).strip()
    cursor.execute("SELECT id, name FROM authors")
    all_authors = cursor.fetchall()
    
    for aid, db_name in all_authors:
        db_norm = normalize_name(db_name)
        db_norm_clean = re.sub(r'[.\s]+', ' ', db_norm).strip()
        if db_norm_clean == norm_clean:
            return aid
            
    # 3. Substring match
    for aid, db_name in all_authors:
        db_norm = normalize_name(db_name)
        db_norm_clean = re.sub(r'[.\s]+', ' ', db_norm).strip()
        if norm_clean in db_norm_clean or db_norm_clean in norm_clean:
            return aid
            
    return None

def main():
    if not os.path.exists(FACULTY_FILE):
        print("Faculty profile JSON file not found.")
        return
        
    with open(FACULTY_FILE, 'r', encoding='utf-8') as f:
        faculty = json.load(f)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print(f"Loaded {len(faculty)} faculty members. Resolving and updating database...")
    
    matched_count = 0
    direct_profiles = 0
    fallback_urls = 0
    blocked = False
    
    for idx, item in enumerate(faculty):
        name = item['name']
        dept = item.get('department', '')
        
        # Match author in database
        author_id = find_author_id(cursor, name)
        if not author_id:
            print(f"[{idx+1}/{len(faculty)}] Author not found in DB: '{name}'")
            continue
            
        matched_count += 1
        
        # Determine URL
        profile_url = None
        if not blocked:
            query = f'"{name}" "Bangladesh Agricultural University" site:scholar.google.com/citations'
            print(f"[{idx+1}/{len(faculty)}] Searching Google Scholar for '{name}'...")
            try:
                # Retrieve first matching search result
                results = list(search(query, num_results=2, lang='en'))
                for res in results:
                    if 'scholar.google.com/citations?user=' in res:
                        profile_url = res
                        direct_profiles += 1
                        print(f"  -> Found direct profile: {profile_url}")
                        break
                time.sleep(random.uniform(2.0, 3.5)) # respect rate limits
            except Exception as e:
                print(f"  -> Google Search blocked/rate-limited: {e}")
                blocked = True
                
        if not profile_url:
            # Fallback search URL
            query_safe = urllib.parse.quote_plus(f"{name} Bangladesh Agricultural University")
            profile_url = f"https://scholar.google.com/citations?view_op=search_authors&mauthors={query_safe}"
            fallback_urls += 1
            if not blocked:
                print("  -> Direct profile not found; using fallback search URL.")
            else:
                print(f"  -> [Blocked Fallback] using search URL for {name}.")
                
        # Write to database (UPSERT in SQLite)
        cursor.execute("""
            INSERT INTO scholar_profiles (author_id, google_scholar_url, affiliation, is_bau, use_bau_logo, enriched_at)
            VALUES (?, ?, 'Bangladesh Agricultural University', 1, 1, date('now'))
            ON CONFLICT(author_id) DO UPDATE SET
                google_scholar_url = excluded.google_scholar_url,
                is_bau = 1,
                use_bau_logo = 1,
                affiliation = 'Bangladesh Agricultural University',
                enriched_at = date('now')
        """, (author_id, profile_url))
        conn.commit()
        
    conn.close()
    
    print("\n" + "="*50)
    print("Google Scholar Link Update Summary:")
    print(f"  Matched Faculty: {matched_count} / {len(faculty)}")
    print(f"  Direct Profile URLs Found: {direct_profiles}")
    print(f"  Fallback Search URLs Set: {fallback_urls}")
    print("="*50)

if __name__ == '__main__':
    main()
