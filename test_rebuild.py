import sqlite3
import json
from pathlib import Path
from collections import Counter

ROOT = Path("d:/bau-research-engine")
PROC_DIR = ROOT / "data" / "processed"
INTEL_DIR = ROOT / "data" / "intelligence"
DB_PATH = ROOT / "database" / "bau_research.db"

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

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
        except Exception as e:
            pass

process_dir(PROC_DIR / "institutes")
process_dir(INTEL_DIR / "institutes")

all_papers = {row[0] for row in conn.execute("SELECT id FROM papers").fetchall()}
inserts = set()

# 1. Insert non-BAU mappings
for pid, slugs in paper_to_insts.items():
    if pid in all_papers:
        for slug in slugs:
            inserts.add((pid, slug))

# 2. Assign BAU to papers from base/topic processed files
for f in PROC_DIR.glob("*_processed.json"):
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

print("Inserts before fallback:", len(inserts))
c = Counter(x[1] for x in inserts)
print("Counts before fallback:", c)
