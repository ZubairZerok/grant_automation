"""
scripts/ingest_new_openalex_papers.py
======================================
Ingests brand-new OpenAlex papers crawled from Bangladesh for the 199 topics
into database/bau_research.db without touching existing analyses.
"""

import json
import sqlite3
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
CACHE_FILE = ROOT / "scratch" / "new_bangladesh_works.json"

def normalize_name(name: str) -> str:
    return re.sub(r"\s+", " ", name.strip().lower())

def strip_html(text: str) -> str:
    if not text:
        return ""
    clean = re.sub(r'<[^>]+>', '', text)
    clean = clean.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    clean = clean.replace('&quot;', '"').replace('&#39;', "'").replace('&nbsp;', ' ')
    return re.sub(r'\s+', ' ', clean).strip()

def run_ingest(dry_run=False):
    if not CACHE_FILE.exists():
        print(f"Cache file {CACHE_FILE} not found!")
        return

    print(f"Loading cached new works from {CACHE_FILE}...")
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"Total works to process: {len(data)}")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    existing_pids = set(r[0] for r in cursor.execute("SELECT id FROM papers").fetchall())
    print(f"Existing papers in DB: {len(existing_pids)}")

    # Load institutions slug map by ROR and name
    inst_by_ror = {}
    inst_by_name = {}
    for row in cursor.execute("SELECT slug, ror, name FROM institutions").fetchall():
        slug, ror, name = row
        if ror:
            inst_by_ror[ror.lower()] = slug
        if name:
            inst_by_name[name.lower()] = slug

    new_papers_inserted = 0
    new_authors_inserted = 0
    new_paper_inst_inserted = 0

    if dry_run:
        print("[DRY RUN] Simulating ingestion...")
        to_insert = [item for item in data if item["work"].get("id") not in existing_pids]
        print(f"[DRY RUN] Would insert {len(to_insert)} new papers into DB.")
        conn.close()
        return len(to_insert)

    print("Beginning transaction...")
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute("BEGIN TRANSACTION")

    try:
        for idx, item in enumerate(data):
            topic_slug = item.get("topic_slug")
            work = item.get("work", {})
            pid = work.get("id")
            if not pid or pid in existing_pids:
                continue

            title = strip_html(work.get("title") or "")
            year = work.get("publication_year")
            
            # Journal / host venue
            primary_loc = work.get("primary_location") or {}
            source = primary_loc.get("source") or {}
            journal = source.get("display_name") or ""
            
            doi = work.get("doi") or ""
            citations = work.get("cited_by_count") or 0
            work_type = work.get("type") or "journal-article"
            is_peer_reviewed = 1 if work.get("is_peer_reviewed") else 0
            open_access_status = (work.get("open_access") or {}).get("oa_status") or "closed"

            # Insert paper
            cursor.execute("""
                INSERT OR IGNORE INTO papers
                  (id, title, year, journal, doi, citations, topic_slug,
                   work_type, is_peer_reviewed, open_access_status)
                VALUES (?,?,?,?,?,?,?,?,?,?)
            """, (pid, title, year, journal, doi, citations, topic_slug,
                  work_type, is_peer_reviewed, open_access_status))
            new_papers_inserted += 1

            # Authors and Paper-Authors
            for pos, authorship in enumerate(work.get("authorships", [])):
                author_obj = authorship.get("author") or {}
                author_name = author_obj.get("display_name")
                if not author_name or not author_name.strip():
                    continue
                author_name = author_name.strip()
                norm = normalize_name(author_name)
                
                cursor.execute("INSERT OR IGNORE INTO authors (name, normalized_name) VALUES (?,?)", (author_name, norm))
                author_row = cursor.execute("SELECT id FROM authors WHERE normalized_name=?", (norm,)).fetchone()
                if author_row:
                    aid = author_row[0]
                    cursor.execute("INSERT OR IGNORE INTO paper_authors (paper_id, author_id, position) VALUES (?,?,?)", (pid, aid, pos))

                # Institution linking
                for inst_obj in authorship.get("institutions", []):
                    inst_ror = (inst_obj.get("ror") or "").replace("https://ror.org/", "").lower()
                    inst_name = (inst_obj.get("display_name") or "").lower()
                    
                    matched_slug = inst_by_ror.get(inst_ror) or inst_by_name.get(inst_name)
                    if matched_slug:
                        cursor.execute("INSERT OR IGNORE INTO paper_institutions (paper_id, institution_slug) VALUES (?,?)", (pid, matched_slug))
                        new_paper_inst_inserted += 1

            # Keywords / Concepts
            concepts = work.get("concepts", []) or []
            for concept in concepts:
                kw = concept.get("display_name")
                if not kw or not kw.strip():
                    continue
                kw = kw.strip()
                cursor.execute("INSERT OR IGNORE INTO keywords (keyword) VALUES (?)", (kw,))
                kw_row = cursor.execute("SELECT id FROM keywords WHERE keyword=?", (kw,)).fetchone()
                if kw_row:
                    cursor.execute("INSERT OR IGNORE INTO paper_keywords (paper_id, keyword_id) VALUES (?,?)", (pid, kw_row[0]))

            if (idx + 1) % 2000 == 0:
                print(f"  Processed {idx + 1}/{len(data)} works...")

        conn.commit()
        print(f"\n[SUCCESS] Successfully committed {new_papers_inserted} new papers!")
        print(f"  New paper-institution links: {new_paper_inst_inserted}")
    except Exception as e:
        conn.rollback()
        print(f"[ERROR] Failed during ingestion: {e}")
        raise
    finally:
        total_now = cursor.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
        fts_now = cursor.execute("SELECT COUNT(*) FROM papers_fts").fetchone()[0]
        print(f"Final papers count in DB: {total_now}")
        print(f"Final papers_fts count in DB: {fts_now}")
        conn.close()

if __name__ == "__main__":
    import sys
    dry = "--dry-run" in sys.argv
    run_ingest(dry_run=dry)
