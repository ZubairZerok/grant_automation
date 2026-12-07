import sqlite3
import json

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

searches = {
    "Rumen & Feed Formulation": ["rumen", "gas production", "feed formulation", "urea molasses", "in vitro gas"],
    "Vaccine & Sero-Surveillance": ["vaccine", "antibody", "fmd", "ppr", "newcastle", "anthrax", "seroprevalence"],
    "Dairy Mastitis & SCC": ["mastitis", "somatic cell", "milk quality", "subclinical mastitis", "california mastitis"],
    "Poultry Management & Broiler": ["broiler", "layer", "feed conversion", "poultry", "antibiotic-free broiler"],
    "Semen Cryopreservation & AI": ["semen", "sperm", "cryopreservation", "artificial insemination", "motility", "acrosome"],
    "Goat & Black Bengal Breeding": ["black bengal", "goat", "prolificacy", "sheep", "litter size"],
    "Antimicrobial Resistance & Food Safety": ["antimicrobial resistance", "antibiotic residue", "salmonella", "escherichia coli", "amr"],
    "Silage & Tropical Forage": ["silage", "flieg", "fodder", "napier", "straw", "fermentation"],
    "Heat Stress & THI": ["heat stress", "temperature humidity index", "climate change livestock", "cortisol", "thermal stress"],
    "Livestock Weight & Marketplaces": ["body weight", "morphometric", "carcass", "live weight", "market linkage"]
}

results = {}
for theme, kws in searches.items():
    where_clauses = " OR ".join(["p.title LIKE ?" for _ in kws])
    params = [f"%{kw}%" for kw in kws]
    
    query = f"""
        SELECT p.id, p.title, p.year, p.citations, p.topic_slug, p.bangladesh_context,
               GROUP_CONCAT(a.name, ', ') as authors
        FROM papers p
        LEFT JOIN paper_authors pa ON p.id = pa.paper_id
        LEFT JOIN authors a ON pa.author_id = a.id
        WHERE ({where_clauses})
        GROUP BY p.id
        ORDER BY p.citations DESC
        LIMIT 5
    """
    rows = c.execute(query, params).fetchall()
    results[theme] = [dict(r) for r in rows]

print("Found evidence papers for all 10 themes:")
for theme, papers in results.items():
    print(f"\n--- {theme} ({len(papers)} papers) ---")
    for p in papers[:2]:
        print(f"  [{p['year']} | {p['citations']} cites] {p['title']}")
        print(f"    Authors: {p['authors']}")

with open("scratch/livestock_evidence_papers.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
