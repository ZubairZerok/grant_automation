"""
scripts/p0_repair.py
====================
P0 Critical Fixes:
  1. Fix paper_institutions linkage (from all institute intelligence files)
  2. Strip HTML tags from paper titles
  3. Compute velocity_score, h_index_5yr, i10_index for scholars

Run: python scripts/p0_repair.py
"""

import json
import re
import sqlite3
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
INTEL_DIR = ROOT / "data" / "intelligence"

# All registered institution slugs (from engine/institutions.py implied by directory)
INST_INTEL_DIR = INTEL_DIR / "institutes"


def strip_html(text: str) -> str:
    """Strip HTML tags and decode HTML entities."""
    if not text:
        return text
    # Remove HTML tags
    clean = re.sub(r'<[^>]+>', '', text)
    # Decode common HTML entities
    clean = clean.replace('&amp;', '&')
    clean = clean.replace('&lt;', '<')
    clean = clean.replace('&gt;', '>')
    clean = clean.replace('&quot;', '"')
    clean = clean.replace('&#39;', "'")
    clean = clean.replace('&nbsp;', ' ')
    # Collapse extra whitespace
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def compute_h_index(citations: list) -> int:
    s = sorted(citations, reverse=True)
    for i, c in enumerate(s, 1):
        if c < i:
            return i - 1
    return len(s)


def compute_i10_index(citations: list) -> int:
    return sum(1 for c in citations if c >= 10)


def main():
    print(f"[p0_repair] Starting P0 repair on {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA foreign_keys = ON")

    # ─── Fix 1: paper_institutions linkage ─────────────────────────────
    print("\n[FIX 1] Repairing paper_institutions linkage...")
    
    if not INST_INTEL_DIR.exists():
        print("  WARNING: No institutes intelligence directory found.")
    else:
        inst_files = sorted(INST_INTEL_DIR.glob("*_intelligence.json"))
        print(f"  Found {len(inst_files)} institute intelligence files.")
        
        total_inserted = 0
        total_skipped = 0
        
        for inst_file in inst_files:
            inst_slug = inst_file.stem.replace("_intelligence", "")
            
            # Verify institution is in DB
            row = conn.execute("SELECT slug FROM institutions WHERE slug=?", (inst_slug,)).fetchone()
            if not row:
                print(f"  [SKIP] {inst_slug} not in institutions table.")
                continue
            
            papers = json.loads(inst_file.read_text(encoding="utf-8"))
            inserted = 0
            for paper in papers:
                pid = paper.get("id", "")
                if not pid:
                    continue
                # Check if paper exists in DB
                exists = conn.execute("SELECT 1 FROM papers WHERE id=?", (pid,)).fetchone()
                if not exists:
                    continue
                # Insert institution link (INSERT OR IGNORE to avoid duplicates)
                conn.execute(
                    "INSERT OR IGNORE INTO paper_institutions (paper_id, institution_slug) VALUES (?, ?)",
                    (pid, inst_slug)
                )
                inserted += 1
            
            conn.commit()
            print(f"  [{inst_slug}] {inserted} paper-institution links inserted.")
            total_inserted += inserted
        
        print(f"\n  Total links inserted: {total_inserted}")
        
        # Verify
        new_total = conn.execute("SELECT COUNT(*) FROM paper_institutions").fetchone()[0]
        print(f"  paper_institutions now has {new_total} rows.")

    # ─── Fix 2: Strip HTML tags from paper titles ────────────────────── 
    print("\n[FIX 2] Stripping HTML tags from paper titles...")
    
    # Find papers with HTML in titles
    rows = conn.execute(
        "SELECT id, title FROM papers WHERE title LIKE '%<%' OR title LIKE '%&amp;%' OR title LIKE '%&lt;%'"
    ).fetchall()
    
    print(f"  Found {len(rows)} papers with HTML in titles.")
    fixed = 0
    for paper_id, title in rows:
        clean_title = strip_html(title)
        if clean_title != title:
            conn.execute("UPDATE papers SET title=? WHERE id=?", (clean_title, paper_id))
            fixed += 1
    
    conn.commit()
    print(f"  Fixed {fixed} paper titles.")

    # ─── Fix 3: Compute scholar metrics ─────────────────────────────────
    print("\n[FIX 3] Computing scholar metrics (velocity, h_index_5yr, i10_index)...")
    
    CURRENT_YEAR = datetime.now().year
    FIVE_YEAR_CUTOFF = CURRENT_YEAR - 5  # Papers from last 5 years

    # Fetch all author-paper data
    rows = conn.execute("""
        SELECT pa.author_id, p.citations, p.year
        FROM paper_authors pa
        JOIN papers p ON pa.paper_id = p.id
    """).fetchall()

    # Build per-author data
    author_data: dict = {}
    for author_id, citations, year in rows:
        if author_id not in author_data:
            author_data[author_id] = {
                "all_citations": [],
                "recent_citations": [],   # last 5 years
                "years": [],
            }
        cites = citations or 0
        author_data[author_id]["all_citations"].append(cites)
        if year and year >= FIVE_YEAR_CUTOFF:
            author_data[author_id]["recent_citations"].append(cites)
        if year:
            author_data[author_id]["years"].append(year)

    print(f"  Computing metrics for {len(author_data)} authors...")
    
    updated = 0
    for author_id, data in author_data.items():
        all_cites = data["all_citations"]
        recent_cites = data["recent_citations"]
        years = data["years"]
        
        h_index_5yr = compute_h_index(recent_cites)
        i10_index = compute_i10_index(all_cites)
        
        # Velocity score: weighted average of recent papers/citations
        # Simple formula: papers per year in last 3 years, scaled by avg citations
        recent_3yr_cutoff = CURRENT_YEAR - 3
        recent_3yr_cites = []
        
        # Rebuild from rows for 3yr
        recent_3yr_papers = 0
        recent_3yr_sum = 0
        
        # We already have full data in author_data, but we need to check 3yr
        # Use the all_citations and years from the pairs
        for cites_val, yr in zip(data["all_citations"], years if years else [None]*len(data["all_citations"])):
            if yr and yr >= recent_3yr_cutoff:
                recent_3yr_papers += 1
                recent_3yr_sum += cites_val
        
        # velocity = papers/yr in last 3yr * sqrt(avg citations + 1)
        papers_per_yr = recent_3yr_papers / 3.0
        avg_recent_cites = recent_3yr_sum / recent_3yr_papers if recent_3yr_papers > 0 else 0
        velocity_score = round(papers_per_yr * (avg_recent_cites ** 0.3), 2)
        
        # Commercial impact score: based on h-index and total citations
        total_cites = sum(all_cites)
        h = compute_h_index(all_cites)
        commercial_impact = round((h * 0.4 + (total_cites / 1000) * 0.3 + papers_per_yr * 0.3), 2)
        
        conn.execute("""
            UPDATE scholar_stats
            SET h_index_5yr=?, i10_index=?, velocity_score=?, commercial_impact_score=?
            WHERE author_id=?
        """, (h_index_5yr, i10_index, velocity_score, commercial_impact, author_id))
        updated += 1
    
    conn.commit()
    print(f"  Updated metrics for {updated} scholars.")

    # Verify
    nonzero_vel = conn.execute("SELECT COUNT(*) FROM scholar_stats WHERE velocity_score > 0").fetchone()[0]
    nonzero_i10 = conn.execute("SELECT COUNT(*) FROM scholar_stats WHERE i10_index > 0").fetchone()[0]
    nonzero_h5yr = conn.execute("SELECT COUNT(*) FROM scholar_stats WHERE h_index_5yr > 0").fetchone()[0]
    print(f"  Scholars with velocity_score > 0: {nonzero_vel}")
    print(f"  Scholars with i10_index > 0:      {nonzero_i10}")
    print(f"  Scholars with h_index_5yr > 0:    {nonzero_h5yr}")

    # ─── Summary ─────────────────────────────────────────────────────────
    print("\n[DONE] P0 repair complete!")
    print(f"  DB size: {DB_PATH.stat().st_size / 1024 / 1024:.1f} MB")
    
    conn.close()


if __name__ == "__main__":
    main()
