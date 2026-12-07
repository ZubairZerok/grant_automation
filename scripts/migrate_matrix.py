import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "bau_research.db"

def migrate():
    print(f"Connecting to {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    
    # 1. Projects
    conn.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id TEXT PRIMARY KEY,
        title TEXT,
        research_topic TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # 2. Library Papers
    conn.execute("""
    CREATE TABLE IF NOT EXISTS library_papers (
        project_id TEXT REFERENCES projects(id),
        paper_id TEXT REFERENCES papers(id),
        saved_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (project_id, paper_id)
    )
    """)
    
    # 3. Matrices
    conn.execute("""
    CREATE TABLE IF NOT EXISTS matrices (
        id TEXT PRIMARY KEY,
        project_id TEXT REFERENCES projects(id),
        title TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # 4. Matrix Columns
    conn.execute("""
    CREATE TABLE IF NOT EXISTS matrix_columns (
        id TEXT PRIMARY KEY,
        matrix_id TEXT REFERENCES matrices(id),
        column_name TEXT,
        description TEXT,
        column_order INTEGER
    )
    """)
    
    # 5. Matrix Cells
    conn.execute("""
    CREATE TABLE IF NOT EXISTS matrix_cells (
        id TEXT PRIMARY KEY,
        matrix_id TEXT REFERENCES matrices(id),
        paper_id TEXT REFERENCES papers(id),
        column_id TEXT REFERENCES matrix_columns(id),
        extracted_value TEXT,
        supporting_evidence TEXT,
        confidence TEXT, 
        is_verified INTEGER DEFAULT 0
    )
    """)
    
    conn.commit()
    conn.close()
    print("Matrix tables migration completed successfully.")

if __name__ == "__main__":
    migrate()
