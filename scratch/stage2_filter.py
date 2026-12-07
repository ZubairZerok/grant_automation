import sqlite3
import json
import re

db_path = r'd:\bau-research-engine\database\bau_research.db'
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row

cursor = conn.cursor()
cursor.execute("""
    SELECT id, idea, target_customers, revenue_model, tech_stack, feasibility, impact 
    FROM commercialization_opps 
    WHERE idea IS NOT NULL AND idea != ''
""")

def score_idea(row):
    text = f"{row['idea']} {row['target_customers'] or ''} {row['revenue_model'] or ''}".lower()
    
    # 1. HARD EXCLUSIONS (return -999)
    # Exclude if it involves government dependency or huge infrastructure
    if re.search(r'\b(government|ministry|policy|subsidies|subsidy|grant funding)\b', text):
        return -999
    if re.search(r'\b(heavy machinery|factory|manufacturing facility|plant)\b', text):
        return -999
    # Generic marketplaces/apps
    if re.search(r'\b(app connecting|marketplace for farmers|platform connecting|ecommerce|e-commerce)\b', text):
        return -999
    if "chatbot" in text or "chat bot" in text:
        return -999
    # Generic training / consulting
    if re.search(r'\b(training program|extension service|train farmers|consulting|advisory)\b', text):
        return -999
    # Too physical or simple food processing unless scalable
    if re.search(r'\b(jam|pickle|juice|bread|biscuit|bakery)\b', text):
        return -999
        
    # 2. SCORING
    score = 0
    
    # B2B software, workflow, data
    if re.search(r'\b(saas|workflow|b2b|api|data as a service|infrastructure software)\b', text):
        score += 50
    if re.search(r'\b(quality-control|quality control|verification|compliance|audit|certification)\b', text):
        score += 40
    if re.search(r'\b(credit risk|portfolio management|insurance|fintech|underwriting)\b', text):
        score += 40
    if re.search(r'\b(post-harvest|post harvest|supply-chain|supply chain|traceability|cold chain|logistics)\b', text):
        score += 30
    if re.search(r'\b(predictive|analytics|dashboard|computer vision|sensor|iot)\b', text):
        score += 20
        
    # Penalize words that often signify generic ideas
    if "platform" in text and "farmers" in text:
        score -= 10
    if "mobile app" in text and "farmers" in text:
        score -= 10
        
    if row['feasibility'] == 'High':
        score += 15
    elif row['feasibility'] == 'Medium':
        score += 5
    elif row['feasibility'] == 'Low':
        score -= 20
        
    return score

candidates = []
for row in cursor.fetchall():
    s = score_idea(row)
    if s > 0:
        d = dict(row)
        d['score'] = s
        candidates.append(d)

# Sort by score descending
candidates.sort(key=lambda x: x['score'], reverse=True)

print(f"Total scored candidates: {len(candidates)}")
with open(r'd:\bau-research-engine\scratch\top_100_ideas.json', 'w', encoding='utf-8') as f:
    json.dump(candidates[:100], f, indent=2)

conn.close()
