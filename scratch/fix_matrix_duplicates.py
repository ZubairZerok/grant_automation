import sqlite3

conn = sqlite3.connect("database/bau_research.db")
conn.execute("PRAGMA foreign_keys = OFF")

# Find duplicates
rows = conn.execute("""
    SELECT matrix_id, column_name, COUNT(*) as cnt
    FROM matrix_columns
    GROUP BY matrix_id, column_name
    HAVING cnt > 1
""").fetchall()

print(f"Duplicate column groups found: {len(rows)}")

for matrix_id, col_name, cnt in rows:
    cols = conn.execute("""
        SELECT id FROM matrix_columns 
        WHERE matrix_id = ? AND column_name = ?
        ORDER BY rowid ASC
    """, (matrix_id, col_name)).fetchall()
    
    canonical_id = cols[0][0]
    duplicate_ids = [c[0] for c in cols[1:]]
    print(f"Matrix {matrix_id} - '{col_name}': keeping {canonical_id}, removing {len(duplicate_ids)} duplicates")
    
    for dup_id in duplicate_ids:
        # Re-point cells to canonical column id
        conn.execute("UPDATE matrix_cells SET column_id = ? WHERE column_id = ?", (canonical_id, dup_id))
        # Delete duplicate column
        conn.execute("DELETE FROM matrix_columns WHERE id = ?", (dup_id,))

conn.commit()

# Create unique index
conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS uq_matrix_col_name ON matrix_columns(matrix_id, column_name)")
conn.commit()
print("Unique index uq_matrix_col_name created successfully!")

# Ensure project_notes table exists
conn.execute("""
    CREATE TABLE IF NOT EXISTS project_notes (
        id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
""")
conn.commit()

conn.close()
print("Deduplication & schema upgrade complete.")
