import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

with open("scratch/livestock_all_ideas_by_type.json", "r", encoding="utf-8") as f:
    all_data = json.load(f)

saas_ideas = all_data.get('SaaS platform', [])
mobile_ideas = all_data.get('Mobile app', [])
data_services = all_data.get('Data service', [])
research_tools = all_data.get('Research tool', [])

print(f"Loaded {len(saas_ideas)} SaaS ideas, {len(mobile_ideas)} Mobile app ideas, {len(data_services)} Data services, {len(research_tools)} Research tools.")

# Let's inspect the top SaaS ideas with high impact & high feasibility
high_impact_saas = [i for i in saas_ideas if i.get('impact') == 'High' and i.get('feasibility') == 'High']
print(f"High impact & High feasibility SaaS ideas: {len(high_impact_saas)}")

# Let's sort them by total citations and paper count
for item in high_impact_saas:
    total_cites = sum(p.get('citations') or 0 for p in item['papers'])
    max_cites = max([p.get('citations') or 0 for p in item['papers']]) if item['papers'] else 0
    item['total_cites'] = total_cites
    item['max_cites'] = max_cites

high_impact_saas.sort(key=lambda x: (x['max_cites'], x['total_cites'], len(x['papers'])), reverse=True)

with open("scratch/top_ranked_saas_livestock.json", "w", encoding="utf-8") as f:
    json.dump(high_impact_saas[:40], f, indent=2, ensure_ascii=False)

print("\n--- TOP 10 HIGH-IMPACT LIVESTOCK SAAS IDEAS (RAW SAMPLES) ---")
for idx, idea in enumerate(high_impact_saas[:10], 1):
    print(f"\n[{idx}] {idea['idea']}")
    print(f"    Target: {idea['target_customers']}")
    print(f"    Revenue: {idea['revenue_model']}")
    print(f"    Tech: {idea['tech_stack']}")
    print(f"    Max Cites: {idea['max_cites']} | Total Papers: {len(idea['papers'])}")
    for p in idea['papers'][:2]:
        print(f"      * ({p['year']}, {p['citations']} cites) {p['title']}")
