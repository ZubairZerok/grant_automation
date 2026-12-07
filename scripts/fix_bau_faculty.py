import sqlite3
import json
import re

def normalize_name(name: str) -> str:
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.|Md\.|Md|Mohammed|Mohammad)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'[^\w\s]', ' ', name)
    return re.sub(r'\s+', ' ', name.lower().strip())

def main():
    with open('artifacts/full_bau_faculty_profiles.json', 'r', encoding='utf-8') as f:
        faculty_data = json.load(f)
        
    print(f"Loaded {len(faculty_data)} scraped faculty profiles.")
    
    db_path = r'database\bau_research.db'
    conn = sqlite3.connect(db_path, timeout=60.0)
    conn.execute('PRAGMA busy_timeout = 60000')
    conn.execute('PRAGMA journal_mode = WAL')
    cur = conn.cursor()
    
    # 1. Populate bau_faculty
    inserted = 0
    for t in faculty_data:
        name = t.get('name')
        if not name: continue
        cur.execute("""
            INSERT INTO bau_faculty (employee_name, designation, department, email_official, mobile)
            VALUES (?, ?, ?, ?, ?)
        """, (name, t.get('designation'), t.get('department'), t.get('email'), t.get('mobile')))
        inserted += 1
    conn.commit()
    print(f"bau_faculty: inserted {inserted}")

    # 2. Strict Matching to authors
    print("Pre-calculating normalized names for STRICT matching...")
    faculty_list = cur.execute("SELECT id, employee_name FROM bau_faculty WHERE employee_name IS NOT NULL").fetchall()
    
    # Only get authors who have BAU in their institutions to reduce false positives
    # OR get all authors but we will be very strict.
    all_authors = cur.execute("""
        SELECT a.id, a.name, ss.total_citations,
        EXISTS(SELECT 1 FROM author_institutions ai WHERE ai.author_id = a.id AND ai.institution_slug = 'bau') as has_bau
        FROM authors a
        LEFT JOIN scholar_stats ss ON a.id = ss.author_id
    """).fetchall()
    
    norm_authors = []
    for auth_id, auth_name, citations, has_bau in all_authors:
        n = normalize_name(auth_name)
        norm_authors.append((auth_id, n, citations or 0, has_bau))

    matched_author_ids = set()
    faculty_author_map = {}
    
    print("Matching...")
    for fac_id, fac_name in faculty_list:
        fac_norm = normalize_name(fac_name)
        
        best_match = None
        best_citations = -1
        
        for auth_id, auth_norm, citations, has_bau in norm_authors:
            # STRICT EXACT MATCH
            if fac_norm == auth_norm:
                if citations > best_citations:
                    best_match = auth_id
                    best_citations = citations
            # VERY STRICT PARTIAL MATCH ONLY IF THEY HAVE BAU TAG
            elif has_bau:
                # E.g. "shajahan kabir" matches "m s kabir" if they share the last name and have initials
                fac_toks = fac_norm.split()
                auth_toks = auth_norm.split()
                if len(fac_toks) > 0 and len(auth_toks) > 0 and fac_toks[-1] == auth_toks[-1]:
                    # check if other tokens match as initials or full
                    # Too risky? Let's just do exact normalized matching to be perfectly safe.
                    # The user is angry about false matches. It's better to under-match than over-match.
                    pass
                    
        if best_match:
            matched_author_ids.add(best_match)
            faculty_author_map[fac_id] = best_match

    print(f"STRICT matched {len(matched_author_ids)} authors directly by name.")
    
    if matched_author_ids:
        cur.executemany("UPDATE authors SET is_bau_faculty = 1 WHERE id = ?", [(aid,) for aid in matched_author_ids])
        
    for fac_id, auth_id in faculty_author_map.items():
        cur.execute("UPDATE bau_faculty SET author_id = ? WHERE id = ?", (auth_id, fac_id))
        
    conn.commit()

    # 3. Enrich scholar_profiles
    print("Enriching scholar_profiles...")
    bau_authors = cur.execute("SELECT id, name FROM authors WHERE is_bau_faculty = 1 ORDER BY id").fetchall()
    
    author_faculty_map = {}
    for fac_id, auth_id in faculty_author_map.items():
        fac_record = cur.execute("SELECT * FROM bau_faculty WHERE id = ?", (fac_id,)).fetchone()
        if fac_record:
            cols = [desc[0] for desc in cur.execute("SELECT * FROM bau_faculty LIMIT 1").description]
            fac_dict = dict(zip(cols, fac_record))
            # if multiple faculty map to same author, just keep the first
            if auth_id not in author_faculty_map:
                author_faculty_map[auth_id] = fac_dict
            
    batch_upsert = []
    for auth_id, auth_name in bau_authors:
        profile_data = {
            'author_id': auth_id,
            'is_bau': 1,
            'use_bau_logo': 1,
            'designation': None,
            'department': None,
            'email': None,
            'mobile': None,
        }
        if auth_id in author_faculty_map:
            fac = author_faculty_map[auth_id]
            profile_data.update({
                'designation': fac.get('designation'),
                'department': fac.get('department'),
                'email': fac.get('email_official'),
                'mobile': fac.get('mobile'),
            })
        batch_upsert.append(profile_data)

    for i in range(0, len(batch_upsert), 500):
        batch = batch_upsert[i:i+500]
        cur.executemany("""
            INSERT INTO scholar_profiles 
            (author_id, is_bau, use_bau_logo, designation, department, email, mobile)
            VALUES (:author_id, :is_bau, :use_bau_logo, :designation, :department, :email, :mobile)
            ON CONFLICT(author_id) DO UPDATE SET
                is_bau = excluded.is_bau,
                use_bau_logo = excluded.use_bau_logo,
                designation = COALESCE(excluded.designation, scholar_profiles.designation),
                department = COALESCE(excluded.department, scholar_profiles.department),
                email = COALESCE(excluded.email, scholar_profiles.email),
                mobile = COALESCE(excluded.mobile, scholar_profiles.mobile)
        """, batch)
    
    conn.commit()
    conn.close()
    print("Database sync complete.")

if __name__ == '__main__':
    main()
