import json
from pathlib import Path

target_id = "https://openalex.org/W2096050966"
print(f"Searching for {target_id} across intelligence files...")

found = False
for fpath in Path("data/intelligence").rglob("*.json"):
    if "_log.json" in fpath.name:
        continue
    try:
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            # data could be a list of analyzed papers or dict
            if isinstance(data, list):
                for item in data:
                    if item.get("paper_id") == target_id or item.get("id") == target_id:
                        print(f"FOUND in {fpath}!")
                        print(f"Keys: {list(item.keys())}")
                        print(f"Summary: {repr(item.get('summary'))[:100]}")
                        print(f"Findings: {repr(item.get('findings'))[:100]}")
                        found = True
                        break
            elif isinstance(data, dict):
                if target_id in data:
                    item = data[target_id]
                    print(f"FOUND in {fpath} as key!")
                    print(f"Keys: {list(item.keys())}")
                    print(f"Summary: {repr(item.get('summary'))[:100]}")
                    found = True
    except Exception as e:
        pass
    if found:
        break

if not found:
    print("Not found in content JSON files. Checking log files...")
    for fpath in Path("data/intelligence").rglob("*_log.json"):
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
                if target_id in data.get("processed_ids", []):
                    print(f"Target found in log: {fpath}")
        except Exception:
            pass
