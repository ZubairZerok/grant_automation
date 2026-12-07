import sqlite3
import shutil
import os
import re
import argparse
import sys
from collections import Counter

# Set standard output encoding to UTF-8 to prevent console printing crashes
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

DB_PATH = "database/bau_research.db"
BACKUP_PATH = "database/bau_research.db.bak"

# Core mappings for standardization
STANDARD_MAPPINGS = {
    # Software & Tools
    "spss": "SPSS",
    "ibm spss": "SPSS",
    "spss statistics": "SPSS",
    "ibm spss statistics": "SPSS",
    "spss software": "SPSS",
    "spss v.20": "SPSS",
    "spss v.22": "SPSS",
    "spss v.25": "SPSS",
    "spss v20": "SPSS",
    "spss v22": "SPSS",
    "spss v25": "SPSS",
    "spss version 20": "SPSS",
    "spss version 22": "SPSS",
    "spss version 25": "SPSS",
    
    "excel": "Microsoft Excel",
    "microsoft excel": "Microsoft Excel",
    "ms excel": "Microsoft Excel",
    "excel spreadsheet": "Microsoft Excel",
    "excel spreadsheets": "Microsoft Excel",
    "microsoft office excel": "Microsoft Excel",
    
    "stata": "Stata",
    "stata/se": "Stata",
    "stata software": "Stata",
    "stata v.14": "Stata",
    "stata v14": "Stata",
    "stata v.15": "Stata",
    "stata v15": "Stata",
    
    "eviews": "EViews",
    "eviews software": "EViews",
    
    "matlab": "MATLAB",
    "matlab software": "MATLAB",
    
    "python": "Python",
    "python programming language": "Python",
    "r": "R",
    "r programming language": "R",
    "r program": "R",
    "r software": "R",
    
    "arcgis": "ArcGIS",
    "arcmap": "ArcGIS",
    "arcgis pro": "ArcGIS",
    "arcgis software": "ArcGIS",
    
    "qgis": "QGIS",
    "qgis software": "QGIS",
    
    "rstudio": "RStudio",
    "r-studio": "RStudio",
    
    "graphpad prism": "GraphPad Prism",
    "graphpad": "GraphPad Prism",
    "graphpad prism software": "GraphPad Prism",
    
    "minitab": "Minitab",
    "minitab software": "Minitab",
    "mstat-c": "MSTAT-C",
    "mstatc": "MSTAT-C",
    
    "sas": "SAS",
    "sas software": "SAS",
    
    "ncbi blast": "BLAST",
    
    # Common Methods
    "descriptive statistics": "Descriptive statistics",
    "descriptive prevalence estimation": "Descriptive prevalence estimation",
    "frequency distribution": "Frequency distribution",
    "descriptive epidemiology": "Descriptive epidemiology",
    "percentage analysis": "Percentage analysis",
    "gross margin analysis": "Gross margin analysis",
    "prevalence estimation": "Prevalence estimation",
    "feed conversion ratio calculation": "Feed conversion ratio calculation",
    "completely randomized design (crd)": "Completely randomized design (CRD)",
    "completely randomized design": "Completely randomized design",
    "crd": "Completely randomized design (CRD)",
    "one-way anova": "One-way ANOVA",
    "two-way anova": "Two-way ANOVA",
    "anova": "ANOVA",
    "analysis of variance (anova)": "ANOVA",
    "analysis of variance": "ANOVA",
    "multiple linear regression": "Multiple linear regression",
    "benefit-cost ratio (bcr) analysis": "Benefit-cost ratio (BCR) analysis",
    "benefit-cost ratio analysis": "Benefit-cost ratio (BCR) analysis",
    "bcr analysis": "Benefit-cost ratio (BCR) analysis",
    "principal component analysis (pca)": "Principal component analysis (PCA)",
    "principal component analysis": "Principal component analysis (PCA)",
    "pca": "Principal component analysis (PCA)",
    "cost-return analysis": "Cost-return analysis",
    "odds ratio estimation": "Odds ratio estimation",
    "gross return calculation": "Gross return calculation",
    "feed conversion ratio (fcr) calculation": "Feed conversion ratio (FCR) calculation",
    "chi-square test of association": "Chi-square test of association",
    "chi-square test": "Chi-square test",
    "phylogenetic tree reconstruction": "Phylogenetic tree reconstruction",
    "cost-benefit analysis": "Cost-benefit analysis",
    "correlation analysis": "Correlation analysis",
    "binary logistic regression": "Binary logistic regression",
    "net return calculation": "Net return calculation",
}

# Add python libraries and r packages case standardization
PYTHON_LIBS = ["matplotlib", "pandas", "numpy", "seaborn", "scipy", "statsmodels", "scikit-learn", 
               "biopython", "geopandas", "opencv-python", "scikit-bio", "networkx", "rasterio", 
               "scikit-image", "plotly", "xarray", "linearmodels", "scikit-allel", "tensorflow", 
               "ete3", "keras", "xgboost", "shapely", "nltk", "spectral", "torch", "pydea", 
               "torchvision", "pysam", "pingouin", "pillow", "semopy", "lifelines", "pytorch", 
               "pymc", "openpyxl", "lightgbm", "folium", "sympy", "requests"]

R_PACKAGES = ["ggplot2", "dplyr", "stats", "tidyr", "emmeans", "agricolae", "readr", "car", "lme4", 
              "nlme", "epiR", "tidyverse", "janitor", "readxl", "lmtest", "ape", "psych", "survival", 
              "sandwich", "multcomp", "MASS", "sf", "seqinr", "broom", "vegan", "Biostrings", 
              "epitools", "binom", "forecast", "FSA", "phangorn", "caret", "adegenet", "survey", 
              "metafor", "pegas", "bibliometrix", "raster", "stringr", "meta"]

# Build standardized lowercase maps
PYTHON_LIBS_MAP = {lib.lower(): lib for lib in PYTHON_LIBS}
R_PACKAGES_MAP = {pkg.lower(): pkg for pkg in R_PACKAGES}


def clean_name(name, category):
    # Trim, strip quotes
    name = name.strip().strip("'\"").strip()
    # Replace multiple spaces with a single space
    name = re.sub(r'\s+', ' ', name)
    
    # Fix common encoding character replacement  or invalid symbols in descriptive statistics
    name = re.sub(r'[\ufffd\u00ef\u00bf\u00bd]+', '±', name)
    # E.g. descriptive statistics (mean ± standard deviation)
    # Sometimes it is "mean ± standard deviation" or "mean ± standard error"
    name = name.replace('mean standard deviation', 'mean ± standard deviation')
    name = name.replace('mean standard error', 'mean ± standard error')
    
    name_lower = name.lower()
    
    # Check manual map
    if name_lower in STANDARD_MAPPINGS:
        return STANDARD_MAPPINGS[name_lower]
        
    # Python lib lowercase standardization
    if category == 'python_lib' and name_lower in PYTHON_LIBS_MAP:
        return PYTHON_LIBS_MAP[name_lower]
        
    # R package case standardization
    if category == 'r_package' and name_lower in R_PACKAGES_MAP:
        return R_PACKAGES_MAP[name_lower]
        
    # If it is SPSS, Excel, Stata, etc., standardise even if not in standard map exactly
    if 'spss' in name_lower:
        return 'SPSS'
    if 'excel' in name_lower and 'microsoft' not in name_lower:
        return 'Microsoft Excel'
    if name_lower == 'stata':
        return 'Stata'
    if name_lower == 'r' and category == 'software':
        return 'R'
    if name_lower == 'python' and category == 'software':
        return 'Python'
    if name_lower == 'arcgis':
        return 'ArcGIS'
    if name_lower == 'qgis':
        return 'QGIS'
        
    # Capitalize first letter of normal methods if they are all lowercase
    if len(name) > 0 and name[0].islower() and category in ['method', 'other', 'ai_ml', 'gis']:
        return name[0].upper() + name[1:]
        
    return name


def is_noise(name, category):
    name_lower = name.strip().lower()
    
    # Empty or too short
    if not name_lower or len(name_lower) < 2:
        return True
        
    # Numeric values are noise
    if name_lower.isdigit() or re.match(r'^\d+(\.\d+)?\s*(ml|w|v|v/v|v\s*v|db|%|h|hz|ah|g|kg|m|cm|mm|c)?$', name_lower):
        return True
        
    # Exact matches for noise phrases
    exact_noise = {
        'none', 'none reported', 'none used', 'not applicable', 'not used', 'not central', 'not reported', 'n/a', 'na',
        'not applicable to this study', 'not applicable in this study', 'not applicable; no gis or remote sensing component',
        'not applicable to the core study', 'none used in this study', 'none used in the study', 'none reported in the study',
        'none reported in the abstract', 'none used in the abstract', 'not used in this study', 'not used in the study',
        'not central to this study', 'not central to the study', 'not reported in the study', 'not reported in the abstract',
        'none explicitly used', 'none explicitly reported', 'no explicit gis or remote sensing reported',
        'no gis or remote sensing component', 'no gis or remote sensing component reported', 'no explicit gis/remote sensing reported',
        'not central to study', 'not central to the study.', 'none explicitly indicated'
    }
    if name_lower in exact_noise:
        return True
        
    # Starts with checks
    starts_with_noise = (
        'no ai/ml', 'no ai', 'no ml', 'no gis', 'no remote', 'no explicit', 'no advanced', 'no machine learning',
        'no deep learning', 'no artificial intelligence', 'no neural', 'no statistical', 'no quantitative',
        'no qualitative', 'no particular', 'no specific', 'no other', 'no direct', 'no formal', 'not reported',
        'not used', 'not central', 'not mentioned', 'not explicitly', 'not employed', 'not required',
        'none reported', 'none used', 'none explicitly', 'none analyzed', 'likely discussion', 'likely quantitative',
        'likely descriptive', 'likely use', 'likely tabulation', 'likely presence', 'likely reported', 'likely common',
        'likely indicators', 'likely synthesis', 'likely tabulation', 'likely parasitol', 'likely analysis',
        'if source', 'potential downstream', 'feed proximate', 'standard meat', 'core underlying', 'feed proximate analysis',
        'applicable:', 'applicable :', 'no advanced ai/ml', 'no artificial intelligence/machine learning',
        'no explicit ai/ml', 'no machine learning or artificial intelligence', 'no neural network', 'no deep learning or machine learning'
    )
    if name_lower.startswith(starts_with_noise):
        return True
        
    # Check start and contents dynamically
    if name_lower.startswith('no '):
        if any(w in name_lower for w in ['reported', 'used', 'explicitly', 'component', 'methods', 'techniques', 'study', 'paper', 'abstract', 'original', 'indicator', 'indicat', 'indicated', 'indicated.']):
            return True
            
    if name_lower.startswith('not '):
        if any(w in name_lower for w in ['applicable', 'used', 'central', 'reported', 'mentioned', 'explicitly', 'employed', 'required', 'study', 'paper', 'abstract', 'core']):
            return True

    if name_lower.startswith('none '):
        if any(w in name_lower for w in ['reported', 'used', 'explicitly', 'analyzed', 'study', 'paper', 'abstract']):
            return True

    # Contains checks
    contains_noise = [
        'no ai/ml', 'no gis', 'no remote sensing', 'not applicable', 'none reported',
        'no explicit', 'no advanced', 'not reported', 'none used', 'not used', 'not central'
    ]
    if any(cn in name_lower for cn in contains_noise):
        return True
        
    # Text length sentences
    if len(name) > 80:
        if len(name.split()) > 6:
            return True
            
    return False


def main():
    parser = argparse.ArgumentParser(description="Clean and deduplicate statistical_methods table.")
    parser.add_argument("--dry-run", action="store_true", help="Perform a dry run without modifying the database.")
    args = parser.parse_args()

    if not os.path.exists(DB_PATH):
        print(f"Error: Database file '{DB_PATH}' not found!")
        return

    # Backup first
    if not args.dry_run:
        print(f"Creating backup of database at: {BACKUP_PATH}...")
        shutil.copy2(DB_PATH, BACKUP_PATH)
        print("Backup created successfully.")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Load all rows
    print("Reading data from statistical_methods table...")
    cursor.execute("SELECT id, paper_id, category, method_name FROM statistical_methods")
    rows = cursor.fetchall()
    print(f"Loaded {len(rows)} records.")

    # Process and filter
    processed_rows = []
    noise_count = 0
    clean_count = 0
    noise_examples = []
    
    for rid, paper_id, category, name in rows:
        if is_noise(name, category):
            noise_count += 1
            if len(noise_examples) < 20:
                noise_examples.append(name)
        else:
            cleaned_name = clean_name(name, category)
            processed_rows.append((paper_id, category, cleaned_name))
            clean_count += 1

    print(f"\nFiltering complete:")
    print(f"  Total records loaded: {len(rows)}")
    print(f"  Rows identified as noise (deleted): {noise_count}")
    print(f"  Rows cleaned & kept: {clean_count}")

    print("\nExamples of deleted noise rows:")
    for ex in noise_examples[:15]:
        print(f"  - {ex}")

    # Compute frequencies of cleaned names to identify 1-time used items
    print("\nAnalyzing frequencies of cleaned items...")
    # Group by name + category to see how many times each unique item is used
    counts = Counter((name, category) for _, category, name in processed_rows)
    print(f"  Total unique cleaned items before frequency filter: {len(counts)}")
    
    # Filter out items with global count = 1
    final_rows = []
    removed_1_time_count = 0
    removed_1_time_examples = []
    
    for paper_id, category, name in processed_rows:
        if counts[(name, category)] > 1:
            final_rows.append((paper_id, category, name))
        else:
            removed_1_time_count += 1
            if len(removed_1_time_examples) < 15:
                removed_1_time_examples.append(name)

    # Let's count final unique items
    final_counts = Counter((name, category) for _, category, name in final_rows)
    
    print(f"\nFrequency filtering (COUNT > 1) complete:")
    print(f"  Rows removed because item is used only 1 time globally: {removed_1_time_count}")
    print(f"  Final rows to save in database: {len(final_rows)}")
    print(f"  Final unique items (methods/tools) in database: {len(final_counts)}")
    
    print("\nExamples of items removed because they were used only once globally:")
    for ex in removed_1_time_examples[:15]:
        print(f"  - {ex}")

    print("\nTop 15 final items after cleanup:")
    top_final = sorted(final_counts.items(), key=lambda x: x[1], reverse=True)[:15]
    for (name, cat), count in top_final:
        print(f"  - {name} ({cat}) - x{count}")

    if args.dry_run:
        print("\nDry run mode: No changes made to the database.")
        conn.close()
        return

    # Actually execute writing changes
    print("\nApplying changes to the database...")
    try:
        # Delete all records from statistical_methods
        cursor.execute("DELETE FROM statistical_methods")
        
        # Insert cleaned and filtered records
        # Reset AUTOINCREMENT just in case
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='statistical_methods'")
        
        cursor.executemany("""
            INSERT INTO statistical_methods (paper_id, category, method_name)
            VALUES (?, ?, ?)
        """, final_rows)
        
        conn.commit()
        print("Changes successfully written and committed to database.")
    except Exception as e:
        conn.rollback()
        print(f"Error occurred: {e}. Rollback executed.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
