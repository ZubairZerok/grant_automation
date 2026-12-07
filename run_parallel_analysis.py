"""
run_parallel_analysis.py
========================
Concurrent AI paper analysis engine using ThreadPoolExecutor.
Runs 15-20 parallel workers to analyze papers from target institutions.
Utilizes the Freemodel.dev API key from .env.

Usage:
    python run_parallel_analysis.py --slug habiganj_agri
    python run_parallel_analysis.py --slug habiganj_agri --concurrency 15
    python run_parallel_analysis.py --slug habiganj_agri --limit 2
    python run_parallel_analysis.py --slug habiganj_agri --reset
"""

import argparse
import json
import logging
import os
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.prompt_builder import build_prompt
from engine.parser import parse_response, ParseError
from engine.institutions import get_institution

# Load environment variables
load_dotenv(ROOT / ".env")

API_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("FREEMODEL_API_KEY")
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.freemodel.dev/v1")
MODEL_NAME = os.environ.get("LLM_MODEL", "gpt-5.4")

CHAT_URL = f"{BASE_URL}/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

INPUT_DIR = ROOT / "data" / "processed" / "institutes"
OUTPUT_DIR = ROOT / "data" / "intelligence" / "institutes"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Thread-safe locks
save_lock = threading.Lock()
abort_event = threading.Event()  # Triggered on fatal auth/billing errors

# Logger setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(threadName)s) %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("ParallelAnalysis")


def _make_error_stub(exc_msg: str) -> dict:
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
        "error": exc_msg
    }


def analyze_single_paper(paper: dict, index: int, total: int, api_key_override: str = None) -> tuple[str, dict] | None:
    """Worker function to send prompt to Freemodel.dev and return results."""
    if abort_event.is_set():
        return None

    paper_id = paper.get("id", f"unknown_{index}")
    title = (paper.get("title") or "Untitled")[:80]
    
    current_api_key = api_key_override or API_KEY
    
    # Check if API_KEY is set
    if not current_api_key:
        logger.error("No API Key found! Check LLM_API_KEY / FREEMODEL_API_KEY in .env or pass --api-key")
        abort_event.set()
        return None

    # Dynamically select endpoint and model based on API Key type
    if current_api_key.startswith("fe_oa_"):
        chat_url = "https://api.freemodel.dev/v1/chat/completions"
        model_name = "gpt-5.4"
    else:
        chat_url = CHAT_URL
        model_name = MODEL_NAME
        
    headers = {
        "Authorization": f"Bearer {current_api_key}",
        "Content-Type": "application/json",
    }

    prompt = build_prompt(paper)
    payload = {
        "model": model_name,
        "temperature": 0.1,
        "max_tokens": 2048,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a Research-to-Commercialization Intelligence analyst. "
                    "You return ONLY valid JSON objects — no markdown, no prose, no explanation."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }

    max_retries = 12
    delay = 10.0
    
    for attempt in range(1, max_retries + 2):
        if abort_event.is_set():
            return None
            
        try:
            resp = requests.post(chat_url, headers=headers, json=payload, timeout=120)
            
            # Check for fatal auth/payment errors immediately
            if resp.status_code == 401:
                logger.error("401 Unauthorized - verify your API key")
                abort_event.set()
                return None
            if resp.status_code == 402:
                logger.error("402 Payment Required - Insufficient balance")
                abort_event.set()
                return None
                
            # Handle rate limit explicitly by sleeping longer and retrying
            if resp.status_code == 429:
                logger.warning("[%d/%d] Rate limit 429 hit. Attempt %d/%d. Waiting %.0fs...", index, total, attempt, max_retries, delay)
                time.sleep(delay)
                delay = min(delay * 2, 60.0) # Back off up to 60s max
                continue
                
            resp.raise_for_status()
            
            # Extract content from response
            resp_data = resp.json()
            raw_text = resp_data["choices"][0]["message"]["content"]
            
            # Parse & validate JSON
            analysis = parse_response(raw_text)
            
            logger.info("[%d/%d] [OK] Analyzed: %s (Opp count: %d)", 
                        index, total, title, len(analysis.get("commercialization_opportunities", [])))
            
            # Build output record
            record = {
                "id":           paper_id,
                "title":        paper.get("title") or "Untitled",
                "year":         paper.get("year"),
                "journal":      paper.get("journal"),
                "doi":          paper.get("doi"),
                "citations":    paper.get("citations"),
                "authors":      paper.get("authors"),
                "keywords":     paper.get("keywords"),
                "topic_slug":   paper.get("topic_slug"),
                **analysis,
                "processed_at": datetime.now(timezone.utc).isoformat(),
            }
            return paper_id, record

        except (requests.RequestException, KeyError, IndexError) as exc:
            # Handle rate limit (429) or transient server errors
            status_code = getattr(exc.response, 'status_code', None) if hasattr(exc, 'response') else None
            
            if status_code in (401, 402):
                logger.error("Fatal API status code %s on attempt %d", status_code, attempt)
                abort_event.set()
                return None
                
            if status_code == 429:
                logger.warning("[%d/%d] Rate limit 429 hit inside exception. Waiting %.0fs...", index, total, delay)
                time.sleep(delay)
                delay = min(delay * 2, 60.0)
                continue
                
            if attempt > max_retries:
                logger.error("[%d/%d] [FAIL] API error after retries: %s - %s", index, total, title, exc)
                # Fail gracefully by logging paper as failed stub
                record = {
                    "id":           paper_id,
                    "title":        paper.get("title") or "Untitled",
                    "year":         paper.get("year"),
                    "journal":      paper.get("journal"),
                    "doi":          paper.get("doi"),
                    "citations":    paper.get("citations"),
                    "authors":      paper.get("authors"),
                    "keywords":     paper.get("keywords"),
                    "topic_slug":   paper.get("topic_slug"),
                    **_make_error_stub(str(exc)),
                    "processed_at": datetime.now(timezone.utc).isoformat(),
                }
                return paper_id, record
                
            logger.warning("[%d/%d] Attempt %d failed (%s). Retrying in %.0fs...", 
                           index, total, attempt, exc, delay)
            time.sleep(delay)
            delay = min(delay * 2, 60.0)

        except ParseError as exc:
            # Parse errors are logged but not retried (client completed successfully but text was bad JSON)
            logger.error("[%d/%d] [FAIL] Parse error: %s - %s", index, total, title, exc)
            record = {
                "id":           paper_id,
                "title":        paper.get("title") or "Untitled",
                "year":         paper.get("year"),
                "journal":      paper.get("journal"),
                "doi":          paper.get("doi"),
                "citations":    paper.get("citations"),
                "authors":      paper.get("authors"),
                "keywords":     paper.get("keywords"),
                "topic_slug":   paper.get("topic_slug"),
                **_make_error_stub(str(exc)),
                "processed_at": datetime.now(timezone.utc).isoformat(),
            }
            return paper_id, record


def main():
    parser = argparse.ArgumentParser(description="Parallel paper analysis engine using Freemodel")
    parser.add_argument("--slug", type=str, required=True, help="Institution slug to analyze")
    parser.add_argument("--concurrency", type=int, default=15, help="Number of concurrent workers (default: 15)")
    parser.add_argument("--limit", type=int, help="Limit number of papers to analyze (smoke test)")
    parser.add_argument("--reset", action="store_true", help="Reprocess all papers from scratch")
    parser.add_argument("--api-key", type=str, default="", help="Override API Key")
    args = parser.parse_args()

    # Load institution metadata
    inst = get_institution(args.slug)
    slug = inst["slug"]
    
    input_file = INPUT_DIR / f"{slug}_processed.json"
    output_file = OUTPUT_DIR / f"{slug}_intelligence.json"
    log_file = OUTPUT_DIR / f"{slug}_intelligence_log.json"

    if not input_file.exists():
        logger.error("Processed input file not found: %s", input_file)
        sys.exit(1)

    with open(input_file, "r", encoding="utf-8") as f:
        papers = json.load(f)

    if not papers:
        logger.warning("No papers to analyze in %s", input_file.name)
        return

    logger.info("Loaded %d papers from %s", len(papers), input_file.name)

    # Resume state
    processed_ids = set()
    results = []
    if not args.reset:
        if log_file.exists():
            try:
                with open(log_file, "r", encoding="utf-8") as f:
                    log_data = json.load(f)
                    processed_ids = set(log_data.get("processed_ids", []))
            except Exception as e:
                logger.warning("Failed to load progress log, starting fresh: %s", e)
        if output_file.exists():
            try:
                with open(output_file, "r", encoding="utf-8") as f:
                    results = json.load(f)
            except Exception as e:
                logger.warning("Failed to load existing results: %s", e)

    # Filter papers to process
    todo = [p for p in papers if p.get("id") not in processed_ids]
    if args.limit:
        todo = todo[:args.limit]

    logger.info("Resuming — %d already processed. %d papers to analyze.", len(processed_ids), len(todo))
    if not todo:
        logger.info("All papers are already processed. Nothing to do!")
        return

    # Start ThreadPoolExecutor
    logger.info("Starting concurrent analysis with %d workers...", args.concurrency)
    start_time = time.time()
    
    success_count = 0
    error_count = 0
    batch_counter = 0

    with ThreadPoolExecutor(max_workers=args.concurrency, thread_name_prefix="Worker") as executor:
        futures = {
            executor.submit(analyze_single_paper, paper, idx, len(todo), args.api_key): paper 
            for idx, paper in enumerate(todo, 1)
        }

        for future in as_completed(futures):
            if abort_event.is_set():
                logger.error("Abort event triggered. Stopping execution pool.")
                break
                
            try:
                res = future.result()
                if res is None:
                    continue
                    
                paper_id, record = res
                
                # Check for error in record
                if "error" in record:
                    error_count += 1
                else:
                    success_count += 1

                # Thread-safe save
                with save_lock:
                    results.append(record)
                    processed_ids.add(paper_id)
                    batch_counter += 1
                    
                    # Batch save every 5 papers (real-time progress updates)
                    if batch_counter >= 5:
                        with open(output_file, "w", encoding="utf-8") as f:
                            json.dump(results, f, indent=2, ensure_ascii=False)
                        with open(log_file, "w", encoding="utf-8") as f:
                            json.dump({"processed_ids": sorted(list(processed_ids))}, f, indent=2)
                        logger.info("Batch saved: %d total papers processed.", len(results))
                        batch_counter = 0

            except Exception as e:
                logger.error("Exception in future execution: %s", e)

    # Final save
    with save_lock:
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        with open(log_file, "w", encoding="utf-8") as f:
            json.dump({"processed_ids": sorted(list(processed_ids))}, f, indent=2)

    duration = time.time() - start_time
    logger.info("=" * 60)
    logger.info("Parallel analysis run complete.")
    logger.info("  Time elapsed : %.1fs (avg %.2fs/paper)", duration, duration / max(1, success_count + error_count))
    logger.info("  Success count: %d", success_count)
    logger.info("  Error count  : %d", error_count)
    logger.info("  Total saved  : %d", len(results))
    logger.info("=" * 60)

    if abort_event.is_set():
        logger.error("Run terminated early due to fatal API error (e.g. 402 Insufficient Balance).")
        sys.exit(1)


if __name__ == "__main__":
    main()
