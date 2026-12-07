import sqlite3
import re
import os

DB_PATH = os.path.join("database", "bau_research.db")

def clean_methods():
    print("Connecting to DB...")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Step 1: Count before
    c.execute("SELECT COUNT(*) FROM statistical_methods")
    total_before = c.fetchone()[0]
    c.execute("SELECT COUNT(DISTINCT method_name) FROM statistical_methods")
    unique_before = c.fetchone()[0]
    print(f"Before: {total_before} total mentions, {unique_before} unique tools.")

    # Step 2: Delete noise (long sentences)
    print("Deleting long sentence noise...")
    c.execute("SELECT rowid, method_name FROM statistical_methods")
    rows = c.fetchall()
    
    to_delete_rowids = []
    
    for rowid, name in rows:
        if not name:
            to_delete_rowids.append(rowid)
            continue
            
        name = name.strip()
        word_count = len(name.split())
        
        # If it has more than 4 words or more than 40 characters, delete it
        if word_count > 4 or len(name) > 40:
            to_delete_rowids.append(rowid)
            continue
            
        # Stop words
        lower_name = name.lower()
        if lower_name.startswith("using ") or " for " in lower_name or "estimation" in lower_name or "analysis of" in lower_name:
            to_delete_rowids.append(rowid)
            continue

    if to_delete_rowids:
        c.executemany("DELETE FROM statistical_methods WHERE rowid=?", [(r,) for r in to_delete_rowids])
        conn.commit()
        print(f"Deleted {len(to_delete_rowids)} noisy rows.")

    # Step 3: Heuristic Consolidation
    print("Consolidating common tools and casing...")
    
    # We will build a mapping of rowid -> new_name
    c.execute("SELECT rowid, method_name FROM statistical_methods")
    rows = c.fetchall()
    
    updates = []
    
    def normalize(name):
        n = name.strip()
        # Common merges
        lower = n.lower()
        if "spss" in lower: return "SPSS"
        if "arc gis" in lower or "arcgis" in lower: return "ArcGIS"
        if "excel" in lower: return "Microsoft Excel"
        if "stata" in lower: return "Stata"
        if "sas" in lower: return "SAS"
        if "qgis" in lower: return "QGIS"
        if lower in ["r", "r studio", "rstudio", "r project", "r language", "the r project"]: return "R/RStudio"
        if lower in ["python", "python language"]: return "Python"
        if "descriptive stat" in lower: return "Descriptive Statistics"
        if "anova" in lower or "analysis of variance" in lower: return "ANOVA"
        
        # Capitalize first letter of each word to normalize case differences
        # Except if it's already mixed case like ggplot2
        if lower == n: # if it was all lowercase, title it
            n = n.title()
            
        # Clean trailing spaces
        return n.strip()

    for rowid, name in rows:
        norm = normalize(name)
        if norm != name:
            updates.append((norm, rowid))
            
    if updates:
        c.executemany("UPDATE statistical_methods SET method_name=? WHERE rowid=?", updates)
        conn.commit()
        print(f"Normalized {len(updates)} rows.")

    # Step 4: Delete 1-time occurrences globally
    print("Deleting one-off anomalies...")
    c.execute("""
        DELETE FROM statistical_methods 
        WHERE method_name IN (
            SELECT method_name FROM statistical_methods GROUP BY method_name HAVING COUNT(*) = 1
        )
    """)
    deleted_oneoffs = c.rowcount
    conn.commit()
    print(f"Deleted {deleted_oneoffs} records that appeared exactly 1 time.")

    # Step 5: Final stats
    c.execute("SELECT COUNT(*) FROM statistical_methods")
    total_after = c.fetchone()[0]
    c.execute("SELECT COUNT(DISTINCT method_name) FROM statistical_methods")
    unique_after = c.fetchone()[0]
    print(f"After: {total_after} total mentions, {unique_after} unique tools.")

    conn.close()
    print("Done!")

if __name__ == "__main__":
    clean_methods()
