import sqlite3
import json
from pathlib import Path

conn = sqlite3.connect('database/bau_research.db')
inst_slugs = {row[0] for row in conn.execute("SELECT slug FROM institutions").fetchall()}
print("Institutions:", len(inst_slugs), inst_slugs)

paper_to_insts = {}
PROCESSED_DIR = Path("data/processed")
INTEL_DIR = Path("data/intelligence")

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
            print("Error", f, e)

process_dir(PROCESSED_DIR / "institutes")
process_dir(INTEL_DIR / "institutes")
print("Papers to insts length:", len(paper_to_insts))

all_papers = {row[0] for row in conn.execute("SELECT id FROM papers").fetchall()}
print("All papers:", len(all_papers))

inserts = set()
for pid, slugs in paper_to_insts.items():
    if pid in all_papers:
        for slug in slugs:
            inserts.add((pid, slug))

print("Total inserts from insts:", len(inserts))

from collections import Counter
c = Counter(x[1] for x in inserts)
print("Counts:", c)
