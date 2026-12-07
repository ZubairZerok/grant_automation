import sqlite3
import json

db_path = r'd:\bau-research-engine\database\bau_research.db'
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row

# Stage 1: Hard Filter via Heuristics
# We want to eliminate bad ideas and find "hidden gems".

negative_keywords = [
    "government", "policy", "ministry", "subsid", "factory", "plant", "manufacturing facility", 
    "heavy machinery", "genetic modification", "clinical trial", "bureaucracy", "regulation",
    "app connecting farmers and buyers", "chatbot", "generic marketplace", "free to use"
]

positive_keywords = [
    "saas", "workflow", "quality-control", "quality control", "post-harvest", "post harvest",
    "supply-chain", "supply chain", "verification", "b2b", "data", "api", "infrastructure software",
    "sensor", "iot", "dashboard", "analytics", "traceability", "cold chain"
]

def filter_ideas():
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, idea, target_customers, revenue_model, tech_stack, feasibility, impact 
        FROM commercialization_opps 
        WHERE feasibility != 'Low' 
          AND idea IS NOT NULL 
          AND idea != ''
    """)
    
    candidates = []
    
    for row in cursor.fetchall():
        text = (row['idea'] + " " + (row['target_customers'] or "") + " " + (row['revenue_model'] or "")).lower()
        
        # Exclude negatives
        if any(nk in text for nk in negative_keywords):
            continue
            
        # We need something that looks like a real business.
        # It shouldn't just be "train farmers" or "sell jam" (unless it's scalable).
        if "training" in text and "software" not in text and "data" not in text:
            continue
        if "jam" in text or "pickle" in text or "juice" in text:
            continue
            
        # Give points for positive keywords
        score = 0
        for pk in positive_keywords:
            if pk in text:
                score += 1
                
        # To avoid dropping too many, let's just keep things that have at least one positive keyword
        # OR look somewhat tech/scalable oriented but without being a generic marketplace.
        if score > 0 or ("platform" in text and "b2b" in text) or "software" in text or "subscription" in text:
            candidates.append(dict(row))
            
    print(f"Total candidates after initial heuristic filter: {len(candidates)}")
    
    # Save the top ones to a JSON file for further inspection by the agent
    with open(r'd:\bau-research-engine\scratch\candidates_stage1.json', 'w', encoding='utf-8') as f:
        json.dump(candidates[:2000], f, indent=2)

filter_ideas()
conn.close()
