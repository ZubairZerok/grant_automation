import sqlite3
import json
from pathlib import Path

ROOT = Path('.').resolve()
DB_PATH = ROOT / "database" / "bau_research.db"
conn = sqlite3.connect(DB_PATH)

inst_file = ROOT / "data" / "intelligence" / "institutes" / "barc_intelligence.json"
inst_slug = "barc"

with open(inst_file, encoding="utf-8") as f:
    papers = json.load(f)

print(f"Loaded {len(papers)} papers from {inst_file.name}")
inserted = 0
not_found_in_papers = 0
already_exists = 0

for paper in papers:
    pid = paper.get("id", "")
    if not pid: continue
    
    # Check if it exists in papers table
    p_row = conn.execute("SELECT 1 FROM papers WHERE id=?", (pid,)).fetchone()
    if not p_row:
        not_found_in_papers += 1
        continue
        
    # Check if link already exists
    link_row = conn.execute("SELECT 1 FROM paper_institutions WHERE paper_id=? AND institution_slug=?", (pid, inst_slug)).fetchone()
    if link_row:
        already_exists += 1
        continue
        
    try:
        conn.execute("INSERT INTO paper_institutions (paper_id, institution_slug) VALUES (?, ?)", (pid, inst_slug))
        inserted += 1
    except Exception as e:
        print(f"Error inserting: {e}")

print(f"Results for {inst_slug}:")
print(f"  Inserted links: {inserted}")
print(f"  Not found in papers table: {not_found_in_papers}")
print(f"  Already exists: {already_exists}")

conn.close()
