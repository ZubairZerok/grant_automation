"""
crawler/discover_new_topics.py
==============================
Discovers OpenAlex topic IDs for all 43 new BAU topics.

For each topic name, queries OpenAlex Topics API, takes the best match,
then verifies the BAU paper count at that topic ID.

Outputs a JSON registry suitable for pasting into engine/topics.py.

Usage:
    python crawler/discover_new_topics.py
    python crawler/discover_new_topics.py --out discovered_ids.json
"""

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import requests

BAU_ROR = "03k5zb271"
USER_AGENT = "BAU-Research-Engine/1.0 (mailto:research@bau.edu.bd)"

# ── 43 new topics with expected paper counts and group assignments ──────────
NEW_TOPICS = [
    # Group A — Economics & Social Sciences
    {"name": "Agricultural Economics and Practices",         "slug": "agri_economics",    "expected": 322, "group": "A"},
    {"name": "Child Nutrition and Water Access",             "slug": "child_nutrition",    "expected": 89,  "group": "A"},
    {"name": "Microfinance and Financial Inclusion",         "slug": "microfinance",       "expected": 74,  "group": "A"},
    {"name": "Agricultural risk and resilience",             "slug": "agri_risk",          "expected": 60,  "group": "A"},
    {"name": "COVID-19 Pandemic Impacts",                    "slug": "covid_impacts",      "expected": 54,  "group": "A"},
    {"name": "Energy, Environment, Economic Growth",         "slug": "energy_econ",        "expected": 39,  "group": "A"},
    {"name": "Efficiency Analysis Using DEA",                "slug": "dea_efficiency",     "expected": 36,  "group": "A"},
    {"name": "Food Security and Health in Diverse Populations", "slug": "food_security",   "expected": 35,  "group": "A"},
    {"name": "Innovation and Socioeconomic Development",     "slug": "innovation_socio",   "expected": 25,  "group": "A"},
    {"name": "Economics of Agriculture and Food Markets",    "slug": "agri_food_econ",     "expected": 24,  "group": "A"},
    {"name": "Water-Energy-Food Nexus Studies",              "slug": "wef_nexus",          "expected": 21,  "group": "A"},

    # Group B — Agri-Engineering & Environment
    {"name": "Irrigation Practices and Water Management",   "slug": "irrigation_water",   "expected": 89,  "group": "B"},
    {"name": "Smart Agriculture and AI",                    "slug": "smart_agri",         "expected": 53,  "group": "B"},
    {"name": "Spectroscopy and Chemometric Analyses",       "slug": "spectroscopy",       "expected": 41,  "group": "B"},
    {"name": "Innovations in Aquaponics and Hydroponics Systems", "slug": "aquaponics",   "expected": 41,  "group": "B"},
    {"name": "Wastewater Treatment and Reuse",              "slug": "wastewater",         "expected": 35,  "group": "B"},
    {"name": "Anaerobic Digestion and Biogas Production",   "slug": "biogas",             "expected": 34,  "group": "B"},
    {"name": "Water resources management and optimization", "slug": "water_resources",    "expected": 29,  "group": "B"},
    {"name": "Flood Risk Assessment and Management",        "slug": "flood_risk",         "expected": 27,  "group": "B"},
    {"name": "Greenhouse Technology and Climate Control",   "slug": "greenhouse",         "expected": 27,  "group": "B"},
    {"name": "Nanoparticles: synthesis and applications",   "slug": "nanoparticles",      "expected": 26,  "group": "B"},
    {"name": "Soil Mechanics and Vehicle Dynamics",         "slug": "soil_mechanics",     "expected": 22,  "group": "B"},
    {"name": "Soil and Unsaturated Flow",                   "slug": "soil_flow",          "expected": 19,  "group": "B"},
    {"name": "Biochemical Analysis and Sensing Techniques", "slug": "biochem_sensing",    "expected": 17,  "group": "B"},
    {"name": "Agricultural Engineering and Mechanization",  "slug": "agri_engineering",   "expected": 17,  "group": "B"},
    {"name": "Water Quality Monitoring Technologies",       "slug": "water_quality",      "expected": 17,  "group": "B"},
    {"name": "Hydrology and Watershed Management Studies",  "slug": "hydrology",          "expected": 16,  "group": "B"},
    {"name": "Municipal Solid Waste Management",            "slug": "solid_waste",        "expected": 16,  "group": "B"},

    # Group C — Livestock Big (top 3 by paper count)
    {"name": "Animal Nutrition and Physiology",             "slug": "animal_nutrition",   "expected": 294, "group": "C"},
    {"name": "Livestock Management and Performance Improvement", "slug": "livestock_mgmt","expected": 226, "group": "C"},
    {"name": "Livestock and Poultry Management",            "slug": "livestock_poultry",  "expected": 202, "group": "C"},

    # Group D — Livestock Remaining
    {"name": "Genetic and phenotypic traits in livestock",  "slug": "livestock_genetics", "expected": 197, "group": "D"},
    {"name": "Meat and Animal Product Quality",             "slug": "meat_quality",       "expected": 171, "group": "D"},
    {"name": "Reproductive Physiology in Livestock",        "slug": "repro_physiology",   "expected": 105, "group": "D"},
    {"name": "Ruminant Nutrition and Digestive Physiology", "slug": "ruminant_nutrition", "expected": 89,  "group": "D"},
    {"name": "Reproductive Biology and Fertility",          "slug": "repro_fertility",    "expected": 69,  "group": "D"},
    {"name": "Sperm and Testicular Function",               "slug": "sperm_testicular",   "expected": 62,  "group": "D"},
    {"name": "Effects of Environmental Stressors on Livestock", "slug": "livestock_stress","expected": 36, "group": "D"},
    {"name": "Livestock Farming and Management",            "slug": "livestock_farming",  "expected": 36,  "group": "D"},
    {"name": "Animal Behavior and Welfare Studies",         "slug": "animal_welfare",     "expected": 26,  "group": "D"},
    {"name": "Rabbits: Nutrition, Reproduction, Health",    "slug": "rabbit_research",    "expected": 18,  "group": "D"},
]


def search_topic(name: str) -> dict | None:
    """Search OpenAlex Topics API for a topic name. Returns best match or None."""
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
    """Count BAU papers with a given OpenAlex topic ID."""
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="discovered_ids.json", help="Output file")
    args = parser.parse_args()

    results = []
    not_found = []

    print(f"\n{'='*70}")
    print(f"Discovering OpenAlex topic IDs for {len(NEW_TOPICS)} topics")
    print(f"{'='*70}\n")

    for i, topic in enumerate(NEW_TOPICS, 1):
        name = topic["name"]
        slug = topic["slug"]
        group = topic["group"]
        expected = topic["expected"]

        print(f"[{i:02d}/{len(NEW_TOPICS)}] {name}")

        hit = search_topic(name)
        time.sleep(0.3)  # polite rate limiting

        if not hit:
            print(f"         NOT FOUND in OpenAlex")
            not_found.append(slug)
            results.append({
                "slug": slug, "name": name, "group": group,
                "expected": expected, "topic_id": None,
                "openalex_name": "NOT_FOUND", "bau_count": 0
            })
            continue

        topic_id = hit["id"]
        openalex_name = hit.get("display_name", "?")

        # Verify BAU paper count
        count = bau_count(topic_id)
        time.sleep(0.3)

        match_pct = f"{100*count//expected}%" if expected > 0 else "?"
        status = "OK" if count >= expected * 0.5 else "LOW"

        print(f"         -> {topic_id}")
        print(f"            Name: {openalex_name}")
        print(f"            BAU papers: {count} (expected ~{expected}) [{match_pct}] [{status}]")

        results.append({
            "slug": slug,
            "name": name,
            "group": group,
            "expected": expected,
            "topic_id": topic_id,
            "openalex_name": openalex_name,
            "bau_count": count,
            "status": status,
        })

    # Save results
    out_path = ROOT / "data" / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*70}")
    print(f"Discovery complete. Results saved to: {out_path}")
    print(f"  Total topics   : {len(results)}")
    print(f"  Found          : {len([r for r in results if r.get('topic_id')])}")
    print(f"  Not found      : {len(not_found)}")
    if not_found:
        print(f"  Missing slugs  : {', '.join(not_found)}")
    print(f"{'='*70}\n")

    # Also print the topics.py snippet
    print("\n# ===== TOPICS REGISTRY SNIPPET (paste into engine/topics.py) =====\n")
    for r in results:
        if not r.get("topic_id"):
            continue
        print(f"    {{")
        print(f'        "slug": "{r["slug"]}",')
        print(f'        "name": "{r["name"]}",')
        print(f'        "topic_id": "{r["topic_id"]}",')
        print(f'        "expected_count": {r["bau_count"]},')
        print(f'        "group": "{r["group"]}",')
        print(f"    }},")


if __name__ == "__main__":
    main()
