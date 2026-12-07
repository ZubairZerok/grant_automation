import json
import sqlite3
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
FACULTY_JSON = ROOT / "artifacts" / "agri_faculty_profiles.json"

def normalize_name(name):
    if not name: return ""
    # Remove common titles
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Md\.|Assoc\.|Assist\.)\s*', '', name, flags=re.IGNORECASE)
    # Remove punctuation
    name = re.sub(r'[^\w\s]', '', name)
    # Lowercase and strip extra spaces
    name = re.sub(r'\s+', ' ', name.lower().strip())
    return name

def main():
    if not FACULTY_JSON.exists():
        print(f"Error: {FACULTY_JSON} does not exist. Run crawl_agri_faculty.py first.")
        return

    with open(FACULTY_JSON, 'r', encoding='utf-8') as f:
        faculty_data = json.load(f)

    if not faculty_data:
        print("No faculty data found in JSON.")
        # But we still want to tag based on paper affiliations as a fallback!
        # Fallback will run below.

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Ensure scholar_profiles exists
    cur.execute('''
        CREATE TABLE IF NOT EXISTS scholar_profiles (
            author_id INTEGER PRIMARY KEY,
            affiliation TEXT,
            google_scholar_url TEXT,
            is_bau INTEGER DEFAULT 0,
            use_bau_logo INTEGER DEFAULT 0
        )
    ''')

    # Group scraped faculty by name -> institution_name
    faculty_map = {}
    for row in faculty_data:
        raw_name = row.get('name')
        if raw_name:
            norm = normalize_name(raw_name)
            if len(norm) > 5:
                faculty_map[norm] = row['institution_name']

    # 1. Update based on scraped data
    cur.execute("SELECT id, name FROM authors")
    authors = cur.fetchall()

    match_count = 0
    for author_id, author_name in authors:
        norm_author = normalize_name(author_name)
        matched_inst = None
        
        # Exact match
        if norm_author in faculty_map:
            matched_inst = faculty_map[norm_author]
        elif len(norm_author) > 6:
            # Substring match
            for fn, inst in faculty_map.items():
                if norm_author in fn or fn in norm_author:
                    matched_inst = inst
                    break
        
        if matched_inst:
            # Insert or update scholar_profiles
            cur.execute("""
                INSERT INTO scholar_profiles (author_id, affiliation)
                VALUES (?, ?)
                ON CONFLICT(author_id) DO UPDATE SET affiliation=excluded.affiliation
            """, (author_id, matched_inst))
            match_count += 1

    print(f"Tagged {match_count} authors from scraped JSON.")

    # 2. Data-driven fallback tagging:
    # If an author has no affiliation, determine their primary institution from their papers.
    print("Running data-driven affiliation mapping for remaining authors...")
    
    # Get all institutions
    cur.execute("SELECT slug, name FROM institutions")
    inst_dict = {row[0]: row[1] for row in cur.fetchall()}

    # Query author's most frequent institution
    # This maps authors to the institution slug that appears most frequently in their papers
    cur.execute("""
        SELECT pa.author_id, pi.institution_slug, COUNT(*) as cnt
        FROM paper_authors pa
        JOIN paper_institutions pi ON pa.paper_id = pi.paper_id
        GROUP BY pa.author_id, pi.institution_slug
        ORDER BY pa.author_id, cnt DESC
    """)
    
    author_primary_inst = {}
    for author_id, slug, cnt in cur.fetchall():
        if author_id not in author_primary_inst:
            author_primary_inst[author_id] = slug

    fallback_count = 0
    for author_id, slug in author_primary_inst.items():
        if slug in inst_dict:
            inst_name = inst_dict[slug]
            # Update only if affiliation is NULL or empty
            cur.execute("""
                INSERT INTO scholar_profiles (author_id, affiliation)
                VALUES (?, ?)
                ON CONFLICT(author_id) DO UPDATE 
                SET affiliation=excluded.affiliation
                WHERE affiliation IS NULL OR affiliation = ''
            """, (author_id, inst_name))
            fallback_count += 1

    conn.commit()
    conn.close()

    print(f"Data-driven fallback tagged {fallback_count} author affiliations.")

if __name__ == '__main__':
    main()
