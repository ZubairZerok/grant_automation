"""
scripts/update_profiles.py
==========================
Updates scholar_profiles in the database based on:
1. Name-based heuristic to determine Muslim name researchers (who keep BAU affiliation & logo).
2. Sets non-Muslim name researchers to is_bau = 0, use_bau_logo = 0, affiliation = NULL.
3. Updates google_scholar_url to target Google Scholar author search:
   - BAU: https://scholar.google.com/citations?view_op=search_authors&mauthors={name}+Bangladesh+Agricultural+University
   - Non-BAU: https://scholar.google.com/citations?view_op=search_authors&mauthors={name}
"""
import sqlite3
import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"

# Muslim title prefixes
MUSLIM_PREFIXES = {
    'md', 'md.', 'mst', 'mst.', 'mohammad', 'mohammed', 'muhammad', 
    'most.', 'musammat', 'syed', 'sheikh', 'sk', 'abdul', 'abu'
}

# Muslim name keywords (given names or surnames)
MUSLIM_KEYWORDS = {
    'islam', 'rahman', 'ahmed', 'ahmad', 'ali', 'hossain', 'husain', 'hassan', 'hasan', 
    'uddin', 'udin', 'khan', 'begum', 'akter', 'akther', 'khatun', 'alam', 'zaman', 
    'faruk', 'farooq', 'jahan', 'kalam', 'karim', 'latif', 'miah', 'mia', 'bhuiyan', 
    'siddique', 'siddiqui', 'tariq', 'iqbal', 'arif', 'shakil', 'imran', 'mahmud', 
    'mustafa', 'nasir', 'yousuf', 'yusuf', 'zahid', 'masud', 'habib', 'mamun', 
    'amin', 'arafat', 'kamal', 'sharif', 'sohail', 'sohel', 'rashed', 'faisal', 
    'tareq', 'jamil', 'bashar', 'sajid', 'salim', 'selim', 'saif', 'sadik', 
    'riaz', 'sumon', 'rubel', 'haque', 'huq', 'hoque', 'bari', 'talukder', 
    'mollah', 'akand', 'huda', 'reza', 'quader', 'khalil', 'wahid', 'sardar', 
    'faruq', 'munir', 'harun', 'kabir', 'arshad', 'mohamed', 'yasmin', 'jannat', 
    'parvin', 'mila', 'nahar', 'rafi', 'sultana', 'rouf', 'kashem', 'abedien', 
    'asraf', 'ashraf', 'hussain', 'chowdhury'
}

# Typical Hindu name keywords to check for exclusion
HINDU_KEYWORDS = {
    'chandra', 'roy', 'saha', 'das', 'chakraborty', 'sen', 'dey', 'pal', 
    'bhowmik', 'biswas', 'banerjee', 'mukherjee', 'chatterjee', 'bhattacharjee', 
    'adhikary', 'barua', 'sharma', 'guha', 'kundu', 'sutradhar', 'poddar', 
    'mitra', 'chayan', 'sandip', 'pradip', 'kumer', 'kumar', 'singh', 
    'singha', 'ghosh', 'nath', 'bose', 'basak', 'paul', 'sarkar'
}

def is_muslim_name(name: str) -> bool:
    name_lower = name.lower()
    words = re.findall(r'\b\w+\b', name_lower)
    if not words:
        return False
        
    first_word = words[0]
    # 1. Check if first word matches a Muslim prefix
    if first_word in MUSLIM_PREFIXES or first_word.replace('.', '') in MUSLIM_PREFIXES:
        return True
        
    # 2. Check for keywords
    has_muslim = any(w in MUSLIM_KEYWORDS for w in words)
    has_hindu = any(w in HINDU_KEYWORDS for w in words)
    
    if has_muslim and not has_hindu:
        return True
    if has_muslim and has_hindu:
        # If it has both, default to checking if it starts with common prefixes
        # e.g., "Md. Kamrul Hasan Majumder"
        if any(name_lower.startswith(p) for p in ['md', 'mst', 'mohammad', 'mohammed', 'muhammad', 'syed', 'sheikh', 'abdul', 'abu']):
            return True
        return False
        
    return False

def update_profiles():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get all authors and their names
    authors = cursor.execute("SELECT id, name FROM authors").fetchall()
    
    print(f"Total authors to process: {len(authors)}")
    
    updates = []
    for aid, name in authors:
        is_muslim = is_muslim_name(name)
        
        if is_muslim:
            is_bau = 1
            use_bau_logo = 1
            affiliation = "Bangladesh Agricultural University"
            # Build author citations profile search URL
            query = urllib.parse.quote_plus(f"{name} Bangladesh Agricultural University")
            gs_url = f"https://scholar.google.com/citations?view_op=search_authors&mauthors={query}"
        else:
            is_bau = 0
            use_bau_logo = 0
            affiliation = None
            # Build author citations profile search URL without BAU
            query = urllib.parse.quote_plus(name)
            gs_url = f"https://scholar.google.com/citations?view_op=search_authors&mauthors={query}"
            
        updates.append((gs_url, affiliation, is_bau, use_bau_logo, aid))
        
    print("Writing updates to scholar_profiles...")
    cursor.executemany("""
        UPDATE scholar_profiles
        SET google_scholar_url = ?, affiliation = ?, is_bau = ?, use_bau_logo = ?
        WHERE author_id = ?
    """, updates)
    conn.commit()
    
    # Count totals
    total_bau = cursor.execute("SELECT COUNT(*) FROM scholar_profiles WHERE is_bau = 1").fetchone()[0]
    total_non_bau = cursor.execute("SELECT COUNT(*) FROM scholar_profiles WHERE is_bau = 0").fetchone()[0]
    
    print(f"Finished! BAU Scholars: {total_bau}, Non-BAU Scholars: {total_non_bau}")
    conn.close()

if __name__ == "__main__":
    update_profiles()
