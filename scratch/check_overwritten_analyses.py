import sqlite3
import json
import glob
from pathlib import Path

# Collect ALL valid analyses across all json files (where summary is non-empty)
valid_analyses = {}

for fpath in glob.glob("data/intelligence/**/*.json", recursive=True):
    if "_log.json" in fpath:
        continue
    try:
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                for p in data:
                    pid = p.get("id")
                    summary = p.get("summary")
                    if pid and summary and summary.strip() and summary != '[]':
                        if pid not in valid_analyses:
                            valid_analyses[pid] = (fpath, p)
                        else:
                            # If existing has shorter summary or something, we can compare
                            pass
    except Exception:
        pass

print(f"Total papers with valid non-empty summary across ALL intelligence JSONs: {len(valid_analyses)}")

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

in_db_empty_but_has_valid_json = 0
in_db_with_summary = 0

for pid, (fpath, p) in valid_analyses.items():
    row = cursor.execute("SELECT summary FROM papers WHERE id=?", (pid,)).fetchone()
    if row:
        if row[0] and row[0].strip() and row[0] != '[]':
            in_db_with_summary += 1
        else:
            in_db_empty_but_has_valid_json += 1
    else:
        print(f"PID not in papers table: {pid}")

print(f"Of the {len(valid_analyses)} valid analyzed papers in JSONs:")
print(f"  Already has valid summary in SQLite DB: {in_db_with_summary}")
print(f"  HAS VALID SUMMARY IN JSON BUT EMPTY IN SQLITE DB: {in_db_empty_but_has_valid_json}")

# Also check how many papers have summary in SQLite DB
db_total_summary = cursor.execute("SELECT COUNT(*) FROM papers WHERE summary IS NOT NULL AND summary != '' AND summary != '[]'").fetchone()[0]
print(f"\nTotal papers with summary in SQLite DB: {db_total_summary}")
print(f"Papers with summary ONLY in SQLite DB (not in JSONs): {db_total_summary - in_db_with_summary}")

# If we sync all valid JSONs into SQLite DB, total analyzed papers in DB becomes:
potential_db_summary = db_total_summary + in_db_empty_but_has_valid_json
print(f"Total analyzed papers if synced: {potential_db_summary}")

conn.close()
