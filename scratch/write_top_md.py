import json

with open("scratch/top10_by_category.json", "r", encoding="utf-8") as f:
    data = json.load(f)

lines = ["# Top 10 Commercialization Ideas by Category\n"]

for cat, ideas in data.items():
    lines.append(f"## Category: {cat}\n")
    for i, item in enumerate(ideas, 1):
        lines.append(f"{i}. **{item['idea']}**")
        if item.get('target_customers'):
            lines.append(f"   - **Target Customers:** {item['target_customers']}")
        if item.get('revenue_model'):
            lines.append(f"   - **Revenue Model:** {item['revenue_model']}")
        if item.get('tech_stack'):
            lines.append(f"   - **Tech Stack:** {item['tech_stack']}")
        lines.append("")

with open("scratch/top_10_output.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print("Successfully wrote scratch/top_10_output.md")
