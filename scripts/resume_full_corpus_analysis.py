"""
scripts/resume_full_corpus_analysis.py
======================================
Resumes and executes 100% full corpus AI analysis across all remaining unanalyzed papers in ScholarInsyt.
Powered by AgentRouter (deepseek-v4-flash) with high concurrency (35 parallel workers).

Features:
- Pre-indexes abstracts/metadata from all processed institute and topic JSON datasets.
- Queries all unanalyzed papers in database/bau_research.db.
- High-concurrency worker pool for LLM intelligence extraction.
- Single-thread serialized SQLite write buffer to prevent lock contention while WAL mode is active.
- Real-time progress logging with ETA, completion percentage, and atomic commits.
"""

import sys
import os
import json
import time
import sqlite3
import logging
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import queue
import threading

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.gemini_client import GeminiClient
from engine.prompt_builder import build_prompt
from engine.parser import parse_response, ParseError

DB_PATH = ROOT / "database" / "bau_research.db"
PROGRESS_FILE = ROOT / "data" / "intelligence" / "corpus_analysis_progress.json"
CONCURRENCY = 35
BATCH_COMMIT_SIZE = 20

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("CorpusAnalysis")


def build_metadata_lookup():
    """Load metadata (abstract, authors, keywords) from all processed datasets."""
    logger.info("Building metadata lookup index from processed datasets...")
    lookup = {}
    json_paths = list(Path("data/processed/institutes").glob("*_processed.json")) + \
                 list(Path("data/processed").glob("*_processed.json"))

    for jp in json_paths:
        try:
            with open(jp, "r", encoding="utf-8") as f:
                data = json.load(f)
                for p in data:
                    pid = p.get("id")
                    if pid and pid not in lookup:
                        lookup[pid] = {
                            "abstract": p.get("abstract") or "",
                            "keywords": p.get("keywords") or [],
                            "authors": p.get("authors") or []
                        }
        except Exception:
            pass
            
    logger.info("Indexed %d papers from processed files.", len(lookup))
    return lookup


def main():
    import argparse
    parser = argparse.ArgumentParser(description="ScholarInsyt High-Concurrency Corpus Analysis")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of papers to analyze")
    parser.add_argument("--concurrency", type=int, default=CONCURRENCY, help="Number of worker threads")
    args = parser.parse_args()

    active_concurrency = args.concurrency

    if not DB_PATH.exists():
        logger.error("Database not found at %s", DB_PATH)
        sys.exit(1)

    logger.info("=" * 70)
    logger.info("SCHOLARINSYT HIGH-CONCURRENCY CORPUS ANALYSIS ENGINE")
    logger.info("Engine: AgentRouter (deepseek-v4-flash)")
    logger.info("Concurrency: %d workers", active_concurrency)
    logger.info("Database: %s", DB_PATH)
    logger.info("=" * 70)

    # 1. Inspect unanalyzed papers
    conn = sqlite3.connect(str(DB_PATH), timeout=60)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    total_papers = c.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    total_remaining_in_db = c.execute("""
        SELECT COUNT(*) FROM papers 
        WHERE summary IS NULL OR summary = '' 
           OR findings IS NULL OR findings = '' OR findings = '[]'
    """).fetchone()[0]
    already_analyzed = total_papers - total_remaining_in_db
    
    sql = """
        SELECT id, title, year, journal FROM papers 
        WHERE summary IS NULL OR summary = '' 
           OR findings IS NULL OR findings = '' OR findings = '[]'
        ORDER BY citations DESC, year DESC
    """
    if args.limit:
        sql += f" LIMIT {args.limit}"
    unanalyzed_rows = c.execute(sql).fetchall()
    conn.close()

    total_batch = len(unanalyzed_rows)
    logger.info("Total papers in database: %d", total_papers)
    logger.info("Already analyzed in database: %d (%.1f%%)", already_analyzed, (already_analyzed / total_papers * 100) if total_papers else 0)
    logger.info("Total papers left to analyze in database: %d", total_remaining_in_db)
    logger.info("Target papers queued for this execution: %d", total_batch)

    if total_batch == 0:
        logger.info("All targets are 100% analyzed! Nothing left to process.")
        return

    # 2. Build metadata lookup
    metadata_lookup = build_metadata_lookup()

    # 3. Setup queues and locks for safe DB persistence
    write_queue = queue.Queue(maxsize=500)
    stop_event = threading.Event()
    client = GeminiClient()

    stats = {
        "processed": 0,
        "success": 0,
        "errors": 0,
        "total_opps": 0,
        "start_time": time.time()
    }

    def db_writer_thread():
        """Dedicated writer thread ensuring zero SQLite lock contention."""
        db = sqlite3.connect(str(DB_PATH), timeout=60)
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=NORMAL")
        db.execute("PRAGMA busy_timeout=60000")

        batch = []
        last_commit = time.time()

        while not stop_event.is_set() or not write_queue.empty():
            try:
                item = write_queue.get(timeout=1.0)
                batch.append(item)
            except queue.Empty:
                item = None

            # Commit condition: reached batch size or timeout
            if batch and (len(batch) >= BATCH_COMMIT_SIZE or (time.time() - last_commit > 3.0)):
                try:
                    for pid, analysis in batch:
                        findings_json = json.dumps(analysis.get("findings", []), ensure_ascii=False)
                        gaps_json = json.dumps(analysis.get("research_gaps", []), ensure_ascii=False)
                        
                        db.execute("""
                            UPDATE papers 
                            SET summary=?, methodology=?, findings=?, research_gaps=?, 
                                research_to_product_pathway=?, bangladesh_context=?, processed_at=?
                            WHERE id=?
                        """, (
                            analysis.get("summary", ""),
                            analysis.get("methodology", ""),
                            findings_json,
                            gaps_json,
                            analysis.get("research_to_product_pathway", ""),
                            analysis.get("bangladesh_context", ""),
                            datetime.now(timezone.utc).isoformat(),
                            pid
                        ))

                        # Commercialization opps
                        opps = analysis.get("commercialization_opportunities", [])
                        if isinstance(opps, list):
                            for opp in opps:
                                cur = db.execute("""
                                    INSERT INTO commercialization_opps 
                                    (type, idea, target_customers, revenue_model, tech_stack, feasibility, impact)
                                    VALUES (?, ?, ?, ?, ?, ?, ?)
                                """, (
                                    opp.get("type", "Technology"),
                                    opp.get("idea", ""),
                                    opp.get("target_customers", ""),
                                    opp.get("revenue_model", ""),
                                    opp.get("tech_stack_needed") or opp.get("tech_stack", ""),
                                    opp.get("feasibility", "Medium"),
                                    opp.get("impact", "Medium")
                                ))
                                opp_id = cur.lastrowid
                                if opp_id:
                                    db.execute("INSERT OR IGNORE INTO commercialization_opp_papers (opp_id, paper_id) VALUES (?, ?)", (opp_id, pid))

                        # Funding opportunities
                        funds = analysis.get("funding_opportunities", [])
                        if isinstance(funds, list):
                            for fund in funds:
                                if str(fund).strip():
                                    db.execute("INSERT OR IGNORE INTO funding_opportunities (paper_id, funder_name) VALUES (?, ?)", (pid, str(fund).strip()))

                        # Customer segments
                        segs = analysis.get("customer_segments", [])
                        if isinstance(segs, list):
                            for seg in segs:
                                if str(seg).strip():
                                    db.execute("INSERT OR IGNORE INTO customer_segments (paper_id, description) VALUES (?, ?)", (pid, str(seg).strip()))

                        # Statistical methods
                        stat_dict = analysis.get("statistical_analysis", {})
                        if isinstance(stat_dict, dict):
                            for cat, items in stat_dict.items():
                                if isinstance(items, list):
                                    for m in items:
                                        if str(m).strip():
                                            db.execute("INSERT INTO statistical_methods (paper_id, category, method_name) VALUES (?, ?, ?)", (pid, cat, str(m).strip()))

                    db.commit()
                    batch.clear()
                    last_commit = time.time()
                except Exception as ex:
                    logger.error("DB Writer commit error: %s", ex)
                    db.rollback()

        # Final flush
        if batch:
            try:
                for pid, analysis in batch:
                    findings_json = json.dumps(analysis.get("findings", []), ensure_ascii=False)
                    gaps_json = json.dumps(analysis.get("research_gaps", []), ensure_ascii=False)
                    db.execute("""
                        UPDATE papers 
                        SET summary=?, methodology=?, findings=?, research_gaps=?, 
                            research_to_product_pathway=?, bangladesh_context=?, processed_at=?
                        WHERE id=?
                    """, (
                        analysis.get("summary", ""),
                        analysis.get("methodology", ""),
                        findings_json,
                        gaps_json,
                        analysis.get("research_to_product_pathway", ""),
                        analysis.get("bangladesh_context", ""),
                        datetime.now(timezone.utc).isoformat(),
                        pid
                    ))
                db.commit()
            except Exception as ex:
                logger.error("Final DB Writer commit error: %s", ex)
            batch.clear()

        db.close()
        logger.info("DB Writer thread terminated cleanly.")

    # Start writer thread
    writer_t = threading.Thread(target=db_writer_thread, daemon=True)
    writer_t.start()

    def analyze_paper_task(row):
        pid = row["id"]
        title = row["title"] or "Untitled"
        year = row["year"]
        journal = row["journal"] or ""

        meta = metadata_lookup.get(pid, {})
        paper_dict = {
            "id": pid,
            "title": title,
            "year": year,
            "journal": journal,
            "abstract": meta.get("abstract", ""),
            "keywords": meta.get("keywords", []),
            "authors": meta.get("authors", [])
        }

        sys_prompt, user_prompt = build_prompt(paper_dict)
        raw = client.analyze(sys_prompt, user_prompt, response_format="application/json")
        parsed = parse_response(raw)
        return pid, parsed

    logger.info("Starting thread pool execution on %d papers...", total_batch)

    with ThreadPoolExecutor(max_workers=active_concurrency) as executor:
        future_map = {executor.submit(analyze_paper_task, row): row for row in unanalyzed_rows}

        for future in as_completed(future_map):
            row = future_map[future]
            pid = row["id"]
            stats["processed"] += 1
            idx = stats["processed"]

            try:
                paper_id, analysis = future.result()
                stats["success"] += 1
                opps = analysis.get("commercialization_opportunities", [])
                stats["total_opps"] += len(opps)

                write_queue.put((paper_id, analysis))

            except Exception as e:
                stats["errors"] += 1
                logger.warning("[%d/%d] Analysis failed for %s: %s", idx, total_batch, pid, e)

            if idx % 10 == 0 or idx == total_batch:
                elapsed = time.time() - stats["start_time"]
                speed = stats["processed"] / elapsed if elapsed > 0 else 0
                remaining = total_batch - stats["processed"]
                eta_sec = remaining / speed if speed > 0 else 0
                pct = (stats["processed"] / total_batch) * 100
                logger.info(
                    "[%d/%d | %.1f%%] Speed: %.2f papers/s | Success: %d | Errors: %d | Total Opps: %d | ETA: %.1f min",
                    idx, total_batch, pct, speed, stats["success"], stats["errors"], stats["total_opps"], eta_sec / 60
                )

    # Signal stop to writer thread
    stop_event.set()
    writer_t.join(timeout=30)

    total_time = time.time() - stats["start_time"]
    logger.info("=" * 70)
    logger.info("CORPUS ANALYSIS COMPLETE")
    logger.info("Processed: %d / %d papers in %.1f minutes", stats["processed"], total_batch, total_time / 60)
    logger.info("Successful: %d | Errors: %d", stats["success"], stats["errors"])
    logger.info("Total Commercial Opportunities Created: %d", stats["total_opps"])
    logger.info("=" * 70)


if __name__ == "__main__":
    main()
