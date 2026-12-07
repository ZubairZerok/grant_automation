"""
sync_bau_faculty.py
===================
Comprehensive BAU faculty sync:
1. Upgrades bau_faculty schema with rich columns
2. Imports teachers_data.json (rich AM dept data: photo, email, ORCID, Google Scholar)
3. Updates is_bau_faculty flag using improved name matching
4. Enriches scholar_profiles with photo_url, designation, department, email, orcid, google_scholar_url
5. Ensures all 443+ BAU faculty authors appear in scholar_profiles
"""
import sqlite3
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
TEACHERS_JSON = ROOT / "teachers_data.json"


def normalize_name(name: str) -> str:
    """Strip titles, punctuation, normalize spaces, lowercase."""
    # Remove common titles/prefixes
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.|Md\.|Md|Mohammed|Mohammad)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.)\s*', '', name, flags=re.IGNORECASE)
    # Remove punctuation except spaces
    name = re.sub(r'[^\w\s]', ' ', name)
    # Normalize spaces
    name = re.sub(r'\s+', ' ', name.lower().strip())
    return name


def name_tokens(name: str) -> set:
    """Get significant tokens from a name (> 2 chars)."""
    return {t for t in normalize_name(name).split() if len(t) > 2}


def names_match(n1: str, n2: str) -> bool:
    """Returns True if names are a reasonable match."""
    norm1 = normalize_name(n1)
    norm2 = normalize_name(n2)
    
    # Exact normalized match
    if norm1 == norm2:
        return True
    
    # Token overlap: if 2+ significant tokens match, consider it a match
    t1 = name_tokens(n1)
    t2 = name_tokens(n2)
    if len(t1) >= 2 and len(t2) >= 2:
        overlap = t1 & t2
        if len(overlap) >= 2:
            return True
    
    # Substring: one contains the other (for abbreviated names)
    if len(norm1) > 6 and len(norm2) > 6:
        if norm1 in norm2 or norm2 in norm1:
            return True
    
    return False


def upgrade_schema(conn):
    """Add rich columns to bau_faculty and scholar_profiles."""
    cur = conn.cursor()
    
    # Add columns to bau_faculty if not exist
    bau_faculty_cols = {r[1] for r in cur.execute("PRAGMA table_info(bau_faculty)").fetchall()}
    
    new_cols = [
        ("employee_id_erp", "TEXT"),
        ("photo_url", "TEXT"),
        ("email_official", "TEXT"),
        ("google_scholar_url", "TEXT"),
        ("orcid_id", "TEXT"),
        ("research_gate_url", "TEXT"),
        ("web_of_science_url", "TEXT"),
        ("scopus_id", "TEXT"),
        ("mobile", "TEXT"),
        ("about_me", "TEXT"),
        ("author_id", "INTEGER"),   # FK to authors table
    ]
    
    for col_name, col_type in new_cols:
        if col_name not in bau_faculty_cols:
            cur.execute(f"ALTER TABLE bau_faculty ADD COLUMN {col_name} {col_type}")
            print(f"  Added bau_faculty.{col_name}")
    
    # Upgrade scholar_profiles
    sp_cols = {r[1] for r in cur.execute("PRAGMA table_info(scholar_profiles)").fetchall()}
    
    sp_new_cols = [
        ("photo_url", "TEXT"),
        ("designation", "TEXT"),
        ("department", "TEXT"),
        ("email", "TEXT"),
        ("orcid_id", "TEXT"),
        ("research_gate_url", "TEXT"),
        ("employee_id", "TEXT"),
        ("mobile", "TEXT"),
    ]
    
    for col_name, col_type in sp_new_cols:
        if col_name not in sp_cols:
            cur.execute(f"ALTER TABLE scholar_profiles ADD COLUMN {col_name} {col_type}")
            print(f"  Added scholar_profiles.{col_name}")
    
    conn.commit()
    print("Schema upgrade complete.")


def import_teachers_data(conn):
    """Import teachers_data.json into bau_faculty with full richness."""
    if not TEACHERS_JSON.exists():
        print("teachers_data.json not found, skipping.")
        return
    
    with open(TEACHERS_JSON, 'r', encoding='utf-8') as f:
        teachers = json.load(f)
    
    print(f"\nImporting {len(teachers)} teachers from teachers_data.json...")
    cur = conn.cursor()
    
    for t in teachers:
        raw_name = t.get('EMPLOYEE_NAME', '').strip()
        emp_id = t.get('EMPLOYEE_ID', '').strip()
        
        if not raw_name:
            continue
        
        # Extract clean orcid
        orcid = t.get('ORCID_ID', '') or ''
        if orcid:
            orcid_match = re.search(r'(\d{4}-\d{4}-\d{4}-\d{3}[\dX])', orcid)
            orcid = orcid_match.group(1) if orcid_match else orcid
            if not orcid.startswith('https'):
                orcid = f"https://orcid.org/{orcid}" if orcid else None
        else:
            orcid = None
        
        google_scholar = t.get('GOOGLE_SCHOLAR_LINK', '') or None
        if google_scholar:
            google_scholar = google_scholar.strip()
        
        research_gate = t.get('RESEARCH_GATE_LINK', '') or None
        if research_gate:
            research_gate = research_gate.strip()
        
        scopus = t.get('SCOPUS_ID', '') or None
        web_of_science = t.get('WEB_OF_SCIENCE', '') or None
        photo_url = t.get('EMPLOYEE_PHOTO', '') or None
        email = t.get('EMAIL', '') or None
        mobile = t.get('MOBILE', '') or None
        designation = t.get('DESIGNATION', '') or None
        
        # Department: from employee_id prefix (e.g., AM = Agribusiness and Marketing)
        dept_map = {
            'AM': 'Department of Agribusiness and Marketing',
            'AGRON': 'Department of Agronomy',
            'SS': 'Department of Soil Science',
            'ENTOM': 'Department of Entomology',
            'HORT': 'Department of Horticulture',
            'ABG': 'Department of Animal Breeding and Genetics',
        }
        dept_prefix = re.match(r'([A-Z]+)', emp_id)
        department = dept_map.get(dept_prefix.group(1) if dept_prefix else '', 'Bangladesh Agricultural University')
        
        # Check if this teacher already exists in bau_faculty by employee_id
        existing = cur.execute(
            "SELECT id FROM bau_faculty WHERE employee_id_erp = ?", (emp_id,)
        ).fetchone()
        
        if existing:
            # Update with richer data
            cur.execute("""
                UPDATE bau_faculty SET
                    photo_url = ?,
                    email_official = ?,
                    google_scholar_url = ?,
                    orcid_id = ?,
                    research_gate_url = ?,
                    web_of_science_url = ?,
                    scopus_id = ?,
                    mobile = ?,
                    designation = ?,
                    department = ?
                WHERE employee_id_erp = ?
            """, (photo_url, email, google_scholar, orcid, research_gate,
                  web_of_science, scopus, mobile, designation, department, emp_id))
        else:
            # Try to find by name match
            existing_by_name = cur.execute(
                "SELECT id FROM bau_faculty WHERE employee_name LIKE ?",
                (f"%{raw_name.split()[-1]}%",)
            ).fetchone()
            
            if existing_by_name:
                cur.execute("""
                    UPDATE bau_faculty SET
                        employee_id_erp = ?,
                        photo_url = ?,
                        email_official = ?,
                        google_scholar_url = ?,
                        orcid_id = ?,
                        research_gate_url = ?,
                        web_of_science_url = ?,
                        scopus_id = ?,
                        mobile = ?,
                        designation = COALESCE(designation, ?),
                        department = COALESCE(department, ?)
                    WHERE id = ?
                """, (emp_id, photo_url, email, google_scholar, orcid, research_gate,
                      web_of_science, scopus, mobile, designation, department, existing_by_name[0]))
            else:
                # Insert new record
                cur.execute("""
                    INSERT INTO bau_faculty 
                    (employee_id_erp, employee_name, designation, department, email_official,
                     photo_url, google_scholar_url, orcid_id, research_gate_url,
                     web_of_science_url, scopus_id, mobile)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (emp_id, raw_name, designation, department, email,
                      photo_url, google_scholar, orcid, research_gate,
                      web_of_science, scopus, mobile))
    
    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM bau_faculty").fetchone()[0]
    print(f"bau_faculty now has {total} records.")


def match_faculty_to_authors(conn):
    """Match bau_faculty names to authors table and set is_bau_faculty flag."""
    cur = conn.cursor()
    
    # Get all bau_faculty names
    faculty_list = cur.execute(
        "SELECT id, employee_name FROM bau_faculty WHERE employee_name IS NOT NULL"
    ).fetchall()
    
    print(f"\nMatching {len(faculty_list)} faculty names to authors...")
    
    # Get all authors
    all_authors = cur.execute("SELECT id, name FROM authors").fetchall()
    print(f"Total authors in DB: {len(all_authors)}")
    
    # Reset all is_bau_faculty to 0
    cur.execute("UPDATE authors SET is_bau_faculty = 0")
    
    match_count = 0
    matched_author_ids = set()
    faculty_author_map = {}  # faculty_id -> author_id
    
    for fac_id, fac_name in faculty_list:
        for auth_id, auth_name in all_authors:
            if names_match(fac_name, auth_name):
                matched_author_ids.add(auth_id)
                if fac_id not in faculty_author_map:
                    faculty_author_map[fac_id] = auth_id
    
    # Also: find all authors linked to BAU papers (institution_slug = 'bau')
    bau_linked_authors = cur.execute("""
        SELECT DISTINCT pa.author_id FROM paper_authors pa
        JOIN paper_institutions pi ON pa.paper_id = pi.paper_id
        WHERE pi.institution_slug = 'bau'
    """).fetchall()
    bau_linked_ids = {r[0] for r in bau_linked_authors}
    
    # Tag matched + BAU-linked authors
    all_bau_authors = matched_author_ids | bau_linked_ids
    
    if all_bau_authors:
        cur.executemany(
            "UPDATE authors SET is_bau_faculty = 1 WHERE id = ?",
            [(aid,) for aid in all_bau_authors]
        )
    
    # Update bau_faculty.author_id for matched records
    for fac_id, auth_id in faculty_author_map.items():
        cur.execute("UPDATE bau_faculty SET author_id = ? WHERE id = ?", (auth_id, fac_id))
    
    conn.commit()
    
    total_tagged = cur.execute("SELECT COUNT(*) FROM authors WHERE is_bau_faculty = 1").fetchone()[0]
    print(f"Tagged {total_tagged} authors as BAU faculty/linked.")
    print(f"Direct name-matched: {len(matched_author_ids)}")
    print(f"BAU-paper-linked: {len(bau_linked_ids)}")
    print(f"Total unique: {len(all_bau_authors)}")
    
    return faculty_author_map


def enrich_scholar_profiles(conn, faculty_author_map):
    """Add/update scholar_profiles with rich BAU faculty data."""
    cur = conn.cursor()
    
    print("\nEnriching scholar_profiles with BAU faculty data...")
    
    # For all BAU authors, ensure they have a scholar_profile entry
    bau_authors = cur.execute("""
        SELECT a.id, a.name FROM authors a
        WHERE a.is_bau_faculty = 1
        ORDER BY a.id
    """).fetchall()
    
    print(f"Processing {len(bau_authors)} BAU authors...")
    
    # Build reverse map: author_id -> faculty record
    author_faculty_map = {}
    for fac_id, auth_id in faculty_author_map.items():
        fac_record = cur.execute(
            "SELECT * FROM bau_faculty WHERE id = ?", (fac_id,)
        ).fetchone()
        if fac_record:
            author_faculty_map[auth_id] = dict(fac_record)
    
    # Also build map from employee_id prefix to dept
    batch_upsert = []
    for auth_id, auth_name in bau_authors:
        # Default BAU profile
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
        
        # Enrich from bau_faculty match
        if auth_id in author_faculty_map:
            fac = author_faculty_map[auth_id]
            profile_data.update({
                'google_scholar_url': fac.get('google_scholar_url'),
                'photo_url': fac.get('photo_url'),
                'designation': fac.get('designation'),
                'department': fac.get('department'),
                'email': fac.get('email_official'),
                'orcid_id': fac.get('orcid_id'),
                'research_gate_url': fac.get('research_gate_url') or fac.get('email'),  # email col has researchgate URL in old data
                'employee_id': fac.get('employee_id_erp'),
                'mobile': fac.get('mobile'),
            })
        
        batch_upsert.append(profile_data)
    
    # Upsert in batches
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
        print(f"  Upserted {min(i+500, len(batch_upsert))} profiles...")
    
    total = cur.execute("SELECT COUNT(*) FROM scholar_profiles WHERE is_bau = 1").fetchone()[0]
    print(f"Done! {total} BAU scholar profiles in DB.")


def print_summary(conn):
    cur = conn.cursor()
    print("\n=== SYNC SUMMARY ===")
    print(f"Total authors: {cur.execute('SELECT COUNT(*) FROM authors').fetchone()[0]}")
    print(f"BAU faculty authors: {cur.execute('SELECT COUNT(*) FROM authors WHERE is_bau_faculty=1').fetchone()[0]}")
    print(f"bau_faculty records: {cur.execute('SELECT COUNT(*) FROM bau_faculty').fetchone()[0]}")
    print(f"bau_faculty with photo: {cur.execute('SELECT COUNT(*) FROM bau_faculty WHERE photo_url IS NOT NULL').fetchone()[0]}")
    print(f"bau_faculty with google scholar: {cur.execute('SELECT COUNT(*) FROM bau_faculty WHERE google_scholar_url IS NOT NULL').fetchone()[0]}")
    print(f"scholar_profiles total: {cur.execute('SELECT COUNT(*) FROM scholar_profiles').fetchone()[0]}")
    print(f"scholar_profiles (BAU): {cur.execute('SELECT COUNT(*) FROM scholar_profiles WHERE is_bau=1').fetchone()[0]}")
    print(f"scholar_profiles with photo: {cur.execute('SELECT COUNT(*) FROM scholar_profiles WHERE photo_url IS NOT NULL').fetchone()[0]}")


if __name__ == '__main__':
    print("=== BAU Faculty Sync Script ===")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    try:
        print("\n1. Upgrading schema...")
        upgrade_schema(conn)
        
        print("\n2. Importing teachers_data.json...")
        import_teachers_data(conn)
        
        print("\n3. Matching faculty to authors & tagging BAU authors...")
        faculty_author_map = match_faculty_to_authors(conn)
        
        print("\n4. Enriching scholar_profiles...")
        enrich_scholar_profiles(conn, faculty_author_map)
        
        print_summary(conn)
        
    finally:
        conn.close()
    
    print("\nSync complete!")
