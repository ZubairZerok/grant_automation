import sqlite3
import json
import time
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path("d:/bau-research-engine")
sys.path.insert(0, str(ROOT))

from engine.gemini_client import GeminiClient
from engine.prompt_builder import build_prompt
from engine.parser import parse_response, ParseError

client = GeminiClient()
conn = sqlite3.connect(ROOT / "database/bau_research.db")
sample_papers = conn.execute("""
    SELECT id, title, year, journal 
    FROM papers 
    WHERE summary IS NULL OR summary = '' OR findings IS NULL OR findings = '[]' OR findings = ''
    LIMIT 5
""").fetchall()
conn.close()

print(f"Fetched {len(sample_papers)} papers for test run.")

def process_one(row):
    pid, title, year, journal = row
    paper_dict = {
        "id": pid,
        "title": title,
        "year": year,
        "journal": journal,
        "abstract": title,
        "keywords": ["agriculture", "Bangladesh"],
        "authors": []
    }
    sys_prompt, user_prompt = build_prompt(paper_dict)
    t0 = time.time()
    raw = client.analyze(sys_prompt, user_prompt)
    dur = time.time() - t0
    parsed = parse_response(raw)
    return pid, len(parsed.get("commercialization_opportunities", [])), dur

t_start = time.time()
with ThreadPoolExecutor(max_workers=5) as executor:
    futures = [executor.submit(process_one, r) for r in sample_papers]
    for fut in as_completed(futures):
        pid, opps, dur = fut.result()
        print(f"  [OK] {pid[:30]}: {opps} opps in {dur:.2f}s")

total_dur = time.time() - t_start
print(f"5 papers completed in {total_dur:.2f}s ({5/total_dur:.2f} papers/sec)")
