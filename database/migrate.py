"""
database/migrate.py
===================
Ingests all intelligence JSON files into SQLite.
Run once after AI analysis is complete (or anytime to add new data).

Usage:
    python database/migrate.py
    python database/migrate.py --reset    # drop and recreate
"""

import json
import re
import sqlite3
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INTEL_DIR = ROOT / "data" / "intelligence"
PROCESSED_DIR = ROOT / "data" / "processed"
DB_PATH = ROOT / "database" / "bau_research.db"
SCHEMA_PATH = ROOT / "database" / "schema.sql"

# Load topics registry
import sys
sys.path.insert(0, str(ROOT))
from engine.topics import TOPICS
from engine.institutions import INSTITUTIONS


def normalize_name(name: str) -> str:
    return re.sub(r"\s+", " ", name.strip().lower())


def strip_html(text: str) -> str:
    """Strip HTML tags and decode common HTML entities from text."""
    if not text:
        return text
    clean = re.sub(r'<[^>]+>', '', text)
    clean = clean.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    clean = clean.replace('&quot;', '"').replace('&#39;', "'").replace('&nbsp;', ' ')
    return re.sub(r'\s+', ' ', clean).strip()


def compute_h_index(citations: list[int]) -> int:
    s = sorted(citations, reverse=True)
    for i, c in enumerate(s, 1):
        if c < i:
            return i - 1
    return len(s)


def load_json(path: Path):
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return []


def main(reset=False, topic_slug=None):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    if reset and DB_PATH.exists():
        DB_PATH.unlink()
        print("[reset] Deleted existing database.")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA foreign_keys = ON")

    # Apply schema
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema)
    conn.commit()
    print(f"[schema] Applied schema from {SCHEMA_PATH.name}")

    # ── 1. Insert topics ─────────────────────────────────────────────
    for t in TOPICS:
        conn.execute("""
            INSERT INTO topics (slug, name, topic_id, group_code, expected_count)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(slug) DO UPDATE SET 
                name=excluded.name, 
                topic_id=excluded.topic_id, 
                group_code=excluded.group_code, 
                expected_count=excluded.expected_count
        """, (t["slug"], t["name"], t.get("topic_id"), t.get("group"), t.get("expected_count", 0)))
    conn.commit()
    print(f"[topics] Inserted {len(TOPICS)} topics.")

    # ── 1.5. Insert institutions ──────────────────────────────────────
    for inst in INSTITUTIONS:
        conn.execute("""
            INSERT INTO institutions (slug, name, ror, query, type)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(slug) DO UPDATE SET 
                name=excluded.name, 
                ror=excluded.ror, 
                query=excluded.query, 
                type=excluded.type
        """, (inst["slug"], inst["name"], inst.get("ror"), inst.get("query"), inst["type"]))
    conn.commit()
    print(f"[institutions] Inserted {len(INSTITUTIONS)} institutions.")

    # ── 1.8. Process base data from processed/ ───────────────────────
    PROC_DIR = Path("data/processed")
    valid_slugs = set(row[0] for row in conn.execute("SELECT slug FROM topics").fetchall())
    
    if topic_slug:
        from engine.config import get_paths
        try:
            proc_path = get_paths(topic_slug)["input"]
            base_files = [proc_path] if proc_path.exists() else []
        except Exception:
            base_files = sorted(PROC_DIR.glob(f"{topic_slug}_processed.json"))
    else:
        base_files = sorted(PROC_DIR.glob("*_processed.json"))
        inst_proc_dir = PROC_DIR / "institutes"
        if inst_proc_dir.exists():
            base_files.extend(sorted(inst_proc_dir.glob("*_processed.json")))

    print(f"\n[base] Ingesting {len(base_files)} base processed files...")
    inst_slug_set = set(i["slug"] for i in INSTITUTIONS)
    for proc_file in base_files:
        slug = proc_file.stem.replace("_processed", "")
        if slug == "fish":
            slug = "fish_biology"
        topic_slug_ref = slug if slug in valid_slugs else None
        
        # Determine if it's an institute file based on its parent directory
        is_inst_file = "institutes" in proc_file.parts
        inst_slug = slug if (is_inst_file and slug in inst_slug_set) else None

        papers = load_json(proc_file)
        if not papers: continue
        for paper in papers:
            pid = paper.get("id", "")
            if not pid: continue
            
            # Insert paper
            conn.execute("""
                INSERT OR IGNORE INTO papers
                  (id, title, year, journal, doi, citations, topic_slug,
                   work_type, is_peer_reviewed, open_access_status)
                VALUES (?,?,?,?,?,?,?,?,?,?)
            """, (
                pid,
                strip_html(paper.get("title") or ""),
                paper.get("year"),
                paper.get("journal") or "",
                paper.get("doi", ""),
                paper.get("citations") or 0,
                topic_slug_ref,
                paper.get("work_type"),
                paper.get("is_peer_reviewed", 0),
                paper.get("open_access_status"),
            ))
            
            # Institutions
            if inst_slug:
                conn.execute("INSERT OR IGNORE INTO paper_institutions (paper_id, institution_slug) VALUES (?,?)", (pid, inst_slug))
            else:
                conn.execute("INSERT OR IGNORE INTO paper_institutions (paper_id, institution_slug) VALUES (?, 'bau')", (pid,))
                
            # Authors
            for pos, author_name in enumerate(paper.get("authors", [])):
                if not author_name or not author_name.strip(): continue
                norm = normalize_name(author_name)
                conn.execute("INSERT OR IGNORE INTO authors (name, normalized_name) VALUES (?,?)", (author_name.strip(), norm))
                row = conn.execute("SELECT id FROM authors WHERE normalized_name=?", (norm,)).fetchone()
                if row:
                    conn.execute("INSERT OR IGNORE INTO paper_authors (paper_id, author_id, position) VALUES (?,?,?)", (pid, row[0], pos))
                    
            # Keywords
            for kw in paper.get("keywords", []):
                if not kw or not kw.strip(): continue
                kw = kw.strip()
                conn.execute("INSERT OR IGNORE INTO keywords (keyword) VALUES (?)", (kw,))
                row = conn.execute("SELECT id FROM keywords WHERE keyword=?", (kw,)).fetchone()
                if row:
                    conn.execute("INSERT OR IGNORE INTO paper_keywords (paper_id, keyword_id) VALUES (?,?)", (pid, row[0]))
        conn.commit()

    # ── 2. Process each intelligence file ────────────────────────────
    # Get set of valid topic slugs
    valid_slugs = set(row[0] for row in conn.execute("SELECT slug FROM topics").fetchall())

    if topic_slug:
        # Handle legacy or standard output paths
        from engine.config import get_paths
        try:
            intel_path = get_paths(topic_slug)["output"]
            intel_files = [intel_path] if intel_path.exists() else []
        except Exception:
            intel_files = sorted(INTEL_DIR.glob(f"{topic_slug}_intelligence.json"))
    else:
        intel_files = sorted(INTEL_DIR.glob("*_intelligence.json"))
    total_papers = 0

    # Track author citations for h-index
    author_citations: dict[int, list[int]] = {}
    author_topics: dict[int, set[str]] = {}
    author_years: dict[int, list[int]] = {}

    for intel_file in intel_files:
        slug = intel_file.stem.replace("_intelligence", "")
        if slug == "fish":
            slug = "fish_biology"
        topic_slug_ref = slug if slug in valid_slugs else None
        papers = load_json(intel_file)
        if not papers:
            continue

        topic_citations = []
        topic_gaps = 0
        topic_biz = 0
        topic_saas = 0
        years = []

        for paper in papers:
            pid = paper.get("id", "")
            if not pid:
                continue

            citations = paper.get("citations") or 0
            year = paper.get("year")
            if year:
                years.append(year)

            findings_json = json.dumps(paper.get("findings", []), ensure_ascii=False)
            gaps_json = json.dumps(paper.get("research_gaps", []), ensure_ascii=False)
            topic_gaps += len(paper.get("research_gaps", []))

            # Insert paper (in-place upsert keyed on id so rowid stays stable
            # — required for the papers_fts content_rowid mapping / triggers)
            conn.execute("""
                INSERT INTO papers
                  (id, title, year, journal, doi, citations, topic_slug,
                   summary, methodology, findings, research_gaps,
                   research_to_product_pathway, bangladesh_context, processed_at,
                   work_type, is_peer_reviewed, open_access_status)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET
                  title=excluded.title,
                  year=excluded.year,
                  journal=excluded.journal,
                  doi=excluded.doi,
                  citations=excluded.citations,
                  topic_slug=excluded.topic_slug,
                  summary=excluded.summary,
                  methodology=excluded.methodology,
                  findings=excluded.findings,
                  research_gaps=excluded.research_gaps,
                  research_to_product_pathway=excluded.research_to_product_pathway,
                  bangladesh_context=excluded.bangladesh_context,
                  processed_at=excluded.processed_at,
                  work_type=excluded.work_type,
                  is_peer_reviewed=excluded.is_peer_reviewed,
                  open_access_status=excluded.open_access_status
            """, (
                pid,
                strip_html(paper.get("title") or ""),
                year,
                paper.get("journal") or "",
                paper.get("doi", ""),
                citations,
                topic_slug_ref,
                paper.get("summary", ""),
                paper.get("methodology", ""),
                findings_json,
                gaps_json,
                paper.get("research_to_product_pathway", ""),
                paper.get("bangladesh_context", ""),
                paper.get("processed_at", ""),
                paper.get("work_type"),
                paper.get("is_peer_reviewed", 0),
                paper.get("open_access_status"),
            ))

            topic_citations.append(citations)

            # Associate with bau institution
            conn.execute("""
                INSERT OR IGNORE INTO paper_institutions (paper_id, institution_slug)
                VALUES (?, 'bau')
            """, (pid,))

            # Clear existing relations to prevent duplicates on rerun
            conn.execute("DELETE FROM paper_authors WHERE paper_id = ?", (pid,))
            conn.execute("DELETE FROM paper_keywords WHERE paper_id = ?", (pid,))
            conn.execute("DELETE FROM commercialization_opps WHERE paper_id = ?", (pid,))
            conn.execute("DELETE FROM business_ideas WHERE paper_id = ?", (pid,))
            conn.execute("DELETE FROM funding_opportunities WHERE paper_id = ?", (pid,))
            conn.execute("DELETE FROM customer_segments WHERE paper_id = ?", (pid,))
            conn.execute("DELETE FROM statistical_methods WHERE paper_id = ?", (pid,))

            # Authors
            for pos, author_name in enumerate(paper.get("authors", [])):
                if not author_name or not author_name.strip():
                    continue
                norm = normalize_name(author_name)
                conn.execute(
                    "INSERT OR IGNORE INTO authors (name, normalized_name) VALUES (?,?)",
                    (author_name.strip(), norm)
                )
                row = conn.execute(
                    "SELECT id FROM authors WHERE normalized_name=?", (norm,)
                ).fetchone()
                if row:
                    aid = row[0]
                    conn.execute(
                        "INSERT OR IGNORE INTO paper_authors (paper_id, author_id, position) VALUES (?,?,?)",
                        (pid, aid, pos)
                    )
                    author_citations.setdefault(aid, []).append(citations)
                    author_topics.setdefault(aid, set()).add(slug)
                    if year:
                        author_years.setdefault(aid, []).append(year)

            # Keywords
            for kw in paper.get("keywords", []):
                if not kw or not kw.strip():
                    continue
                kw = kw.strip()
                conn.execute("INSERT OR IGNORE INTO keywords (keyword) VALUES (?)", (kw,))
                row = conn.execute("SELECT id FROM keywords WHERE keyword=?", (kw,)).fetchone()
                if row:
                    conn.execute(
                        "INSERT OR IGNORE INTO paper_keywords (paper_id, keyword_id) VALUES (?,?)",
                        (pid, row[0])
                    )

            # Commercialization opportunities
            for opp in paper.get("commercialization_opportunities", []):
                conn.execute("""
                    INSERT INTO commercialization_opps
                      (paper_id, type, idea, target_customers, revenue_model, tech_stack, feasibility, impact)
                    VALUES (?,?,?,?,?,?,?,?)
                """, (
                    pid,
                    opp.get("type", ""),
                    opp.get("idea", ""),
                    opp.get("target_customers", ""),
                    opp.get("revenue_model", ""),
                    opp.get("tech_stack_needed", ""),
                    opp.get("feasibility", ""),
                    opp.get("impact", ""),
                ))
                topic_biz += 1

            # SaaS ideas
            for idea in paper.get("saas_ideas", []):
                conn.execute(
                    "INSERT INTO business_ideas (paper_id, idea_text, is_saas) VALUES (?,?,1)",
                    (pid, idea)
                )
                topic_saas += 1

            # Business ideas (non-saas)
            for idea in paper.get("business_ideas", []):
                conn.execute(
                    "INSERT OR IGNORE INTO business_ideas (paper_id, idea_text, is_saas) VALUES (?,?,0)",
                    (pid, idea)
                )

            # Funding
            for funder in paper.get("funding_opportunities", []):
                if isinstance(funder, str):
                    conn.execute(
                        "INSERT INTO funding_opportunities (paper_id, funder_name, description) VALUES (?,?,?)",
                        (pid, funder, funder)
                    )

            # Customer segments
            for seg in paper.get("customer_segments", []):
                conn.execute(
                    "INSERT INTO customer_segments (paper_id, description) VALUES (?,?)",
                    (pid, seg)
                )

            # Statistical methods
            stat = paper.get("statistical_analysis", {})
            for cat, methods in [
                ("method", stat.get("methods", [])),
                ("software", stat.get("software_tools", [])),
                ("r_package", stat.get("r_packages", [])),
                ("python_lib", stat.get("python_libraries", [])),
                ("ai_ml", stat.get("ai_ml_techniques", [])),
                ("gis", stat.get("gis_remote_sensing", [])),
                ("other", stat.get("other_tech", [])),
            ]:
                for m in methods:
                    if m and isinstance(m, str):
                        conn.execute(
                            "INSERT INTO statistical_methods (paper_id, category, method_name) VALUES (?,?,?)",
                            (pid, cat, m.strip())
                        )

            total_papers += 1

        # Topic stats
        if topic_citations and topic_slug_ref:
            conn.execute("""
                INSERT OR REPLACE INTO topic_stats
                  (topic_slug, total_papers, total_citations, avg_citations,
                   year_min, year_max, gap_count, biz_idea_count, saas_idea_count)
                VALUES (?,?,?,?,?,?,?,?,?)
            """, (
                topic_slug_ref,
                len(topic_citations),
                sum(topic_citations),
                round(sum(topic_citations) / len(topic_citations), 2) if topic_citations else 0,
                min(years) if years else None,
                max(years) if years else None,
                topic_gaps,
                topic_biz,
                topic_saas,
            ))

        conn.commit()
        print(f"  [{slug}] {len(papers)} papers")

    # ── 2.5. Process each institute intelligence file ─────────────────
    inst_intel_dir = INTEL_DIR / "institutes"
    if not topic_slug and inst_intel_dir.exists():
        inst_intel_files = sorted(inst_intel_dir.glob("*_intelligence.json"))
        for inst_file in inst_intel_files:
            inst_slug = inst_file.stem.replace("_intelligence", "")
            # Verify this is a registered institution
            valid_inst_slugs = {inst["slug"] for inst in INSTITUTIONS}
            if inst_slug not in valid_inst_slugs:
                print(f"  [skip] Unknown institution file: {inst_file.name}")
                continue
            
            papers = load_json(inst_file)
            if not papers:
                continue
                
            print(f"  [institute: {inst_slug}] Ingesting {len(papers)} papers...")
            for paper in papers:
                pid = paper.get("id", "")
                if not pid:
                    continue
                    
                citations = paper.get("citations") or 0
                year = paper.get("year")
                
                findings_json = json.dumps(paper.get("findings", []), ensure_ascii=False)
                gaps_json = json.dumps(paper.get("research_gaps", []), ensure_ascii=False)
                
                # Check if topic_slug is in valid_slugs
                paper_topic = paper.get("topic_slug")
                topic_slug_ref = paper_topic if paper_topic in valid_slugs else None
                
                # Insert paper
                conn.execute("""
                    INSERT INTO papers
                      (id, title, year, journal, doi, citations, topic_slug,
                       summary, methodology, findings, research_gaps,
                       research_to_product_pathway, bangladesh_context, processed_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    ON CONFLICT(id) DO UPDATE SET
                      title=excluded.title,
                      year=excluded.year,
                      journal=excluded.journal,
                      doi=excluded.doi,
                      citations=excluded.citations,
                      topic_slug=coalesce(excluded.topic_slug, papers.topic_slug),
                      summary=excluded.summary,
                      methodology=excluded.methodology,
                      findings=excluded.findings,
                      research_gaps=excluded.research_gaps,
                      research_to_product_pathway=excluded.research_to_product_pathway,
                      bangladesh_context=excluded.bangladesh_context,
                      processed_at=excluded.processed_at
                """, (
                    pid,
                    strip_html(paper.get("title") or ""),
                    year,
                    paper.get("journal") or "",
                    paper.get("doi", ""),
                    citations,
                    topic_slug_ref,
                    paper.get("summary", ""),
                    paper.get("methodology", ""),
                    findings_json,
                    gaps_json,
                    paper.get("research_to_product_pathway", ""),
                    paper.get("bangladesh_context", ""),
                    paper.get("processed_at", ""),
                ))
                
                # Clear existing relations to prevent duplicates
                conn.execute("DELETE FROM paper_authors WHERE paper_id = ?", (pid,))
                conn.execute("DELETE FROM paper_keywords WHERE paper_id = ?", (pid,))
                conn.execute("DELETE FROM commercialization_opps WHERE paper_id = ?", (pid,))
                conn.execute("DELETE FROM business_ideas WHERE paper_id = ?", (pid,))
                conn.execute("DELETE FROM funding_opportunities WHERE paper_id = ?", (pid,))
                conn.execute("DELETE FROM customer_segments WHERE paper_id = ?", (pid,))
                conn.execute("DELETE FROM statistical_methods WHERE paper_id = ?", (pid,))
                
                # Associate with institute
                conn.execute("""
                    INSERT OR IGNORE INTO paper_institutions (paper_id, institution_slug)
                    VALUES (?, ?)
                """, (pid, inst_slug))
                
                # Authors
                for pos, author_name in enumerate(paper.get("authors", [])):
                    if not author_name or not author_name.strip():
                        continue
                    norm = normalize_name(author_name)
                    conn.execute(
                        "INSERT OR IGNORE INTO authors (name, normalized_name) VALUES (?,?)",
                        (author_name.strip(), norm)
                    )
                    row = conn.execute(
                        "SELECT id FROM authors WHERE normalized_name=?", (norm,)
                    ).fetchone()
                    if row:
                        aid = row[0]
                        conn.execute(
                            "INSERT OR IGNORE INTO paper_authors (paper_id, author_id, position) VALUES (?,?,?)",
                            (pid, aid, pos)
                        )
                        
                # Keywords
                for kw in paper.get("keywords", []):
                    if not kw or not kw.strip():
                        continue
                    kw = kw.strip()
                    conn.execute("INSERT OR IGNORE INTO keywords (keyword) VALUES (?)", (kw,))
                    row = conn.execute("SELECT id FROM keywords WHERE keyword=?", (kw,)).fetchone()
                    if row:
                        conn.execute(
                            "INSERT OR IGNORE INTO paper_keywords (paper_id, keyword_id) VALUES (?,?)",
                            (pid, row[0])
                        )
                        
                # Commercialization opportunities
                for opp in paper.get("commercialization_opportunities", []):
                    conn.execute("""
                        INSERT INTO commercialization_opps
                          (paper_id, type, idea, target_customers, revenue_model, tech_stack, feasibility, impact)
                        VALUES (?,?,?,?,?,?,?,?)
                    """, (
                        pid,
                        opp.get("type", ""),
                        opp.get("idea", ""),
                        opp.get("target_customers", ""),
                        opp.get("revenue_model", ""),
                        opp.get("tech_stack_needed", ""),
                        opp.get("feasibility", ""),
                        opp.get("impact", ""),
                    ))
                    
                # SaaS ideas
                for idea in paper.get("saas_ideas", []):
                    conn.execute(
                        "INSERT INTO business_ideas (paper_id, idea_text, is_saas) VALUES (?,?,1)",
                        (pid, idea)
                    )
                    
                # Business ideas (non-saas)
                for idea in paper.get("business_ideas", []):
                    conn.execute(
                        "INSERT OR IGNORE INTO business_ideas (paper_id, idea_text, is_saas) VALUES (?,?,0)",
                        (pid, idea)
                    )
                    
                # Funding
                for funder in paper.get("funding_opportunities", []):
                    if isinstance(funder, str):
                        conn.execute(
                            "INSERT INTO funding_opportunities (paper_id, funder_name, description) VALUES (?,?,?)",
                            (pid, funder, funder)
                        )
                        
                # Customer segments
                for seg in paper.get("customer_segments", []):
                    conn.execute(
                        "INSERT INTO customer_segments (paper_id, description) VALUES (?,?)",
                        (pid, seg)
                    )
                    
                # Statistical methods
                stat = paper.get("statistical_analysis", {})
                for cat, methods in [
                    ("method", stat.get("methods", [])),
                    ("software", stat.get("software_tools", [])),
                    ("r_package", stat.get("r_packages", [])),
                    ("python_lib", stat.get("python_libraries", [])),
                    ("ai_ml", stat.get("ai_ml_techniques", [])),
                    ("gis", stat.get("gis_remote_sensing", [])),
                    ("other", stat.get("other_tech", [])),
                ]:
                    for m in methods:
                        if m and isinstance(m, str):
                            conn.execute(
                                "INSERT INTO statistical_methods (paper_id, category, method_name) VALUES (?,?,?)",
                                (pid, cat, m.strip())
                            )
                            
                total_papers += 1
            conn.commit()

    # ── 3. Scholar stats ─────────────────────────────────────────────
    print("\n[scholars] Computing stats from database...")
    db_author_citations = {}
    db_author_topics = {}
    db_author_years = {}

    rows = conn.execute("""
        SELECT pa.author_id, p.citations, p.year, p.topic_slug
        FROM paper_authors pa
        JOIN papers p ON pa.paper_id = p.id
    """).fetchall()

    for row in rows:
        aid = row[0]
        cites = row[1] or 0
        year = row[2]
        topic = row[3]

        db_author_citations.setdefault(aid, []).append(cites)
        if topic:
            db_author_topics.setdefault(aid, set()).add(topic)
        if year:
            db_author_years.setdefault(aid, []).append(year)

    for aid, cites in db_author_citations.items():
        h = compute_h_index(cites)
        years_list = db_author_years.get(aid, [])
        conn.execute("""
            INSERT OR REPLACE INTO scholar_stats
              (author_id, total_papers, total_citations, h_index,
               h_index_5yr, i10_index, first_pub_year, last_pub_year, topic_count,
               commercial_impact_score, velocity_score)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (
            aid,
            len(cites),
            sum(cites),
            h,
            0,  # h_index_5yr (computed separately)
            0,  # i10_index (computed separately)
            min(years_list) if years_list else None,
            max(years_list) if years_list else None,
            len(db_author_topics.get(aid, set())),
            0.0,  # commercial_impact_score (computed separately)
            0.0,  # velocity_score (computed separately)
        ))
    conn.commit()

    # ── 4. FTS index ─────────────────────────────────────────────────
    # With the sync triggers in schema.sql, papers_fts stays consistent
    # incrementally. A full O(corpus) rebuild is only needed when we wiped
    # and recreated the DB (--reset).
    if reset:
        print("[fts] Full rebuild (reset)...")
        conn.execute("INSERT INTO papers_fts(papers_fts) VALUES('rebuild')")
        conn.commit()

    if not topic_slug:
        # ── 5. Rebuild and verify paper-institution links ─────────────────
        print("\n[paper-institutions] Rebuilding and verifying all paper-institution links...")
        
        inst_slugs = {row[0] for row in conn.execute("SELECT slug FROM institutions").fetchall()}
        paper_to_insts = {}

        def process_dir(directory):
            if not directory.exists():
                return
            for f in directory.glob("*.json"):
                slug = f.stem.replace("_processed", "").replace("_intelligence", "")
                if slug not in inst_slugs:
                    continue
                try:
                    with open(f, "r", encoding="utf-8") as file:
                        data = json.load(file)
                        if not data:
                            continue
                        for paper in data:
                            pid = paper.get("id")
                            if pid:
                                if pid not in paper_to_insts:
                                    paper_to_insts[pid] = set()
                                paper_to_insts[pid].add(slug)
                except Exception:
                    pass

        # Process institute directory files
        process_dir(PROCESSED_DIR / "institutes")
        process_dir(INTEL_DIR / "institutes")

        # Find all papers in DB
        all_papers = {row[0] for row in conn.execute("SELECT id FROM papers").fetchall()}
        inserts = set()

        # 1. Insert non-BAU mappings
        for pid, slugs in paper_to_insts.items():
            if pid in all_papers:
                for slug in slugs:
                    inserts.add((pid, slug))

        # 2. Assign BAU to papers from base/topic processed files
        for f in PROCESSED_DIR.glob("*_processed.json"):
            if f.is_file():
                try:
                    with open(f, "r", encoding="utf-8") as file:
                        data = json.load(file)
                        if not data:
                            continue
                        for paper in data:
                            pid = paper.get("id")
                            if pid and pid in all_papers:
                                inserts.add((pid, "bau"))
                except Exception:
                    pass

        # 3. Assign BAU to any paper in DB that doesn't have an institution link (fallback)
        papers_with_insts = {x[0] for x in inserts}
        for pid in all_papers:
            if pid not in papers_with_insts:
                inserts.add((pid, "bau"))

        # Execute inserts atomically
        conn.execute("DELETE FROM paper_institutions")
        conn.executemany("INSERT INTO paper_institutions (paper_id, institution_slug) VALUES (?, ?)", list(inserts))
        conn.commit()

        print("   Verification of links in database:")
        for row in conn.execute("SELECT institution_slug, COUNT(*) FROM paper_institutions GROUP BY institution_slug").fetchall():
            print(f"     {row[0]}: {row[1]}")
    else:
        print("\n[paper-institutions] Skipping full paper-institution link verification for single topic migration.")

    conn.close()
    print(f"\nMigration complete. {total_papers} papers in {DB_PATH}")
    print(f"   Database size: {DB_PATH.stat().st_size / 1024 / 1024:.1f} MB")



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    main(reset=args.reset)
