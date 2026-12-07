import requests
import json
import time

def fetch_openalex(query, max_results=10):
    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per-page": max_results,
        "sort": "cited_by_count:desc"
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        results = []
        for work in data.get("results", []):
            title = work.get("title")
            year = work.get("publication_year")
            citations = work.get("cited_by_count")
            abstract_inv = work.get("abstract_inverted_index", {})
            abstract = ""
            if abstract_inv:
                # Reconstruct abstract
                word_index = []
                for word, positions in abstract_inv.items():
                    for pos in positions:
                        word_index.append((pos, word))
                word_index.sort()
                abstract = " ".join([w for p, w in word_index])
            
            results.append({
                "title": title,
                "year": year,
                "citations": citations,
                "abstract": abstract
            })
        return results
    except Exception as e:
        print(f"Error fetching {query}: {e}")
        return []

queries = {
    "XAI_Poverty": "explainable AI poverty OR interpretable machine learning poverty mapping",
    "EnergyPoverty_Satellite": "energy poverty satellite data OR nighttime lights electrification",
    "Bangladesh_Poverty_Satellite": "Bangladesh poverty mapping satellite remote sensing",
    "MultiSource_Satellite_Socio": "multi-source satellite data socioeconomic poverty"
}

all_results = {}
for key, q in queries.items():
    print(f"Fetching for {key}...")
    all_results[key] = fetch_openalex(q, max_results=8)
    time.sleep(1)

with open("openalex_literature.json", "w", encoding="utf-8") as f:
    json.dump(all_results, f, indent=4)
print("Saved to openalex_literature.json")
