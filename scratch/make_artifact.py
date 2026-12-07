import json
import os

with open("scratch/top10_by_category.json", "r", encoding="utf-8") as f:
    data = json.load(f)

artifact_dir = r"C:\Users\zubai\.gemini\antigravity-ide\brain\6dc0f9f9-b3c9-41cd-8f0f-2798def6a9dc"
artifact_path = os.path.join(artifact_dir, "top_business_ideas.md")

lines = [
    "# 🚀 Comprehensive Guide: Top 10 Commercialization Ideas by Category\n",
    "> [!NOTE]",
    "> This document provides a detailed breakdown of the **top 10 commercialization opportunities** across 10 major business model categories extracted from academic research. Each entry details the core commercialization idea, target customers, revenue models, technology stack requirements, and feasibility ratings.\n",
    "---\n"
]

for cat, ideas in data.items():
    lines.append(f"# 📂 Category: {cat}\n")
    lines.append(f"Explore the top research-backed opportunities under **{cat}**.\n")
    for i, item in enumerate(ideas, 1):
        idea_title = item['idea'][:90] + "..." if len(item['idea']) > 90 else item['idea']
        lines.append(f"## {i}. {idea_title}\n")
        lines.append(f"- **Opportunity ID:** `{item['id']}`")
        lines.append(f"- **Feasibility Rating:** `{item['feasibility']}`")
        lines.append(f"- **Commercial Impact:** `{item['impact']}`")
        lines.append(f"- **Supporting Research Papers:** `{item['paper_count']}`\n")
        lines.append(f"### 💡 Opportunity Overview")
        lines.append(f"{item['idea']}\n")
        
        if item.get('target_customers'):
            lines.append(f"### 🎯 Target Customers & Buyer Personas")
            lines.append(f"{item['target_customers']}\n")
            
        if item.get('revenue_model'):
            lines.append(f"### 💰 Revenue & Monetization Model")
            lines.append(f"{item['revenue_model']}\n")
            
        if item.get('tech_stack'):
            lines.append(f"### 🛠️ Technology Stack & Execution Requirements")
            lines.append(f"{item['tech_stack']}\n")
            
        lines.append("---\n")

with open(artifact_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"Artifact created at {artifact_path}")
