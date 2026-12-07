"""
crawler/discover_efg.py
========================
Discovers OpenAlex topic IDs for Food Engineering (E), Food Safety (F), and Bioinformatics (G) BAU topics.
"""

import json
import time
import requests

BAU_ROR = "03k5zb271"
USER_AGENT = "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"

ADDITIONAL_TOPICS = [
    # Group E — Food Engineering
    {"name": "Food Drying and Modeling", "slug": "food_drying", "expected": 87, "group": "E"},
    {"name": "Food Science and Nutritional Studies", "slug": "food_science", "expected": 67, "group": "E"},
    {"name": "Probiotics and Fermented Foods", "slug": "probiotics", "expected": 54, "group": "E"},
    {"name": "Postharvest Quality and Shelf Life Management", "slug": "postharvest_quality", "expected": 51, "group": "E"},
    {"name": "Food composition and properties", "slug": "food_composition", "expected": 46, "group": "E"},
    {"name": "Phytochemicals and Antioxidant Activities", "slug": "phytochemicals", "expected": 26, "group": "E"},
    {"name": "Natural Antidiabetic Agents Studies", "slug": "antidiabetic_agents", "expected": 26, "group": "E"},
    {"name": "Nanocomposite Films for Food Packaging", "slug": "nanocomposite_packaging", "expected": 24, "group": "E"},
    {"name": "Protein Hydrolysis and Bioactive Peptides", "slug": "protein_hydrolysis", "expected": 23, "group": "E"},
    {"name": "Food Waste Reduction and Sustainability", "slug": "food_waste", "expected": 22, "group": "E"},
    {"name": "Microencapsulation and Drying Processes", "slug": "microencapsulation", "expected": 20, "group": "E"},
    {"name": "Fatty Acid Research and Health", "slug": "fatty_acids", "expected": 19, "group": "E"},
    {"name": "Polysaccharides Composition and Applications", "slug": "polysaccharides", "expected": 19, "group": "E"},
    {"name": "Essential Oils and Antimicrobial Activity", "slug": "essential_oils", "expected": 18, "group": "E"},
    {"name": "Curcumin's Biomedical Applications", "slug": "curcumin_biomedical", "expected": 18, "group": "E"},

    # Group F — Food Safety Management
    {"name": "Salmonella and Campylobacter epidemiology", "slug": "salmonella_campy", "expected": 167, "group": "F"},
    {"name": "Antibiotic Resistance in Bacteria", "slug": "antibiotic_resistance", "expected": 76, "group": "F"},
    {"name": "Food Safety and Hygiene", "slug": "food_safety_hygiene", "expected": 59, "group": "F"},
    {"name": "Identification and Quantification in Food", "slug": "food_quantification", "expected": 47, "group": "F"},
    {"name": "Escherichia coli research studies", "slug": "e_coli_studies", "expected": 34, "group": "F"},
    {"name": "Pesticide Residue Analysis and Safety", "slug": "pesticide_residues", "expected": 28, "group": "F"},
    {"name": "Pesticide Exposure and Toxicity", "slug": "pesticide_toxicity", "expected": 18, "group": "F"},
    {"name": "Antibiotic Use and Resistance", "slug": "antibiotic_use", "expected": 16, "group": "F"},
    {"name": "Listeria monocytogenes in Food Safety", "slug": "listeria_studies", "expected": 16, "group": "F"},

    # Group G — Bioinformatics Engineering
    {"name": "Genetic Mapping and Diversity in Plants and Animals", "slug": "genetic_mapping", "expected": 55, "group": "G"},
    {"name": "Genetic diversity and population structure", "slug": "genetic_diversity", "expected": 37, "group": "G"},
    {"name": "Genomics, phytochemicals, and oxidative stress", "slug": "genomics_phytochemicals", "expected": 23, "group": "G"},
    {"name": "Genomics and Phylogenetic Studies", "slug": "genomics_phylogenetics", "expected": 21, "group": "G"},
    {"name": "CRISPR and Genetic Engineering", "slug": "crispr_genetic", "expected": 21, "group": "G"},
    {"name": "Fungal and yeast genetics research", "slug": "fungal_yeast_genetics", "expected": 17, "group": "G"},
]

def search_topic(name: str) -> dict | None:
    url = "https://api.openalex.org/topics"
    params = {"search": name, "per-page": 5}
    headers = {"User-Agent": USER_AGENT}
    try:
        r = requests.get(url, params=params, headers=headers, timeout=15)
        r.raise_for_status()
        hits = r.json().get("results", [])
        return hits[0] if hits else None
    except Exception as e:
        print(f"    [err] Search failed for '{name}': {e}")
        return None

def bau_count(topic_id: str) -> int:
    url = "https://api.openalex.org/works"
    params = {
        "filter": f"institutions.ror:{BAU_ROR},primary_topic.id:{topic_id}",
        "per_page": 1,
    }
    headers = {"User-Agent": USER_AGENT}
    try:
        r = requests.get(url, params=params, headers=headers, timeout=15)
        r.raise_for_status()
        return r.json().get("meta", {}).get("count", 0)
    except Exception as e:
        print(f"    [err] Count failed for {topic_id}: {e}")
        return 0

def main():
    results = []
    print(f"Discovering topic IDs for {len(ADDITIONAL_TOPICS)} topics...")
    for i, topic in enumerate(ADDITIONAL_TOPICS, 1):
        name = topic["name"]
        slug = topic["slug"]
        group = topic["group"]
        expected = topic["expected"]

        print(f"[{i:02d}/{len(ADDITIONAL_TOPICS)}] {name}")
        hit = search_topic(name)
        time.sleep(0.3)

        if not hit:
            print("         NOT FOUND")
            continue

        topic_id = hit["id"]
        openalex_name = hit.get("display_name", "?")
        count = bau_count(topic_id)
        time.sleep(0.3)

        print(f"         -> {topic_id} ({openalex_name}) BAU count: {count} (expected ~{expected})")
        results.append({
            "slug": slug,
            "name": name,
            "group": group,
            "topic_id": topic_id,
            "expected_count": count
        })

    with open("data/discovered_efg.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print("\n# Registry Snippet:")
    for r in results:
        print(f"    {{")
        print(f'        "slug": "{r["slug"]}",')
        print(f'        "name": "{r["name"]}",')
        print(f'        "topic_id": "{r["topic_id"]}",')
        print(f'        "expected_count": {r["expected_count"]},')
        print(f'        "group": "{r["group"]}",')
        print(f"    }},")

if __name__ == "__main__":
    main()
