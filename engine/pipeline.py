"""
engine/pipeline.py
==================
Orchestrates the full Research-to-Commercialization analysis run.

Features:
- Resume: skips already-processed papers using a log file
- Batch save: persists results every BATCH_SIZE papers
- Error isolation: a failed paper is logged and skipped
- Rate limiting: sleeps REQUEST_DELAY_SECONDS between API calls
"""

import json
import time
import logging
from datetime import datetime, timezone
from pathlib import Path

from engine.config import (
    INPUT_FILE,
    OUTPUT_FILE,
    LOG_FILE,
    BATCH_SIZE,
    REQUEST_DELAY_SECONDS,
    get_paths,
)
from engine.prompt_builder import build_prompt
from engine.gemini_client import GeminiClient
from engine.parser import parse_response, ParseError

logger = logging.getLogger(__name__)


# -----------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------

def _load_json(path: Path, default):
    """Load JSON from path, or return default if file doesn't exist."""
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def _save_json(data, path: Path):
    """Atomically-ish save data as formatted JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _load_progress(log_file) -> set:
    """Return set of paper IDs already processed (from log file)."""
    log = _load_json(log_file, {"processed_ids": []})
    return set(log.get("processed_ids", []))


def _save_progress(processed_ids: set, log_file):
    """Persist progress log."""
    _save_json({"processed_ids": sorted(processed_ids)}, log_file)


def _make_error_stub() -> dict:
    """Return a blank analysis record for a paper that failed to parse."""
    return {
        "summary": "",
        "methodology": "",
        "statistical_analysis": {
            "methods": [],
            "software_tools": [],
            "r_packages": [],
            "python_libraries": [],
            "ai_ml_techniques": [],
            "gis_remote_sensing": [],
            "other_tech": [],
        },
        "findings": [],
        "research_gaps": [],
        "commercialization_opportunities": [],
        "customer_segments": [],
        "funding_opportunities": [],
        "research_to_product_pathway": "",
        "bangladesh_context": "",
        "business_ideas": [],
        "saas_ideas": [],
    }


# -----------------------------------------------------------------------
# Main pipeline function
# -----------------------------------------------------------------------

def run(limit: int | None = None, reset: bool = False, topic_slug: str | None = None, concurrency: int = 10):
    """
    Run the Research-to-Commercialization analysis pipeline.

    Args:
        limit:       If set, only process this many papers (useful for testing).
        reset:       If True, ignore progress log and reprocess everything.
        topic_slug:  If set, process this topic. Otherwise process legacy fish.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(message)s",
        datefmt="%H:%M:%S",
    )

    # ------------------------------------------------------------------
    # Resolve file paths
    # ------------------------------------------------------------------
    if topic_slug:
        paths = get_paths(topic_slug)
        input_file  = paths["input"]
        output_file = paths["output"]
        log_file    = paths["log"]
    else:
        input_file  = INPUT_FILE
        output_file = OUTPUT_FILE
        log_file    = LOG_FILE

    # ------------------------------------------------------------------
    # Load inputs
    # ------------------------------------------------------------------
    label = topic_slug or "fish_biology"
    logger.info("[%s] Loading papers from %s", label, input_file)
    papers = _load_json(input_file, [])
    if not papers:
        logger.error("[%s] No papers found in %s", label, input_file)
        return

    logger.info("[%s] Total papers in dataset: %d", label, len(papers))

    # ------------------------------------------------------------------
    # Resume state
    # ------------------------------------------------------------------
    processed_ids: set = set() if reset else _load_progress(log_file)
    results: list = [] if reset else _load_json(output_file, [])

    if processed_ids:
        logger.info("Resuming — %d papers already processed, skipping them.", len(processed_ids))

    # ------------------------------------------------------------------
    # Filter to-do list
    # ------------------------------------------------------------------
    todo = [p for p in papers if p.get("id") not in processed_ids]
    if limit:
        todo = todo[:limit]

    logger.info("Papers to process this run: %d", len(todo))

    if not todo:
        logger.info("Nothing to do. All papers are already processed.")
        return

    # ------------------------------------------------------------------
    # Run
    # ------------------------------------------------------------------
    import threading
    from concurrent.futures import ThreadPoolExecutor, as_completed

    client = GeminiClient()
    batch_counter = 0
    success_count = 0
    error_count   = 0

    save_lock = threading.Lock()

    def analyze_paper(i, paper):
        paper_id = paper.get("id", f"unknown_{i}")
        title    = (paper.get("title") or "Untitled")[:80]

        logger.info("[%d/%d] Analyzing: %s", i, len(todo), title)

        try:
            system_prompt, user_prompt = build_prompt(paper)
            raw_text = client.analyze(system_prompt, user_prompt)
            analysis = parse_response(raw_text)
            
            logger.info("  [OK] Done — %d commercialization opportunities found", len(analysis.get("commercialization_opportunities", [])))
            return paper_id, analysis, None

        except ParseError as exc:
            logger.warning("  [FAIL] Parse error for paper %s: %s", paper_id, exc)
            analysis = _make_error_stub()
            analysis["error"] = str(exc)
            return paper_id, analysis, "parse_error"

        except RuntimeError as exc:
            logger.error("  [FAIL] API error for paper %s: %s", paper_id, exc)
            return paper_id, None, "api_error"

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = {
            executor.submit(analyze_paper, i, paper): paper 
            for i, paper in enumerate(todo, start=1)
        }

        for future in as_completed(futures):
            paper = futures[future]
            try:
                paper_id, analysis, err_type = future.result()
                
                if err_type == "api_error":
                    error_count += 1
                    continue # Don't save stub - will retry on next run
                
                if err_type == "parse_error":
                    error_count += 1
                else:
                    success_count += 1
                
                record = {
                    "id":           paper_id,
                    "title":        paper.get("title") or "Untitled",
                    "year":         paper.get("year"),
                    "journal":      paper.get("journal"),
                    "doi":          paper.get("doi"),
                    "citations":    paper.get("citations"),
                    "authors":      paper.get("authors"),
                    "keywords":     paper.get("keywords"),
                    **analysis,
                    "processed_at": datetime.now(timezone.utc).isoformat(),
                }
                
                with save_lock:
                    results.append(record)
                    processed_ids.add(paper_id)
                    batch_counter += 1
                    
                    if batch_counter >= BATCH_SIZE:
                        _save_json(results, output_file)
                        _save_progress(processed_ids, log_file)
                        logger.info("  → Saved batch (%d total saved)", len(results))
                        batch_counter = 0
            
            except Exception as e:
                logger.error("Exception in future execution: %s", e)

    # ------------------------------------------------------------------
    # Final save
    # ------------------------------------------------------------------
    with save_lock:
        _save_json(results, output_file)
        _save_progress(processed_ids, log_file)

    logger.info("")
    logger.info("=" * 60)
    logger.info("Run complete.")
    logger.info("  Success : %d", success_count)
    logger.info("  Errors  : %d", error_count)
    logger.info("  Total   : %d", len(results))
    logger.info("  Output  : %s", output_file)
    logger.info("=" * 60)
