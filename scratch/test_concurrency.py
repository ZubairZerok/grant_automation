import time
import json
import sqlite3
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.gemini_client import GeminiClient
from engine.prompt_builder import build_prompt
from engine.parser import parse_response

def benchmark():
    client = GeminiClient()
    conn = sqlite3.connect("database/bau_research.db")
    c = conn.cursor()
    papers = c.execute("""
        SELECT id, title, year, journal FROM papers 
        WHERE summary IS NULL OR summary = '' OR findings IS NULL OR findings = '' OR findings = '[]'
        LIMIT 20
    """).fetchall()
    conn.close()

    print(f"Testing {len(papers)} papers with concurrency=10...")
    start = time.time()
    
    def process_one(p):
        pid, title, year, journal = p
        paper_dict = {
            "id": pid,
            "title": title,
            "year": year,
            "journal": journal,
            "abstract": "",
            "keywords": [],
            "authors": []
        }
        sys_p, user_p = build_prompt(paper_dict)
        t0 = time.time()
        raw = client.analyze(sys_p, user_p)
        parsed = parse_response(raw)
        elapsed = time.time() - t0
        return pid, len(parsed.get("commercialization_opportunities", [])), elapsed

    success = 0
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(process_one, p): p for p in papers}
        for fut in as_completed(futures):
            try:
                pid, opp_count, elapsed = fut.result()
                print(f"  [OK] {pid}: {opp_count} opps in {elapsed:.2f}s")
                success += 1
            except Exception as e:
                print(f"  [FAIL] {futures[fut][0]}: {e}")

    total_time = time.time() - start
    print(f"Done: {success}/{len(papers)} in {total_time:.2f}s ({success/total_time:.2f} papers/sec)")

if __name__ == "__main__":
    benchmark()
