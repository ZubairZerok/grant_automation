import sqlite3
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
CURRENT_YEAR = date.today().year

def update_velocity():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Ensure column exists
    try:
        cursor.execute("ALTER TABLE scholar_stats ADD COLUMN velocity_score INTEGER DEFAULT 0")
        print("Added velocity_score column.")
    except sqlite3.OperationalError:
        print("velocity_score column already exists.")

    print("Calculating velocity score (papers in last 3 years * 5 + citations in last 3 years)...")
    
    cursor.execute("""
        UPDATE scholar_stats
        SET velocity_score = (
            SELECT COALESCE(COUNT(*), 0) * 5 + COALESCE(SUM(p.citations), 0)
            FROM paper_authors pa
            JOIN papers p ON pa.paper_id = p.id
            WHERE pa.author_id = scholar_stats.author_id
              AND p.year >= ?
        )
    """, (CURRENT_YEAR - 3,))
    
    conn.commit()
    conn.close()
    print("Velocity scores updated.")

if __name__ == "__main__":
    update_velocity()
