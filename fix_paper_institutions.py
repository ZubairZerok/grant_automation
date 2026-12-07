import sqlite3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed" / "institutes"
INTEL_DIR = ROOT / "data" / "intelligence" / "institutes"
DB_PATH = ROOT / "database" / "bau_research.db"

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

# Get valid inst slugs
inst_slugs = {row['slug'] for row in conn.execute("SELECT slug FROM institutions").fetchall()}
print(f"Valid institution slugs: {inst_slugs}")

# We will collect paper -> institutions mapping
paper_to_insts = {}

def process_dir(directory):
    if not directory.exists(): return
    for f in directory.glob("*.json"):
        slug = f.stem.replace("_processed", "").replace("_intelligence", "")
        if slug not in inst_slugs:
            print(f"Skipping unknown institution slug: {slug} from file {f.name}")
            continue
        try:
            with open(f, 'r', encoding='utf-8') as file:
                data = json.load(file)
                if not data: continue
                for paper in data:
                    pid = paper.get('id')
                    if pid:
                        if pid not in paper_to_insts:
                            paper_to_insts[pid] = set()
                        paper_to_insts[pid].add(slug)
        except Exception as e:
            print(f"Error reading {f}: {e}")

process_dir(PROC_DIR)
process_dir(INTEL_DIR)

print(f"Found {len(paper_to_insts)} papers associated with non-BAU institutions.")

# Find all papers in DB
all_papers = {row['id'] for row in conn.execute("SELECT id FROM papers").fetchall()}
print(f"Found {len(all_papers)} total papers in DB.")

# Insert into paper_institutions
inserts = set()

# 1. Insert non-BAU mappings
for pid, slugs in paper_to_insts.items():
    if pid in all_papers:
        for slug in slugs:
            inserts.add((pid, slug))

# 2. Assign BAU to papers
# It seems ANY paper that was in the base data (not specifically in institutes folder) belongs to BAU.
# Some papers might belong to BOTH BAU and another institute if they are joint papers.
# To be safe, if a paper is in the DB but NOT exclusively from another institute's base file, we assign BAU?
# Actually, the original logic in migrate.py:
# if inst_slug: insert(pid, inst_slug)
# else: insert(pid, 'bau')
# Wait, but migrate.py processes the base files from `data/processed/*.json` and assigns 'bau' to all of them.
# Let's just assign 'bau' to EVERY paper that is NOT in paper_to_insts, AND also to those that are joint.
# Wait, how do we know if a paper is a joint paper with BAU?
# In OpenAlex, if a paper has an author from BAU, it's BAU. The base files `data/processed/*_processed.json` are all BAU papers!
# Let's read `data/processed/*_processed.json` (excluding institutes/)
BAU_PROC_DIR = ROOT / "data" / "processed"
for f in BAU_PROC_DIR.glob("*_processed.json"):
    if f.is_file():
        try:
            with open(f, 'r', encoding='utf-8') as file:
                data = json.load(file)
                if not data: continue
                for paper in data:
                    pid = paper.get('id')
                    if pid and pid in all_papers:
                        inserts.add((pid, 'bau'))
        except Exception as e:
            print(f"Error reading {f}: {e}")

print(f"Total rows to insert into paper_institutions: {len(inserts)}")

# Execute inserts
conn.execute("DELETE FROM paper_institutions")
conn.executemany("INSERT INTO paper_institutions (paper_id, institution_slug) VALUES (?, ?)", list(inserts))
conn.commit()

print("Verifying insertions:")
for row in conn.execute("SELECT institution_slug, COUNT(*) FROM paper_institutions GROUP BY institution_slug").fetchall():
    print(f"  {row[0]}: {row[1]}")

conn.close()
