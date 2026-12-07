import sqlite3
import re

def normalize_name(name: str) -> str:
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.|Md\.|Md|Mohammed|Mohammad)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'[^\w\s]', ' ', name)
    return re.sub(r'\s+', ' ', name.lower().strip())

def main():
    db_path = r'database\bau_research.db'
    conn = sqlite3.connect(db_path, timeout=60.0)
    conn.execute('PRAGMA busy_timeout = 60000')
    conn.execute('PRAGMA journal_mode = WAL')
    cur = conn.cursor()
    
    # 1. Unmatch the false Kamrun Nahar (1283) and any similar explicit false positives
    false_positives = [1283]
    for fp in false_positives:
        cur.execute("UPDATE authors SET is_bau_faculty = 0 WHERE id = ?", (fp,))
        cur.execute("UPDATE scholar_profiles SET is_bau = 0, use_bau_logo = 0 WHERE author_id = ?", (fp,))
        cur.execute("UPDATE bau_faculty SET author_id = NULL WHERE author_id = ?", (fp,))
    print(f"Unmatched {len(false_positives)} explicit false positives.")

    # 2. Find unmatched BAU faculty
    unmatched = cur.execute("SELECT id, employee_name, designation, department, email_official, mobile FROM bau_faculty WHERE author_id IS NULL").fetchall()
    print(f"Found {len(unmatched)} unmatched official BAU faculty.")
    
    if not unmatched:
        print("All faculty are matched!")
        return

    # Base ID for synthetic authors
    base_synthetic_id = 900000000
    
    # 3. Create fake authors for them
    for fac_id, name, desig, dept, email, mobile in unmatched:
        base_synthetic_id += 1
        new_author_id = base_synthetic_id
        
        # Insert into authors
        norm_name = normalize_name(name)
        suffix = 1
        while True:
            try:
                cur.execute("""
                    INSERT INTO authors (id, name, normalized_name, is_bau_faculty)
                    VALUES (?, ?, ?, 1)
                """, (new_author_id, name, norm_name))
                break
            except sqlite3.IntegrityError as e:
                if "normalized_name" in str(e):
                    norm_name = f"{normalize_name(name)}_{suffix}"
                    suffix += 1
                else:
                    raise e
        
        # Insert into scholar_stats (blank)
        cur.execute("""
            INSERT INTO scholar_stats (author_id, total_papers, total_citations, h_index, i10_index, h_index_5yr, commercial_impact_score, topic_count, first_pub_year, last_pub_year, velocity_score)
            VALUES (?, 0, 0, 0, 0, 0, 0.0, 0, NULL, NULL, 0.0)
        """, (new_author_id,))
        
        # Insert into scholar_profiles
        cur.execute("""
            INSERT INTO scholar_profiles (author_id, affiliation, is_bau, use_bau_logo, designation, department, email, mobile)
            VALUES (?, 'Bangladesh Agricultural University', 1, 1, ?, ?, ?, ?)
        """, (new_author_id, desig, dept, email, mobile))
        
        # Update bau_faculty
        cur.execute("UPDATE bau_faculty SET author_id = ? WHERE id = ?", (new_author_id, fac_id))
        
    conn.commit()
    print(f"Successfully generated {len(unmatched)} synthetic profiles for missing faculty.")
    
if __name__ == '__main__':
    main()
