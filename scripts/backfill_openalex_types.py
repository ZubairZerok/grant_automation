import sqlite3
import requests
import sys
import time
from pathlib import Path
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"

def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

def main():
    if not DB_PATH.exists():
        print(f"Error: DB not found at {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Get papers where work_type is NULL
    cursor.execute("SELECT id FROM papers WHERE work_type IS NULL OR work_type = ''")
    paper_rows = cursor.fetchall()
    
    if not paper_rows:
        print("All papers already have a work_type.")
        return

    print(f"Found {len(paper_rows)} papers to backfill from OpenAlex.")

    paper_ids = [row["id"].replace("https://openalex.org/", "") for row in paper_rows if "openalex.org/W" in row["id"]]
    
    # We will process in batches of 50 (OpenAlex limit for OR filters is 50, but we can use `openalex:` filter which allows up to 50 pip separated IDs).
    # Actually, `filter=openalex:W1|W2|...` works well.
    
    batch_size = 50
    total_updated = 0
    
    for batch in tqdm(list(chunks(paper_ids, batch_size)), desc="Backfilling from OpenAlex"):
        filter_str = "openalex:" + "|".join(batch)
        url = f"https://api.openalex.org/works?filter={filter_str}&per-page=50&mailto=research@bau.edu.bd"
        
        try:
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                results = data.get("results", [])
                
                for work in results:
                    w_id = work.get("id")
                    work_type = work.get("type", "unknown")
                    is_peer_reviewed = 1 if work.get("is_peer_reviewed") else 0
                    oa_status = work.get("open_access", {}).get("oa_status", "unknown")
                    
                    cursor.execute("""
                        UPDATE papers 
                        SET work_type = ?, is_peer_reviewed = ?, open_access_status = ?
                        WHERE id = ?
                    """, (work_type, is_peer_reviewed, oa_status, w_id))
                    total_updated += 1
                
                conn.commit()
            else:
                print(f"Error fetching batch: {resp.status_code} {resp.text}")
        except Exception as e:
            print(f"Exception during fetch: {e}")
            
        time.sleep(0.2) # Polite rate limit

    print(f"Successfully updated {total_updated} papers.")
    conn.close()

if __name__ == "__main__":
    main()
