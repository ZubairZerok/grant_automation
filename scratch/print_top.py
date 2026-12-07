import json

with open("scratch/top10_by_category.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for cat, ideas in data.items():
    print(f"\n==========================================")
    print(f"CATEGORY: {cat}")
    print(f"==========================================")
    for i, item in enumerate(ideas, 1):
        print(f"\n{i}. [ID: {item['id']}] Feasibility: {item['feasibility']} | Impact: {item['impact']}")
        print(f"   Idea: {item['idea']}")
        print(f"   Target Customers: {item['target_customers']}")
        print(f"   Revenue Model: {item['revenue_model']}")
        if item.get('tech_stack'):
            print(f"   Tech Stack: {item['tech_stack']}")
