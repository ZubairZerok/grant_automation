import requests
import json

topics = [
    "Helminth infection and control",
    "Virology and Viral Diseases",
    "Milk Quality and Mastitis in Dairy Cows",
    "Brucella: diagnosis, epidemiology, treatment",
    "Microbial infections and disease research",
    "Influenza Virus Research Studies",
    "Animal Disease Management and Epidemiology",
    "Animal Virus Infections Studies",
    "Antimicrobial Resistance in Staphylococcus",
    "Parasite Biology and Host Interactions",
    "Vector-borne infectious diseases",
    "Viral gastroenteritis research and epidemiology",
    "Poxvirus research and outbreaks",
    "Animal health and immunology",
    "Zoonotic diseases and public health",
    "Parasites and Host Interactions",
    "Parasitic Infections and Diagnostics",
    "Tuberculosis Research and Epidemiology",
    "Genetic and Clinical Aspects of Sex Determination and Chromosomal Abnormalities",
    "Mosquito-borne diseases and control",
    "Herpesvirus Infections and Treatments",
    "Bacillus and Francisella bacterial research",
    "SARS-CoV-2 and COVID-19 Research",
    "Hepatitis B Virus Studies",
    "Research on Leishmaniasis Studies",
    "Veterinary Pharmacology and Anesthesia",
    "Viral Infections and Vectors",
    "Toxoplasma gondii Research Studies",
    "Coccidia and coccidiosis research",
    "Comparative Animal Anatomy Studies",
    "Immune Response and Inflammation",
    "Veterinary Medicine and Surgery",
]

BAU_ROR = "03k5zb271"

results_out = []
for t in topics:
    # We search the topic in OpenAlex
    url = "https://api.openalex.org/topics?search=" + requests.utils.quote(t) + "&per-page=3"
    try:
        r = requests.get(url, timeout=15)
        data = r.json()
        hits = data.get("results", [])
        if hits:
            best = hits[0]
            tid = best["id"]
            # Count papers at BAU with this topic
            count_url = (
                "https://api.openalex.org/works"
                "?filter=institutions.ror:" + BAU_ROR
                + ",primary_topic.id:" + tid
                + "&per_page=1"
            )
            cr = requests.get(count_url, timeout=15)
            count = cr.json().get("meta", {}).get("count", 0)
            
            slug = t.lower().replace(" ", "_").replace(":", "").replace("-", "_").replace(",", "")[:30].strip("_")
            
            results_out.append({
                "slug": slug,
                "name": t,
                "topic_id": tid,
                "expected_count": count,
                "group": "H",
            })
            print(f"  {t}  ->  {tid}  [{best['display_name']}]  BAU count: {count}")
        else:
            print(f"  {t}  ->  NOT FOUND")
    except Exception as e:
        print(f"Error on {t}: {e}")

with open("topics_h.txt", "w", encoding="utf-8") as f:
    f.write("    # ─── Group H: Veterinary & Microbiology ───────────────────────────\n")
    for r in results_out:
        f.write("    {\n")
        f.write(f'        "slug": "{r["slug"]}",\n')
        f.write(f'        "name": "{r["name"]}",\n')
        f.write(f'        "topic_id": "{r["topic_id"]}",\n')
        f.write(f'        "expected_count": {r["expected_count"]},\n')
        f.write(f'        "group": "{r["group"]}",\n')
        f.write("    },\n")
