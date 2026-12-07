import sqlite3

def main():
    conn = sqlite3.connect('database/bau_research.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Find
    rows = cursor.execute("SELECT * FROM institutions WHERE name LIKE '%Wazed%' OR name LIKE '%Shariatpur%'").fetchall()
    for r in rows:
        print("Found:", dict(r))
        
    # Delete
    cursor.execute("DELETE FROM institutions WHERE name LIKE '%Wazed%' OR name LIKE '%Shariatpur%'")
    conn.commit()
    print("Deleted rows.")

if __name__ == "__main__":
    main()
