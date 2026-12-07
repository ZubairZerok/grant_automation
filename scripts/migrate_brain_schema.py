"""
scripts/migrate_brain_schema.py
===============================
Creates intelligence synthesis tables for ScholarInsyt's National Intelligence Brain:
- topic_syntheses
- institution_intelligence
- national_agro_audit
"""

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    
    conn.execute("""
    CREATE TABLE IF NOT EXISTS topic_syntheses (
        topic_slug              TEXT PRIMARY KEY,
        title                   TEXT NOT NULL,
        evolutionary_journey    TEXT NOT NULL,
        paradigm_shifts         TEXT NOT NULL,
        national_significance   TEXT NOT NULL,
        critical_blindspots     TEXT NOT NULL,
        commercial_frontier     TEXT NOT NULL,
        strategic_verdict       TEXT NOT NULL,
        strategic_grade         TEXT DEFAULT 'B',
        synthesized_at          TEXT NOT NULL
    );
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS institution_intelligence (
        institution_slug        TEXT PRIMARY KEY,
        name                    TEXT NOT NULL,
        strategic_diagnostic    TEXT NOT NULL,
        critical_blindspots     TEXT NOT NULL,
        modernization_roadmap   TEXT NOT NULL,
        innovation_index        TEXT NOT NULL,
        top_strengths           TEXT NOT NULL,
        synthesized_at          TEXT NOT NULL
    );
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS national_agro_audit (
        id                      TEXT PRIMARY KEY,
        sovereign_strengths     TEXT NOT NULL,
        systemic_vulnerabilities TEXT NOT NULL,
        yield_gap_threats       TEXT NOT NULL,
        commercialization_chasm TEXT NOT NULL,
        strategic_recommendations TEXT NOT NULL,
        updated_at              TEXT NOT NULL
    );
    """)

    conn.commit()
    conn.close()
    print("Intelligence tables created successfully in SQLite DB.")

if __name__ == "__main__":
    main()
