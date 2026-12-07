import sqlite3
import json
from pathlib import Path

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

inst_files = list(Path("data/intelligence/institutes").glob("*_intelligence.json"))
print(f"Found {len(inst_files)} institute intelligence files.")

total_papers_in_inst_intel = 0
total_with_summary_in_json = 0
found_in_db = 0
has_summary_in_db = 0

for fpath in inst_files:
    try:
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, list):
                continue
            for p in data:
                pid = p.get("id")
                if not pid:
                    continue
                total_papers_in_inst_intel += 1
                if p.get("summary"):
                    total_with_summary_in_json += 1
                
                row = cursor.execute("SELECT summary FROM papers WHERE id=?", (pid,)).fetchone()
                if row:
                    found_in_db += 1
                    if row[0] and row[0] != '' and row[0] != '[]':
                        has_summary_in_db += 1
    except Exception as e:
        print(f"Error reading {fpath}: {e}")

print(f"Total papers in institute intelligence files: {total_papers_in_inst_intel}")
print(f"Total with non-empty summary in institute JSON: {total_with_summary_in_json}")
print(f"Found in DB papers table: {found_in_db}")
print(f"Has non-empty summary in DB papers table: {has_summary_in_db}")
print(f"MISSING SUMMARY IN DB: {total_with_summary_in_json - has_summary_in_db}")

conn.close()
