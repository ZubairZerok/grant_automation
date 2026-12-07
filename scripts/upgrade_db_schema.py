import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"

def add_column_if_not_exists(cursor, table, col_name, col_def):
    cursor.execute(f"PRAGMA table_info({table})")
    columns = [row[1] for row in cursor.fetchall()]
    if col_name not in columns:
        print(f"Adding column {col_name} to {table}...")
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_def}")
    else:
        print(f"Column {col_name} already exists in {table}.")

def main():
    if not DB_PATH.exists():
        print(f"Error: DB not found at {DB_PATH}")
        sys.exit(1)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. papers table
    add_column_if_not_exists(cursor, "papers", "work_type", "TEXT")
    add_column_if_not_exists(cursor, "papers", "is_peer_reviewed", "INTEGER")
    add_column_if_not_exists(cursor, "papers", "open_access_status", "TEXT")
    
    # 2. scholar_stats table
    add_column_if_not_exists(cursor, "scholar_stats", "h_index_5yr", "INTEGER DEFAULT 0")
    add_column_if_not_exists(cursor, "scholar_stats", "i10_index", "INTEGER DEFAULT 0")
    add_column_if_not_exists(cursor, "scholar_stats", "commercial_impact_score", "REAL DEFAULT 0.0")
    
    conn.commit()
    conn.close()
    print("Database schema upgraded successfully.")

if __name__ == "__main__":
    main()
