import glob
import json
import sqlite3
import os

def check():
    intelligence_dir = "data/intelligence"
    files = glob.glob(os.path.join(intelligence_dir, "*.json")) + glob.glob(os.path.join(intelligence_dir, "institutes", "*.json"))
    # Filter out log files
    files = [f for f in files if not f.endswith("_log.json")]
    
    total_json_papers = 0
    void_json_papers = 0
    parse_errors = 0
    api_errors = 0
    other_errors = 0
    
    for filepath in files:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                papers = json.load(f)
                total_json_papers += len(papers)
                for paper in papers:
                    # check if the paper has an error or is void
                    if "error" in paper or paper.get("summary") == "":
                        void_json_papers += 1
                        err_msg = paper.get("error", "No summary/Empty stub")
                        if "ParseError" in err_msg or "json" in err_msg.lower() or "parser" in err_msg.lower():
                            parse_errors += 1
                        elif "api" in err_msg.lower() or "rate limit" in err_msg.lower():
                            api_errors += 1
                        else:
                            other_errors += 1
        except Exception as e:
            print(f"Error reading {filepath}: {e}")
            
    print("=== JSON FILES ANALYSIS ===")
    print(f"Total Papers in JSON files: {total_json_papers}")
    print(f"Void/Errored Papers in JSON files: {void_json_papers}")
    print(f"  - Parse Errors: {parse_errors}")
    print(f"  - API/Rate Limit Errors: {api_errors}")
    print(f"  - Other/Empty Stubs: {other_errors}")
    
    print("\n=== SQLITE DATABASE ANALYSIS ===")
    conn = sqlite3.connect("database/bau_research.db")
    total_db_papers = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    analyzed_db_papers = conn.execute("SELECT COUNT(*) FROM papers WHERE summary IS NOT NULL AND summary != ''").fetchone()[0]
    blank_db_papers = conn.execute("SELECT COUNT(*) FROM papers WHERE summary IS NULL OR summary = ''").fetchone()[0]
    
    print(f"Total Papers in DB: {total_db_papers}")
    print(f"Analyzed Papers in DB (has summary): {analyzed_db_papers}")
    print(f"Blank/Unanalyzed Papers in DB: {blank_db_papers}")
    conn.close()

if __name__ == "__main__":
    check()
