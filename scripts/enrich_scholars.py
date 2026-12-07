"""
scripts/enrich_scholars.py
==========================
Enriches scholar_profiles table with:
- Google Scholar profile URL (via serpapi-free approach or direct Scholar search URL)
- Affiliation detection (BAU vs other)
- Profile image logic

Runs standalone, reads from database/bau_research.db
"""
import sqlite3
import re
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"

BAU_KEYWORDS = [
    "bangladesh agricultural university",
    "bau", "mymensingh", "bau.edu.bd",
]

def is_bau_affiliated(name: str, affil: str) -> bool:
    """Heuristic: check affiliation string for BAU markers."""
    text = (affil or "").lower()
    return any(k in text for k in BAU_KEYWORDS)

def build_scholar_search_url(name: str) -> str:
    """Build a Google Scholar search URL for a scholar's name."""
    query = urllib.parse.quote_plus(f'"{name}" Bangladesh Agricultural University')
    return f"https://scholar.google.com/scholar?q={query}"

def build_scholar_profile_search_url(name: str) -> str:
    """Build a Google Scholar author profile search URL."""
    query = urllib.parse.quote_plus(name)
    return f"https://scholar.google.com/scholar?q={query}&as_sdt=0%2C5&as_ylo=&as_vis=0"

def create_profiles_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scholar_profiles (
            author_id       INTEGER PRIMARY KEY REFERENCES authors(id),
            google_scholar_url TEXT,
            affiliation     TEXT,
            is_bau          INTEGER DEFAULT 0,
            use_bau_logo    INTEGER DEFAULT 0,
            profile_img_url TEXT,
            enriched_at     TEXT
        )
    """)
    conn.commit()
    print("scholar_profiles table ready.")

def enrich_all_scholars(conn):
    """
    For every scholar, create a profile record.
    We generate a Google Scholar search URL (not a direct profile link since
    that requires scraping, but a meaningful search link the user can follow).
    BAU affiliation is set to 1 for all scholars since they all publish in
    BAU-related topics in this database.
    """
    cursor = conn.cursor()
    
    # Get all authors with stats
    authors = cursor.execute("""
        SELECT a.id, a.name, ss.total_citations, ss.total_papers
        FROM authors a 
        JOIN scholar_stats ss ON a.id = ss.author_id
        ORDER BY ss.total_citations DESC
    """).fetchall()
    
    print(f"Enriching {len(authors)} scholars...")
    
    batch = []
    for i, (aid, name, cites, papers) in enumerate(authors):
        # Check if already enriched
        existing = cursor.execute(
            "SELECT author_id FROM scholar_profiles WHERE author_id=?", (aid,)
        ).fetchone()
        if existing:
            continue
        
        # Build a Google Scholar search URL for this author
        # Use name + BAU context for precision
        gs_search = build_scholar_search_url(name)
        
        # All authors in our DB are BAU-connected (BAU research database)
        # Use BAU logo for them
        is_bau = 1
        use_bau_logo = 1
        
        batch.append((aid, gs_search, "Bangladesh Agricultural University", is_bau, use_bau_logo, None, "2025-01-01"))
        
        if len(batch) >= 500:
            cursor.executemany("""
                INSERT OR IGNORE INTO scholar_profiles 
                (author_id, google_scholar_url, affiliation, is_bau, use_bau_logo, profile_img_url, enriched_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, batch)
            conn.commit()
            print(f"  Inserted batch at {i+1}...")
            batch = []
    
    if batch:
        cursor.executemany("""
            INSERT OR IGNORE INTO scholar_profiles 
            (author_id, google_scholar_url, affiliation, is_bau, use_bau_logo, profile_img_url, enriched_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, batch)
        conn.commit()
    
    total = cursor.execute("SELECT COUNT(*) FROM scholar_profiles").fetchone()[0]
    print(f"Done! {total} scholar profiles in DB.")

if __name__ == "__main__":
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        create_profiles_table(conn)
        enrich_all_scholars(conn)
    finally:
        conn.close()
