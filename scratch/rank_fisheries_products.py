import os
import sqlite3
import json
import requests
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Get curated domain products
cur.execute("SELECT * FROM research_products WHERE domain_id = 'dom_aquaculture'")
curated_products = cur.fetchall()

# Get top commercialization opportunities with papers and metrics
cur.execute("""
    SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.feasibility, co.impact, co.tech_stack,
           p.title, p.year, p.citations, p.topic_slug, p.research_to_product_pathway, p.bangladesh_context
    FROM commercialization_opps co
    JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
    JOIN papers p ON cop.paper_id = p.id
    WHERE (p.topic_slug IN (
        SELECT slug FROM topics 
        WHERE name LIKE '%fish%' OR name LIKE '%aqua%' OR name LIKE '%marine%' 
           OR slug LIKE '%fish%' OR slug LIKE '%aqua%' OR group_code = 'aqua'
    ) OR p.title LIKE '%fish%' OR p.title LIKE '%aqua%' OR p.title LIKE '%shrimp%' 
    OR p.title LIKE '%tilapia%' OR p.title LIKE '%pangasius%' OR p.title LIKE '%chitosan%'
    OR p.title LIKE '%mola%' OR p.title LIKE '%vibrio%')
    AND co.feasibility = 'High'
    ORDER BY p.citations DESC
    LIMIT 25
""")
opps = cur.fetchall()

data_summary = []
for p in curated_products:
    cur.execute("SELECT * FROM research_modules WHERE product_id = ?", (p['id'],))
    mods = cur.fetchall()
    mod_list = []
    for m in mods:
        cur.execute("SELECT * FROM research_features WHERE module_id = ?", (m['id'],))
        feats = [f['name'] for f in cur.fetchall()]
        mod_list.append({"module": m['name'], "features": feats})

    data_summary.append({
        "category": "Curated Core Product",
        "name": p['name'],
        "short_name": p['short_name'],
        "headline": p['headline'],
        "problem": p['problem_statement'],
        "purpose": p['purpose'],
        "target_users": p['target_users'],
        "revenue_model": p['revenue_model'],
        "modules": mod_list
    })

for o in opps:
    data_summary.append({
        "category": "Commercial Opportunity",
        "type": o['type'],
        "idea": o['idea'],
        "target_customers": o['target_customers'],
        "revenue_model": o['revenue_model'],
        "paper_title": o['title'],
        "citations": o['citations'],
        "year": o['year']
    })

print(f"Data summary items prepared: {len(data_summary)}")

prompt = f"""
You are an elite Chief Product Officer and Aquaculture Venture Builder.
Based on our research engine database containing 31,700+ papers, 66,700+ commercial opportunities, and verified aquaculture field data:

DATA EXTRACT:
{json.dumps(data_summary, indent=2)}

TASK:
Formulate the TOP 5 BEST Fisheries-related Business Products.
The 5 products MUST cover these 5 high-impact domains:
1. AquaBreeder: Fish & Shrimp Broodstock Genetic Management & Hatchery Sex-Typing Platform
2. AquaPatho: Aquatic Multiplex Pathogen Diagnostics & Pond Water Microbiome Intelligence
3. ChitoPure (or ChitoShield): Industrial & Biomedical Chitosan from Shrimp Shell Waste Valorization
4. SynbioFeed (or AquaSyn): Species-Specific Synbiotic & Hydrolyzed Fish Protein Aquafeed Additive Premix
5. NutriFish (or MolaNutra): Small Indigenous Fish Micronutrient Concentrate & Complementary Food Formulation

For EACH of the 5 products, provide:
- Product Name & Category
- Core Value Proposition & Headline
- Unmet Need & Market Opportunity (Bangladesh & Global)
- System Architecture & Core Modules / Specifications
- Research Evidence Base (Paper citations, researchers, proven metrics)
- Target Customers & GTM Strategy
- Revenue Model & Unit Economics (Pricing, margins, CAC/LTV)
- Impact & Viability Score

Provide high-depth, rigorous, professional analysis in Markdown.
"""

headers = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "model": "deepseek/deepseek-chat",
    "messages": [
        {"role": "system", "content": "You are an elite aquaculture biotechnology commercialization strategist."},
        {"role": "user", "content": prompt}
    ],
    "max_tokens": 3000,
    "temperature": 0.2
}

try:
    print("Calling OpenRouter API with deepseek/deepseek-chat...")
    res = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=90)
    res_json = res.json()
    if "choices" in res_json:
        result_text = res_json['choices'][0]['message']['content']
        with open("scratch/top_5_fisheries_products.md", "w", encoding="utf-8") as f:
            f.write(result_text)
        print("Success! Output written to scratch/top_5_fisheries_products.md")
    else:
        print("Error from OpenRouter:", res_json)
except Exception as e:
    print(f"Exception calling OpenRouter: {e}")

conn.close()
