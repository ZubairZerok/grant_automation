import json

with open(r'd:\bau-research-engine\scratch\top_100_ideas.json', 'r', encoding='utf-8') as f:
    ideas = json.load(f)

# Sort by score just in case
ideas.sort(key=lambda x: x['score'], reverse=True)

with open(r'd:\bau-research-engine\scratch\top_30_formatted.txt', 'w', encoding='utf-8') as f:
    for i, idea in enumerate(ideas[:30]):
        f.write(f"--- Rank {i+1} (Score: {idea['score']}, ID: {idea['id']}) ---\n")
        f.write(f"Idea: {idea['idea']}\n")
        f.write(f"Customers: {idea['target_customers']}\n")
        f.write(f"Revenue: {idea['revenue_model']}\n")
        f.write(f"Tech Stack: {idea['tech_stack']}\n")
        f.write(f"Feasibility: {idea['feasibility']}, Impact: {idea['impact']}\n\n")
