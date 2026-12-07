import json
import sqlite3
from pathlib import Path
import os
import re

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
RAW_DATA_DIR = ROOT / "data" / "raw"

def clean_method_name(name):
    """Normalize method and software names."""
    if not name:
        return None
    name = re.sub(r'\[\d+\]', '', name)
    name = re.sub(r'\([A-Za-z]+.*?,\s*\d{4}\)', '', name)
    name = name.strip()
    if len(name) > 60 or " " * 5 in name:
        return None
    name = name.title()
    replacements = {
        "Ggplot2": "ggplot2",
        "Dplyr": "dplyr",
        "Tidyr": "tidyr",
        "Lme4": "lme4",
        "Readr": "readr",
        "Agricolae": "agricolae",
        "Sp": "sp",
        "Raster": "raster",
        "Vegan": "vegan",
        "Spss": "SPSS",
        "Sas": "SAS",
        "R Studio": "R",
        "Microsoft Excel": "Excel",
        "Ms Excel": "Excel",
        "Arcgis": "ArcGIS",
        "Qgis": "QGIS",
        "Anova": "ANOVA",
        "Pca": "PCA",
        "Partial Least Squares": "PLS",
    }
    return replacements.get(name, name)

def normalize_database():
    print("Loading raw OpenAlex data to extract exact funders...")
    paper_funders = {}
    
    for filename in os.listdir(RAW_DATA_DIR):
        if not filename.endswith(".json"):
            continue
        filepath = RAW_DATA_DIR / filename
        with open(filepath, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                for paper in data:
                    paper_id = paper.get("id")
                    if not paper_id:
                        continue
                        
                    funders = set()
                    
                    # Check "funders" array
                    for funder in paper.get("funders") or []:
                        name = funder.get("display_name")
                        if name:
                            funders.add(name)
                            
                    # Check "grants" array
                    for grant in paper.get("grants") or []:
                        name = grant.get("funder_display_name") or grant.get("funder")
                        if name:
                            funders.add(name)
                    
                    if funders:
                        paper_funders[paper_id] = list(funders)
            except Exception as e:
                print(f"Error reading {filename}: {e}")

    print(f"Found true OpenAlex funders for {len(paper_funders)} papers.")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Replacing hallucinated funders with true OpenAlex funders...")
    cursor.execute("DELETE FROM funding_opportunities")
    
    funder_inserts = []
    for paper_id, funders in paper_funders.items():
        for funder in funders:
            funder_inserts.append((paper_id, funder, "Extracted from OpenAlex metadata"))
            
    cursor.executemany(
        "INSERT INTO funding_opportunities (paper_id, funder_name, description) VALUES (?, ?, ?)",
        funder_inserts
    )
    print(f"Inserted {len(funder_inserts)} verified funding records.")

    print("Normalizing statistical methods...")
    cursor.execute("SELECT id, method_name FROM statistical_methods")
    methods = cursor.fetchall()
    
    updates = []
    deletes = []
    for method_id, method_name in methods:
        cleaned = clean_method_name(method_name)
        if cleaned:
            updates.append((cleaned, method_id))
        else:
            deletes.append((method_id,))
            
    cursor.executemany("UPDATE statistical_methods SET method_name = ? WHERE id = ?", updates)
    cursor.executemany("DELETE FROM statistical_methods WHERE id = ?", deletes)
    print(f"Updated {len(updates)} methods, deleted {len(deletes)} invalid method strings.")

    cursor.execute("DELETE FROM business_ideas")
    print("Cleared legacy business_ideas table.")

    conn.commit()
    conn.close()
    print("Normalization complete.")

if __name__ == "__main__":
    normalize_database()
