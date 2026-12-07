"""
scripts/reparse_syntheses.py
============================
Safely extracts and parses all fields from topic_syntheses even when LLMs
produce unescaped quotes inside long text values.
"""

import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"

FIELDS = [
    "evolutionary_journey",
    "paradigm_shifts",
    "national_significance",
    "critical_blindspots",
    "commercial_frontier",
    "strategic_grade",
    "strategic_verdict"
]

def robust_parse_topic_json(raw: str) -> dict:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("\n", 1)[0].strip()

    # 1. Try standard json.loads
    try:
        data = json.loads(raw)
        if isinstance(data, dict) and "evolutionary_journey" in data:
            return data
    except Exception:
        pass

    # 2. Try strict=False
    try:
        data = json.loads(raw, strict=False)
        if isinstance(data, dict) and "evolutionary_journey" in data:
            return data
    except Exception:
        pass

    # 3. Robust key-boundary regex
    res = {}
    for i, f in enumerate(FIELDS):
        pattern = rf'"{f}"\s*:\s*"'
        m = re.search(pattern, raw)
        if not m:
            continue
        start = m.end()
        end = None
        for nxt in FIELDS[i+1:]:
            mn = re.search(rf'",\s*"{nxt}"\s*:\s*"', raw[start:])
            if mn:
                end = start + mn.start()
                break
        if end is None:
            # End of JSON object
            mn = re.search(r'"\s*\}?\s*$', raw[start:], re.MULTILINE)
            end = start + mn.start() if mn else len(raw)
        val = raw[start:end].rstrip('"\n\r\t ,')
        res[f] = val.replace('\\"', '"').strip()
    return res

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM topic_syntheses").fetchall()

    fixed_count = 0
    for r in rows:
        journey = r["evolutionary_journey"]
        # If journey starts with {"evolutionary_journey":, it means raw JSON was dumped into it
        if journey.strip().startswith('{\n  "evolutionary_journey"') or journey.strip().startswith('{"evolutionary_journey"'):
            parsed = robust_parse_topic_json(journey)
            if parsed and parsed.get("evolutionary_journey"):
                conn.execute("""
                    UPDATE topic_syntheses
                    SET evolutionary_journey=?,
                        paradigm_shifts=?,
                        national_significance=?,
                        critical_blindspots=?,
                        commercial_frontier=?,
                        strategic_grade=?,
                        strategic_verdict=?
                    WHERE topic_slug=?
                """, (
                    parsed.get("evolutionary_journey", r["evolutionary_journey"]),
                    parsed.get("paradigm_shifts", r["paradigm_shifts"]),
                    parsed.get("national_significance", r["national_significance"]),
                    parsed.get("critical_blindspots", r["critical_blindspots"]),
                    parsed.get("commercial_frontier", r["commercial_frontier"]),
                    parsed.get("strategic_grade", r["strategic_grade"]),
                    parsed.get("strategic_verdict", r["strategic_verdict"]),
                    r["topic_slug"]
                ))
                fixed_count += 1
                print(f"Fixed parsing for topic: {r['topic_slug']} (Grade: {parsed.get('strategic_grade')})")

    conn.commit()
    conn.close()
    print(f"Total topics fixed: {fixed_count} / {len(rows)}")

if __name__ == "__main__":
    main()
