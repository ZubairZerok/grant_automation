import requests
import json

topics = [
    "Aquaculture Nutrition and Growth",
    "Aquaculture disease management and microbiota",
    "Fisheries and Aquaculture Studies",
    "Reproductive biology and impacts on aquatic species",
    "Fish Ecology and Management Studies",
    "Aquatic Ecosystems and Phytoplankton Dynamics",
    "Marine Bivalve and Aquaculture Studies",
    "Vibrio bacteria research studies",
    "Marine and fisheries research",
    "Seaweed-derived Bioactive Compounds",
    "Crustacean biology and ecology",
    "Coastal wetland ecosystem dynamics",
]

BAU_ROR = "03k5zb271"

results_out = []
for t in topics:
    url = "https://api.openalex.org/topics?search=" + requests.utils.quote(t) + "&per-page=3"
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
        results_out.append({
            "search": t,
            "topic_id": tid,
            "topic_name": best["display_name"],
            "bau_count": count,
        })
        print(f"  {t}  ->  {tid}  [{best['display_name']}]  BAU count: {count}")
    else:
        results_out.append({"search": t, "topic_id": None, "topic_name": "NOT_FOUND", "bau_count": 0})
        print(f"  {t}  ->  NOT FOUND")

print()
print(json.dumps(results_out, indent=2))
