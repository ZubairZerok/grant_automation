import requests
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.topics import TOPICS

existing_names = set(t["name"].lower() for t in TOPICS)
existing_slugs = set(t["slug"] for t in TOPICS)

raw_list = """Mycorrhizal Fungi and Plant Interactions
Plant Stress Responses and Tolerance
Soil Carbon and Nitrogen Dynamics
Heavy metals in environment
Plant tissue culture and regeneration
Agricultural Practices and Plant Genetics
Climate change impacts on agriculture
Arsenic contamination and mitigation
Plant Micronutrient Interactions and Effects
Crop Yield and Soil Fertility
GABA and Rice Research
Plant-Microbe Interactions and Immunity
Agricultural Innovations and Practices
Weed Control and Herbicide Applications
Water Quality and Pollution Assessment
Agricultural pest management studies
Agronomic Practices and Intercropping Systems
Genetics and Plant Breeding
Microplastics and Plastic Pollution
Pharmaceutical and Antibiotic Environmental Impacts
Soybean genetics and cultivation
Environmental Toxicology and Ecotoxicology
Seed and Plant Biochemistry
Plant Pathogens and Fungal Diseases
Allelopathy and phytotoxic interactions
Plant Physiology and Cultivation Studies
Plant responses to water stress
Insect-Plant Interactions and Control
Potato Plant Research
Plant Pathogenic Bacteria Studies
Genetic and Environmental Crop Studies
Seed Germination and Physiology
Garlic and Onion Studies
Insect Pest Control Strategies
Plant Disease Resistance and Genetics
Legume Nitrogen Fixing Symbiosis
Nitrogen and Sulfur Effects on Brassica
Silicon Effects in Agriculture
Plant Molecular Biology Research
Algal biology and biofuel production
Conservation, Biodiversity, and Resource Management
Moringa oleifera research and applications
Composting and Vermicomposting Techniques
Plant Virus Research Studies
Plant Genetic and Mutation Studies
Plant responses to elevated CO2
Banana Cultivation and Research
Plant Growth Enhancement Techniques
Sugarcane Cultivation and Processing
Peanut Plant Research Studies
Agriculture Sustainability and Environmental Impact
Wheat and Barley Genetics and Pathology
Flowering Plant Growth and Cultivation
Botanical Research and Applications
Advances in Cucurbitaceae Research
Pineapple and bromelain studies
Physiological and biochemical adaptations
Plant nutrient uptake and metabolism
Insect behavior and control techniques
Energy and Environment Impacts
Plant Pathogens and Resistance
Plant Water Relations and Carbon Dynamics
Sesame and Sesamin Research
Agriculture, Plant Science, Crop Management
Nematode management and characterization studies
Phosphorus and nutrient management
Nigella sativa pharmacological applications
Agroforestry and silvopastoral systems
Agriculture, Soil, Plant Science
Climate variability and models
Growth and nutrition in plants
Urban Agriculture and Sustainability
Food and Agricultural Sciences
Selenium in Biological Systems
Insect and Pesticide Research
Insect Utilization and Effects
Phytochemistry and biological activity of medicinal plants
Microbial Community Ecology and Physiology
Fungal Plant Pathogen Control
Insect Resistance and Genetics
Fungal Biology and Applications
Salmonella and Campylobacter epidemiology
Antibiotic Resistance in Bacteria
Food Safety and Hygiene
Identification and Quantification in Food
Escherichia coli research studies
Pesticide Residue Analysis and Safety
Pesticide Exposure and Toxicity
Antibiotic Use and Resistance
Listeria monocytogenes in Food Safety"""

import re
topics = []
for line in raw_list.strip().split("\n"):
    if not line.strip(): continue
    # Remove the trailing number and whitespace
    clean_line = re.sub(r'\s+\d+$', '', line).strip()
    if clean_line:
        topics.append(clean_line)

BAU_ROR = "03k5zb271"

results_out = []
for t in topics:
    slug = t.lower().replace(" ", "_").replace(":", "").replace("-", "_").replace(",", "")[:30].strip("_")
    
    if t.lower() in existing_names or slug in existing_slugs:
        print(f"Skipping already existing: {t}")
        continue
        
    url = "https://api.openalex.org/topics?search=" + requests.utils.quote(t) + "&per-page=3"
    try:
        r = requests.get(url, timeout=15)
        data = r.json()
        hits = data.get("results", [])
        if hits:
            best = hits[0]
            tid = best["id"]
            count_url = (
                "https://api.openalex.org/works"
                "?filter=institutions.ror:" + BAU_ROR
                + ",primary_topic.id:" + tid
                + "&per_page=1"
            )
            cr = requests.get(count_url, timeout=15)
            count = cr.json().get("meta", {}).get("count", 0)
            
            results_out.append({
                "slug": slug,
                "name": t,
                "topic_id": tid,
                "expected_count": count,
                "group": "I",
            })
            print(f"  {t}  ->  {tid}  [{best['display_name']}]  BAU count: {count}")
        else:
            print(f"  {t}  ->  NOT FOUND")
    except Exception as e:
        print(f"Error on {t}: {e}")

with open("topics_i.txt", "w", encoding="utf-8") as f:
    f.write("    # ─── Group I: Plant & Environmental Sciences ──────────────────────\n")
    for r in results_out:
        f.write("    {\n")
        f.write(f'        "slug": "{r["slug"]}",\n')
        f.write(f'        "name": "{r["name"]}",\n')
        f.write(f'        "topic_id": "{r["topic_id"]}",\n')
        f.write(f'        "expected_count": {r["expected_count"]},\n')
        f.write(f'        "group": "{r["group"]}",\n')
        f.write("    },\n")

