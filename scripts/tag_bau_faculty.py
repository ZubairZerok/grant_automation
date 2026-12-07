import json
import sqlite3
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
FACULTY_JSON = ROOT / "artifacts" / "bau_faculty_profiles.json"

def normalize_name(name):
    # Remove common titles
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.)\s*', '', name, flags=re.IGNORECASE)
    # Remove punctuation
    name = re.sub(r'[^\w\s]', '', name)
    # Lowercase and strip extra spaces
    name = re.sub(r'\s+', ' ', name.lower().strip())
    return name

def main():
    if not FACULTY_JSON.exists():
        print(f"Error: {FACULTY_JSON} does not exist.")
        return

    with open(FACULTY_JSON, 'r', encoding='utf-8') as f:
        faculty_data = json.load(f)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # 1. Clear and populate bau_faculty table
    print(f"Loaded {len(faculty_data)} faculty members from JSON.")
    cur.execute("DELETE FROM bau_faculty")
    
    for row in faculty_data:
        cur.execute("""
            INSERT INTO bau_faculty (employee_name, designation, department, email)
            VALUES (?, ?, ?, ?)
        """, (
            row.get('name', ''),
            row.get('designation', ''),
            row.get('department', ''),
            row.get('profile_url', '') # Using profile_url as a proxy or just keeping it in DB
        ))
    
    conn.commit()
    print("Populated bau_faculty table.")

    # 2. Extract normalized faculty names for matching
    faculty_names = set(normalize_name(f['name']) for f in faculty_data if 'name' in f)
    
    # 3. Fetch all authors
    cur.execute("SELECT id, name FROM authors")
    authors = cur.fetchall()

    print(f"Checking {len(authors)} authors against {len(faculty_names)} faculty names...")
    
    match_count = 0
    # First set everyone to 0
    cur.execute("UPDATE authors SET is_bau_faculty = 0")

    # Now tag the matches
    for author_id, author_name in authors:
        norm_author = normalize_name(author_name)
        
        # Check for exact normalized match
        is_match = False
        if norm_author in faculty_names:
            is_match = True
        else:
            # Check if norm_author is a substring of any faculty name or vice versa
            # (only if lengths are substantial to avoid false positives)
            if len(norm_author) > 5:
                for fn in faculty_names:
                    if norm_author in fn or fn in norm_author:
                        is_match = True
                        break

        if is_match:
            cur.execute("UPDATE authors SET is_bau_faculty = 1 WHERE id = ?", (author_id,))
            match_count += 1

    conn.commit()
    conn.close()

    print(f"Successfully tagged {match_count} authors as BAU faculty.")
    print("Removed BAU Faculty marks from the other researchers.")

if __name__ == '__main__':
    main()
