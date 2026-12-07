import sqlite3
import re
import sys

teachers_data = [
    # Rural Sociology
    {"name": "Dr. Md. Shajahan Kabir", "designation": "Professor", "department": "Department of Rural Sociology", "email": "mskabir786@gmail.com", "mobile": "01703631930"},
    {"name": "Dr. M. Wakilur Rahman", "designation": "Professor", "department": "Department of Rural Sociology", "email": "wakilrsbau@gmail.com", "mobile": "01686577573"},
    {"name": "Dr. Sadika Sharmin", "designation": "Professor", "department": "Department of Rural Sociology", "email": "sadika_rusoc@bau.edu.bd", "mobile": "01880480264"},
    {"name": "Mr. Kazi Shek Farid", "designation": "Professor", "department": "Department of Rural Sociology", "email": "ksfarid@bau.edu.bd", "mobile": "01817533012"},
    {"name": "Dr. Lavlu Mozumdar", "designation": "Professor", "department": "Department of Rural Sociology", "email": "lavlu.rs@bau.edu.bd", "mobile": "01782046202"},
    {"name": "Dr. Flora Begum", "designation": "Professor", "department": "Department of Rural Sociology", "email": "flora.ageco@gmail.com", "mobile": None},
    {"name": "Mr. Md. Asaduzzaman", "designation": "Assistant Professor", "department": "Department of Rural Sociology", "email": "asad.rs@bau.edu.bd", "mobile": "018165375170"},
    {"name": "Ms. Fahana Tahi Tiza", "designation": "Assistant Professor", "department": "Department of Rural Sociology", "email": "tiza40350@bau.edu.bd", "mobile": "01706222223"},

    # Agricultural and Applied Statistics
    {"name": "Dr. Romiza Begum", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "romizabegum@yahoo.com", "mobile": "01727210248"},
    {"name": "Mr. Md. Ershadul Haque", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "meh_bau@yahoo.com", "mobile": "01711949933"},
    {"name": "Dr. Khandaker Md. Mostafizur Rahman", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "kmrahman2001@bau.edu.bd", "mobile": "01726091515"},
    {"name": "Dr. Mohammad Amirul Islam", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "amirul.stat@bau.edu.bd", "mobile": "01727265970"},
    {"name": "Mr. Shankar Majumder", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "rksmajumder@gmail.com", "mobile": "01716257209"},
    {"name": "Dr. Md. Farouq Imam", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "fimambau@gmail.com", "mobile": "01911092704"},
    {"name": "Dr. Mohammod Kamruj Jaman Bhuiyan", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "mkjbhuiyan@bau.edu.bd", "mobile": "01943988195"},
    {"name": "Dr. Md. Akhtarul Alam", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "akhtarbau@gmail.com", "mobile": "01719797420"},
    {"name": "Dr. Sheikh Mohammad Sayem", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "sms.stat@bau.edu.bd", "mobile": "01718642950"},
    {"name": "Dr. Md. Fuad Hassan", "designation": "Associate Professor", "department": "Department of Agricultural and Applied Statistics", "email": "fuad.stat@bau.edu.bd", "mobile": "01782682803"},
    {"name": "Mr. Md. Jamal Hossain", "designation": "Assistant Professor", "department": "Department of Agricultural and Applied Statistics", "email": "jamalju.stat@gmail.com", "mobile": "01719309939"},
    {"name": "Dr. Mst. Asma Khatun", "designation": "Professor", "department": "Department of Agricultural and Applied Statistics", "email": "asmakhatun_2000@yahoo.com", "mobile": "01716542639"},
    {"name": "Mr. Md. Fakhrul Hasan", "designation": "Assistant Professor", "department": "Department of Agricultural and Applied Statistics", "email": "fakhrul.stat@bau.edu.bd", "mobile": "01725531591"},
    {"name": "Mr. Md. Bayazid Hossen", "designation": "Lecturer", "department": "Department of Agricultural and Applied Statistics", "email": "bayazid.stat@bau.edu.bd", "mobile": "01722214944"},

    # Agricultural Economics
    {"name": "Dr. Shamima Akhter", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "shamima.ae@bau.edu.bd", "mobile": "01726899326"},
    {"name": "Dr. Md. Akteruzzaman", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "drakteruzzaman.ae@bau.edu.bd", "mobile": "01716539485"},
    {"name": "Dr. Mohammad Taj Uddin", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "tajbau@yahoo.com", "mobile": "01714357803"},
    {"name": "Dr. Mohammad Saidur Rahman", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "saidur.rahman@bau.edu.bd", "mobile": "01733980428"},
    {"name": "Dr. Fakir Azmal Huda", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "fahuda75@gmail.com", "mobile": "01711787456"},
    {"name": "Dr. Sadika Haque", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "sadikahaque@bau.edu.bd", "mobile": "01711931847"},
    {"name": "Dr. Ismat Ara Begum", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "ishameen@yahoo.com", "mobile": "01718528456"},
    {"name": "Prof. Dr. Humayun Kabir", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "hkabir75@yahoo.com", "mobile": "01716417219"},
    {"name": "Dr. Hasneen Jahan", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "hasneen.jahan@bau.edu.bd", "mobile": "01712291417"},
    {"name": "Dr. A. H. M. Saiful Islam", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "saiful_bau_econ@yahoo.com", "mobile": "01625801026"},
    {"name": "Dr. Mahbub Hossain", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "mahbub@bau.edu.bd", "mobile": "01730721414"},
    {"name": "Dr. M. Nahid Sattar", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "nahidsattar@bau.edu.bd", "mobile": "01796266729"},
    {"name": "Dr. Mahmuda Nasrin", "designation": "Professor", "department": "Department of Agricultural Economics", "email": "mahmuda_003@bau.edu.bd", "mobile": "01781171992"},
    {"name": "Mr. A. N. M. Zakir Hossain", "designation": "Associate Professor", "department": "Department of Agricultural Economics", "email": "anmzakirhossain@bau.edu.bd", "mobile": "036703818941"},
    {"name": "Dr. Riffat Ara Zannat Tama", "designation": "Associate Professor", "department": "Department of Agricultural Economics", "email": "riffatara.zannat@bau.edu.bd", "mobile": "01706626156"},
    {"name": "Dr. Md. Monirul Islam", "designation": "Associate Professor", "department": "Department of Agricultural Economics", "email": "monir96@bau.edu.bd", "mobile": "01349010205"},
    {"name": "Dr. A. K. M. Abdullah Al-Amin", "designation": "Associate Professor", "department": "Department of Agricultural Economics", "email": "abdullah.alamin@bau.edu.bd", "mobile": "07443530627"},
    {"name": "Mrs. Farzana Yeasmin", "designation": "Assistant Professor", "department": "Department of Agricultural Economics", "email": "farzana@bau.edu.bd", "mobile": "01686836902"},
    {"name": "Mr. R. A. Juice", "designation": "Assistant Professor", "department": "Department of Agricultural Economics", "email": "juice.aers@bau.edu.bd", "mobile": "01795673979"},
    {"name": "Mrs. Santa Islam", "designation": "Assistant Professor", "department": "Department of Agricultural Economics", "email": "santa.aers@bau.edu.bd", "mobile": "01736251839"},
    {"name": "Ms. Nazneen Islam Nishat", "designation": "Assistant Professor", "department": "Department of Agricultural Economics", "email": "nazneennishat@bau.edu.bd", "mobile": "01782582919"},

    # Agricultural Finance and Banking
    {"name": "Dr. Md. Akhtaruzzaman Khan", "designation": "Professor", "department": "Department of Agricultural Finance and Banking", "email": "azkhan13@bau.edu.bd", "mobile": "01734128911"},
    {"name": "Mr. Md. Rais Uddin Mian", "designation": "Professor", "department": "Department of Agricultural Finance and Banking", "email": "raisafb70@gmail.com", "mobile": "01715661099"},
    {"name": "ASM Golam Hafeez", "designation": "Professor", "department": "Department of Agricultural Finance and Banking", "email": "ghkennedy01@yahoo.com", "mobile": None},
    {"name": "Dr. M. Sayeedul Haque", "designation": "Professor", "department": "Department of Agricultural Finance and Banking", "email": "bauhero@gmail.com", "mobile": "01711207396"},
    {"name": "Dr. Mohammad Ataur Rahman", "designation": "Professor", "department": "Department of Agricultural Finance and Banking", "email": "marahman@bau.edu.bd", "mobile": "01721199032"},
    {"name": "Mrs. Zarin Tasnim", "designation": "Assistant Professor", "department": "Department of Agricultural Finance and Banking", "email": "zarin_26@yahoo.com", "mobile": "01866125120"},
    {"name": "Ms. Mashrufah Khatun", "designation": "Assistant Professor", "department": "Department of Agricultural Finance and Banking", "email": "emuagf@bau.edu.bd", "mobile": "01762787389"},
    {"name": "Miss. Mezamun-Ara Mukta", "designation": "Assistant Professor", "department": "Department of Agricultural Finance and Banking", "email": "mukta3257@gmail.com", "mobile": "01738626497"},
    {"name": "Dr. Ashley Comma Roy", "designation": "Assistant Professor", "department": "Department of Agricultural Finance and Banking", "email": "roy@bau.edu.bd", "mobile": "01921327893"},

    # Agribusiness and Marketing
    {"name": "Mr. Md. Moniruzzaman", "designation": "Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Dr. Mohammad Jahangir Alam", "designation": "Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Dr. Mohammad Ismail Hossain", "designation": "Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Dr. Nazia Tabassum", "designation": "Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Dr. Md. Salauddin Palash", "designation": "Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Prof. Dr. Sarah Yasmin", "designation": "Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Dr. Dilshad Zahan Ethen", "designation": "Associate Professor", "department": "Department of Agribusiness and Marketing", "email": "ethen@bau.edu.bd", "mobile": "01721969467"},
    {"name": "Mrs. Hurunnahar Khushi", "designation": "Assistant Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Mrs. Eshrat Jahan Mahfuza", "designation": "Assistant Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Mr. Md. Shishir Ahamed", "designation": "Assistant Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Mr. S. M. Shahriar", "designation": "Assistant Professor", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
    {"name": "Miss. Esrat Jahan", "designation": "Lecturer", "department": "Department of Agribusiness and Marketing", "email": None, "mobile": None},
]

def normalize_name(name: str) -> str:
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.|Md\.|Md|Mohammed|Mohammad)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'[^\w\s]', ' ', name)
    return re.sub(r'\s+', ' ', name.lower().strip())

def name_tokens(name: str) -> set:
    return {t for t in normalize_name(name).split() if len(t) > 2}

def names_match(n1: str, n2: str) -> bool:
    norm1 = normalize_name(n1)
    norm2 = normalize_name(n2)
    if norm1 == norm2: return True
    t1 = name_tokens(n1)
    t2 = name_tokens(n2)
    if len(t1) >= 2 and len(t2) >= 2:
        if len(t1 & t2) >= 2: return True
    if len(norm1) > 6 and len(norm2) > 6:
        if norm1 in norm2 or norm2 in norm1: return True
    return False

def main():
    db_path = r'D:\bau-research-engine\database\bau_research.db'
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.execute('PRAGMA busy_timeout = 60000') # 60s timeout
    conn.execute('PRAGMA journal_mode = WAL')
    cur = conn.cursor()

    print(f"Loaded {len(teachers_data)} teachers from prompt.", flush=True)

    inserted, updated = 0, 0
    for t in teachers_data:
        try:
            existing = cur.execute("SELECT id FROM bau_faculty WHERE employee_name LIKE ?", (f"%{t['name'].split()[-1]}%",)).fetchone()
            if existing:
                cur.execute("""
                    UPDATE bau_faculty 
                    SET designation = COALESCE(?, designation),
                        department = COALESCE(?, department),
                        email_official = COALESCE(?, email_official),
                        mobile = COALESCE(?, mobile)
                    WHERE id = ?
                """, (t['designation'], t['department'], t['email'], t['mobile'], existing[0]))
                updated += 1
            else:
                cur.execute("""
                    INSERT INTO bau_faculty (employee_name, designation, department, email_official, mobile)
                    VALUES (?, ?, ?, ?, ?)
                """, (t['name'], t['designation'], t['department'], t['email'], t['mobile']))
                inserted += 1
            conn.commit()
        except Exception as e:
            print(f"Error on {t['name']}: {e}", flush=True)

    print(f"bau_faculty: inserted {inserted}, updated {updated}", flush=True)

    # 2. Re-run match_faculty_to_authors
    print("Fetching faculty and authors...", flush=True)
    faculty_list = cur.execute("SELECT id, employee_name FROM bau_faculty WHERE employee_name IS NOT NULL").fetchall()
    all_authors = cur.execute("SELECT id, name FROM authors").fetchall()
    
    cur.execute("UPDATE authors SET is_bau_faculty = 0")
    
    matched_author_ids = set()
    faculty_author_map = {}
    
    print("Pre-calculating normalized names...", flush=True)
    norm_authors = []
    for auth_id, auth_name in all_authors:
        n = normalize_name(auth_name)
        norm_authors.append((auth_id, n, {t for t in n.split() if len(t) > 2}))

    print("Matching...", flush=True)
    for fac_id, fac_name in faculty_list:
        fac_norm = normalize_name(fac_name)
        fac_toks = {t for t in fac_norm.split() if len(t) > 2}
        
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

    bau_linked_authors = cur.execute("""
        SELECT DISTINCT pa.author_id FROM paper_authors pa
        JOIN paper_institutions pi ON pa.paper_id = pi.paper_id
        WHERE pi.institution_slug = 'bau'
    """).fetchall()
    bau_linked_ids = {r[0] for r in bau_linked_authors}
    
    all_bau_authors = matched_author_ids | bau_linked_ids
    if all_bau_authors:
        cur.executemany("UPDATE authors SET is_bau_faculty = 1 WHERE id = ?", [(aid,) for aid in all_bau_authors])
    
    for fac_id, auth_id in faculty_author_map.items():
        cur.execute("UPDATE bau_faculty SET author_id = ? WHERE id = ?", (auth_id, fac_id))
    
    conn.commit()
    print(f"Matched {len(matched_author_ids)} authors directly by name.", flush=True)
    print(f"Total BAU authors tagged: {len(all_bau_authors)}", flush=True)

    # 3. Enrich scholar_profiles
    print("Enriching scholar_profiles...", flush=True)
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
            'google_scholar_url': None,
            'is_bau': 1,
            'use_bau_logo': 1,
            'photo_url': None,
            'designation': None,
            'department': None,
            'email': None,
            'orcid_id': None,
            'research_gate_url': None,
            'employee_id': None,
            'mobile': None,
        }
        if auth_id in author_faculty_map:
            fac = author_faculty_map[auth_id]
            profile_data.update({
                'google_scholar_url': fac.get('google_scholar_url'),
                'photo_url': fac.get('photo_url'),
                'designation': fac.get('designation'),
                'department': fac.get('department'),
                'email': fac.get('email_official'),
                'orcid_id': fac.get('orcid_id'),
                'research_gate_url': fac.get('research_gate_url') or fac.get('email'),
                'employee_id': fac.get('employee_id_erp'),
                'mobile': fac.get('mobile'),
            })
        batch_upsert.append(profile_data)

    for i in range(0, len(batch_upsert), 500):
        batch = batch_upsert[i:i+500]
        cur.executemany("""
            INSERT INTO scholar_profiles 
            (author_id, affiliation, google_scholar_url, is_bau, use_bau_logo,
             photo_url, designation, department, email, orcid_id, research_gate_url, employee_id, mobile)
            VALUES (:author_id, :affiliation, :google_scholar_url, :is_bau, :use_bau_logo,
                    :photo_url, :designation, :department, :email, :orcid_id, :research_gate_url, :employee_id, :mobile)
            ON CONFLICT(author_id) DO UPDATE SET
                affiliation = excluded.affiliation,
                google_scholar_url = COALESCE(excluded.google_scholar_url, scholar_profiles.google_scholar_url),
                is_bau = excluded.is_bau,
                use_bau_logo = excluded.use_bau_logo,
                photo_url = COALESCE(excluded.photo_url, scholar_profiles.photo_url),
                designation = COALESCE(excluded.designation, scholar_profiles.designation),
                department = COALESCE(excluded.department, scholar_profiles.department),
                email = COALESCE(excluded.email, scholar_profiles.email),
                orcid_id = COALESCE(excluded.orcid_id, scholar_profiles.orcid_id),
                research_gate_url = COALESCE(excluded.research_gate_url, scholar_profiles.research_gate_url),
                employee_id = COALESCE(excluded.employee_id, scholar_profiles.employee_id),
                mobile = COALESCE(excluded.mobile, scholar_profiles.mobile)
        """, batch)
    
    conn.commit()
    conn.close()
    print("Enriched scholar_profiles and committed successfully.", flush=True)

if __name__ == '__main__':
    main()
