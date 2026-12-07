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
    
    # 1. HARD RESET: Wipe all BAU tags
    print("Resetting all BAU tags to zero out the false positives...")
    cur.execute("UPDATE authors SET is_bau_faculty = 0")
    conn.commit()
    print("Tags wiped.")

    # 2. Upsert into bau_faculty
    inserted, updated = 0, 0
    for t in faculty_data:
        try:
            name = t.get('name')
            if not name: continue
            
            existing = cur.execute("SELECT id FROM bau_faculty WHERE employee_name LIKE ?", (f"%{name.split()[-1]}%",)).fetchone()
            if existing:
                cur.execute("""
                    UPDATE bau_faculty 
                    SET designation = COALESCE(?, designation),
                        department = COALESCE(?, department),
                        email_official = COALESCE(?, email_official),
                        mobile = COALESCE(?, mobile)
                    WHERE id = ?
                """, (t.get('designation'), t.get('department'), t.get('email'), t.get('mobile'), existing[0]))
                updated += 1
            else:
                cur.execute("""
                    INSERT INTO bau_faculty (employee_name, designation, department, email_official, mobile)
                    VALUES (?, ?, ?, ?, ?)
                """, (name, t.get('designation'), t.get('department'), t.get('email'), t.get('mobile')))
                inserted += 1
            conn.commit()
        except Exception as e:
            print(f"Error on {t.get('name')}: {e}")

    print(f"bau_faculty: inserted {inserted}, updated {updated}")

    # 3. Match faculty to authors
    print("Pre-calculating normalized names for exact matching...")
    faculty_list = cur.execute("SELECT id, employee_name FROM bau_faculty WHERE employee_name IS NOT NULL").fetchall()
    all_authors = cur.execute("SELECT id, name FROM authors").fetchall()
    
    norm_authors = []
    for auth_id, auth_name in all_authors:
        n = normalize_name(auth_name)
        norm_authors.append((auth_id, n, {tok for tok in n.split() if len(tok) > 2}))

    matched_author_ids = set()
    faculty_author_map = {}
    
    print("Fuzzy matching strict subset...")
    for fac_id, fac_name in faculty_list:
        fac_norm = normalize_name(fac_name)
        fac_toks = {tok for tok in fac_norm.split() if len(tok) > 2}
        
        for auth_id, auth_norm, auth_toks in norm_authors:
            match = False
            if fac_norm == auth_norm:
                match = True
            elif len(fac_toks) >= 2 and len(auth_toks) >= 2 and len(fac_toks & auth_toks) >= 2:
                match = True
            elif len(fac_norm) > 6 and len(auth_norm) > 6 and (fac_norm in auth_norm or auth_norm in fac_norm):
                match = True
                
            if match:
                matched_author_ids.add(auth_id)
                if fac_id not in faculty_author_map:
                    faculty_author_map[fac_id] = auth_id
                    
    # Only tag exactly matched authors
    if matched_author_ids:
        cur.executemany("UPDATE authors SET is_bau_faculty = 1 WHERE id = ?", [(aid,) for aid in matched_author_ids])
        
    for fac_id, auth_id in faculty_author_map.items():
        cur.execute("UPDATE bau_faculty SET author_id = ? WHERE id = ?", (auth_id, fac_id))
        
    conn.commit()
    print(f"Matched {len(matched_author_ids)} authors directly by name.")
    print(f"Total REAL BAU authors tagged: {len(matched_author_ids)}")

    # 4. Enrich scholar_profiles
    print("Enriching scholar_profiles...")
    bau_authors = cur.execute("SELECT id, name FROM authors WHERE is_bau_faculty = 1 ORDER BY id").fetchall()
    
    author_faculty_map = {}
    for fac_id, auth_id in faculty_author_map.items():
        fac_record = cur.execute("SELECT * FROM bau_faculty WHERE id = ?", (fac_id,)).fetchone()
        if fac_record:
            cols = [desc[0] for desc in cur.execute("SELECT * FROM bau_faculty LIMIT 1").description]
            fac_dict = dict(zip(cols, fac_record))
            author_faculty_map[auth_id] = fac_dict
            
    batch_upsert = []
    for auth_id, auth_name in bau_authors:
        profile_data = {
            'author_id': auth_id,
            'affiliation': 'Bangladesh Agricultural University',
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
            (author_id, affiliation, is_bau, use_bau_logo, designation, department, email, mobile)
            VALUES (:author_id, :affiliation, :is_bau, :use_bau_logo, :designation, :department, :email, :mobile)
            ON CONFLICT(author_id) DO UPDATE SET
                affiliation = excluded.affiliation,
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
