import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
INTEL_DIR = ROOT / "data" / "intelligence"

def main():
    print(f"Starting Intelligence Import to {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode = WAL")
    
    # Get all JSON files that are actual intelligence dumps, excluding logs
    json_files = list(INTEL_DIR.glob("*_intelligence.json")) + list((INTEL_DIR / "institutes").glob("*_intelligence.json"))
    
    updated_papers = 0
    total_commercial_opps = 0
    total_gaps_found = 0

    print(f"Found {len(json_files)} intelligence files.")

    for filepath in json_files:
        print(f"Processing {filepath.name}...")
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                papers = json.load(f)
        except Exception as e:
            print(f"  Error reading {filepath.name}: {e}")
            continue
            
        for paper in papers:
            pid = paper.get("id")
            if not pid:
                continue
                
            # Check if paper exists
            exists = conn.execute("SELECT 1 FROM papers WHERE id=?", (pid,)).fetchone()
            if not exists:
                continue

            # Update base paper fields
            findings = paper.get("findings", [])
            research_gaps = paper.get("research_gaps", [])
            bangladesh_context = paper.get("bangladesh_context", "")
            pathway = paper.get("research_to_product_pathway", "")
            
            # Serialize arrays to JSON strings
            findings_json = json.dumps(findings) if isinstance(findings, list) else json.dumps([])
            gaps_json = json.dumps(research_gaps) if isinstance(research_gaps, list) else json.dumps([])
            
            # Update papers table
            conn.execute("""
                UPDATE papers 
                SET findings=?, research_gaps=?, bangladesh_context=?, research_to_product_pathway=?
                WHERE id=?
            """, (findings_json, gaps_json, bangladesh_context, pathway, pid))
            
            if isinstance(research_gaps, list) and len(research_gaps) > 0:
                total_gaps_found += len(research_gaps)
            
            # Insert commercialization_opps
            opps = paper.get("commercialization_opportunities", [])
            if isinstance(opps, list):
                for opp in opps:
                    cursor = conn.execute("""
                        INSERT OR IGNORE INTO commercialization_opps 
                        (type, idea, target_customers, revenue_model, tech_stack, feasibility, impact)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        opp.get("type", ""), 
                        opp.get("idea", ""), 
                        opp.get("target_customers", ""), 
                        opp.get("revenue_model", ""), 
                        opp.get("tech_stack", ""), 
                        opp.get("feasibility", ""), 
                        opp.get("impact", "")
                    ))
                    opp_id = cursor.lastrowid
                    if opp_id:
                        conn.execute("INSERT OR IGNORE INTO commercialization_opp_papers (opp_id, paper_id) VALUES (?, ?)", (opp_id, pid))
                    total_commercial_opps += 1
            
            # Insert funding_opportunities
            funds = paper.get("funding_opportunities", [])
            if isinstance(funds, list):
                for fund in funds:
                    if str(fund).strip():
                        conn.execute("INSERT OR IGNORE INTO funding_opportunities (paper_id, funder_name) VALUES (?, ?)", (pid, str(fund).strip()))
                        
            # Insert customer_segments
            segs = paper.get("customer_segments", [])
            if isinstance(segs, list):
                for seg in segs:
                    if str(seg).strip():
                        conn.execute("INSERT OR IGNORE INTO customer_segments (paper_id, description) VALUES (?, ?)", (pid, str(seg).strip()))
            
            updated_papers += 1
            
        conn.commit()

    print("\n--- IMPORT COMPLETE ---")
    print(f"Papers successfully enriched: {updated_papers}")
    print(f"Commercialization Ideas inserted: {total_commercial_opps}")
    print(f"Research Gaps stored: {total_gaps_found}")
    
    conn.close()

if __name__ == "__main__":
    main()
