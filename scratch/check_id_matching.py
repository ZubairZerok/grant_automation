import sqlite3
import json
from pathlib import Path

ROOT = Path("d:/bau-research-engine")
conn = sqlite3.connect(ROOT / "database/bau_research.db")

# Read a sample institute intelligence file
inst_file = ROOT / "data/intelligence/institutes/cvasu_intelligence.json"
if inst_file.exists():
    papers = json.loads(inst_file.read_text(encoding="utf-8"))
    print(f"CVASU papers count: {len(papers)}")
    sample_ids = [p.get("id") for p in papers[:10]]
    print("Sample institute paper IDs:", sample_ids)
    
    # Check if these IDs exist in DB
    found = 0
    for pid in sample_ids:
        r = conn.execute("SELECT id, findings FROM papers WHERE id=?", (pid,)).fetchone()
        if r:
            found += 1
            print(f"  Found {pid} in DB! Findings preview: {str(r[1])[:60]}")
    print(f"Found in DB: {found} / {len(sample_ids)}")

# What do paper IDs look like in DB?
sample_db_ids = conn.execute("SELECT id FROM papers LIMIT 10").fetchall()
print("\nSample DB IDs:", [r[0] for r in sample_db_ids])
