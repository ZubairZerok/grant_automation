import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open("scratch/top10_by_category.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for cat, ideas in data.items():
    print(f"\n## {cat}")
    for i, item in enumerate(ideas, 1):
        idea = item['idea']
        target = item['target_customers']
        rev = item['revenue_model']
        tech = item.get('tech_stack', '')
        print(f"\n{i}. **{idea}**")
        if target:
            print(f"   - **Target Customers:** {target}")
        if rev:
            print(f"   - **Revenue Model:** {rev}")
        if tech:
            print(f"   - **Tech Stack:** {tech}")
