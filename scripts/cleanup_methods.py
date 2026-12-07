"""
scripts/cleanup_methods.py
==========================
Phase 1: Deep clean statistical_methods table.
  1. Delete garbage "None reported" / "Not applicable" entries
  2. Normalize duplicate / case-variant names to canonical forms
  3. Delete non-tool entries (reference managers, generic labels)
  4. Fix encoding artifacts (± symbol in method names)

Run: python scripts/cleanup_methods.py
"""

import sqlite3
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA journal_mode = WAL")

before = conn.execute("SELECT COUNT(*) FROM statistical_methods").fetchone()[0]
print(f"[start] Total entries: {before:,}")
for cat in ["method","software","r_package","python_lib","ai_ml","gis","other"]:
    n = conn.execute("SELECT COUNT(*) FROM statistical_methods WHERE category=?", (cat,)).fetchone()[0]
    print(f"  [{cat}]: {n:,}")

# ─── STEP 1: Delete Garbage "None / Not applicable" entries ──────────────
print("\n[step 1] Deleting garbage None/Not-applicable entries...")

# Patterns that indicate LLM returning "nothing found" answers
GARBAGE_PATTERNS = [
    "none reported",
    "none used",
    "none explicitly",
    "none identified",
    "not applicable",
    "not used",
    "not central",
    "not reported",
    "no gis",
    "no ai/ml",
    "no python",
    "no r package",
    "no r library",
    "no explicit gis",
    "no explicit ai",
    "no remote sensing",
    "not explicitly",
    "not likely",
    "not mentioned",
    "not described",
    "not specified",
    "not directly",
    "not stated",
    "none in the",
    "no statistical software",
    "no software",
    "no specific software",
    "none of the",
    "none apparent",
    "habitat suitability",  # not a tool
    "applicable: predictive",  # fragment
    "qpcr instrument",  # not a proper name
    "manual tabulation",  # not a tool
    "manual calculation",
    "microsoft word",  # word processor, not analysis tool
    "mendeley",  # reference manager
    "endnote",   # reference manager
    "zotero",    # reference manager
    "fishbase",  # database, not a tool
    "none used in this",
    "none used in the",
    "none in this",
    "not applicable to",
    "not applicable in",
    "no gis or remote",
    "no ai/ml technique",
    "no ai/ml method",
    "no ai/ml explicitly",
    "no explicit",
    "none were reported",
    "none were used",
]

def is_garbage(name: str) -> bool:
    n = name.lower().strip()
    for pat in GARBAGE_PATTERNS:
        if n.startswith(pat) or pat in n:
            return True
    # Very short fragments that are likely junk
    if len(n) < 3:
        return True
    # Entries that are obviously just English sentences (very long, no proper noun)
    if len(n) > 80 and not any(c.isupper() for c in name[1:]):
        return True
    return False

# Get all distinct names per category for garbage check
deleted_total = 0
for cat in ["gis", "ai_ml", "other", "software", "method", "r_package", "python_lib"]:
    names = conn.execute(
        "SELECT DISTINCT method_name FROM statistical_methods WHERE category=?", (cat,)
    ).fetchall()
    garbage = [n[0] for n in names if is_garbage(n[0])]
    if garbage:
        placeholders = ",".join("?" * len(garbage))
        conn.execute(
            f"DELETE FROM statistical_methods WHERE category=? AND method_name IN ({placeholders})",
            [cat] + garbage
        )
        deleted = conn.total_changes
        deleted_total += deleted
        print(f"  [{cat}] deleted {deleted:,} entries ({len(garbage)} distinct garbage names)")

conn.commit()
print(f"  Total deleted: {deleted_total:,}")

# ─── STEP 2: Normalize duplicate names ───────────────────────────────────
print("\n[step 2] Normalizing duplicate/variant names...")

# Format: (category, list_of_raw_variants, canonical_name)
NORMALIZATIONS = [
    # ── SOFTWARE ──────────────────────────────────────────────────────────
    ("software", ["Excel", "MS Excel", "MS-Excel", "microsoft excel"], "Microsoft Excel"),
    ("software", ["STATA", "stata"], "Stata"),
    ("software", ["Origin", "ORIGIN"], "OriginPro"),
    ("software", ["NCBI BLAST", "BLAST", "ncbi blast"], "NCBI BLAST"),
    ("software", ["ImageJ/Fiji", "ImageJ", "Fiji"], "ImageJ/Fiji"),
    ("software", ["Jupyter Notebook", "jupyter notebook", "Jupyter"], "Jupyter Notebook"),
    ("software", ["OpenCV", "opencv", "OpenCv"], "OpenCV"),
    ("software", ["MEGA", "MEGA X", "MEGA7", "MEGA6", "MEGA5"], "MEGA"),
    ("software", ["R", "R software", "R statistical software", "R programming", "R language",
                   "R environment", "R Studio", "RStudio"], "R Statistical Software"),
    ("software", ["Python", "Python 3", "Python 2", "python", "Python programming"], "Python"),
    ("software", ["GraphPad Prism", "GraphPad", "Graph Pad Prism"], "GraphPad Prism"),
    ("software", ["Design-Expert", "Design Expert", "DesignExpert"], "Design-Expert"),
    ("software", ["SPSS Statistics", "IBM SPSS", "IBM SPSS Statistics", "spss", "SPSS Statistics 20",
                   "SPSS Statistics 21", "SPSS Statistics 22", "SPSS Statistics 23",
                   "SPSS Statistics 24", "SPSS Statistics 25", "SPSS Statistics 26"], "SPSS"),
    ("software", ["SAS System", "SAS/STAT", "SAS Institute"], "SAS"),
    ("software", ["EViews", "Eviews", "EVIEWS"], "EViews"),
    ("software", ["ClustalW", "Clustal W", "ClustalW2", "Clustal Omega"], "ClustalW/Clustal Omega"),
    ("software", ["IQ-TREE", "IQ-TREE 2", "IQTREE", "IQTree"], "IQ-TREE"),
    ("software", ["BEAST", "BEAST 2", "BEAST2"], "BEAST"),
    ("software", ["GenStat", "Genstat"], "GenStat"),
    ("software", ["MSTAT-C", "MSTATC", "Mstat-C"], "MSTAT-C"),
    ("software", ["MATLAB", "Matlab", "matlab"], "MATLAB"),
    ("software", ["STRUCTURE", "Structure", "structure 2.3", "structure 2.3.4"], "STRUCTURE"),
    ("software", ["PhyML", "PHYML", "phyml"], "PhyML"),
    ("software", ["PLINK", "Plink"], "PLINK"),
    ("software", ["Arlequin", "arlequin", "ARLEQUIN"], "Arlequin"),
    ("software", ["GenAlEx", "GENALEX", "Genalex"], "GenAlEx"),
    ("software", ["POPGENE", "Popgene", "PopGene"], "POPGENE"),
    ("software", ["PHYLIP", "Phylip", "phylip"], "PHYLIP"),
    ("software", ["FastQC", "fastqc", "fastQC"], "FastQC"),
    ("software", ["SPAdes", "spades", "Spades"], "SPAdes"),
    ("software", ["MAFFT", "mafft"], "MAFFT"),
    ("software", ["MUSCLE", "muscle"], "MUSCLE"),
    ("software", ["DnaSP", "DNAsp", "dnasp", "DnaSP5", "DnaSP6"], "DnaSP"),
    ("software", ["NTSYSpc", "NTSYS", "NTSYSpc 2.1"], "NTSYSpc"),
    ("software", ["POPGENE32", "POPGENE 1.32"], "POPGENE"),
    ("software", ["BioEdit", "Bioedit", "bioedit"], "BioEdit"),
    ("software", ["Geneious", "GENEIOUS", "Geneious Prime"], "Geneious"),
    ("software", ["NVivo", "NVIVO", "nvivo"], "NVivo"),
    ("software", ["QUAST", "quast"], "QUAST"),
    ("software", ["DNASTAR", "DNAStar", "dnastar"], "DNASTAR"),
    ("software", ["PowerMarker", "powermarker", "POWERMARKER"], "PowerMarker"),
    ("software", ["GENEPOP", "GenePop", "genepop"], "GENEPOP"),
    ("software", ["PAST", "past software"], "PAST"),
    ("software", ["Minitab", "MINITAB", "minitab"], "Minitab"),
    ("software", ["SigmaPlot", "sigmaplot", "SIGMAPLOT", "Sigmaplot 12"], "SigmaPlot"),
    ("software", ["QGIS", "qgis", "QGis"], "QGIS"),
    ("software", ["ArcGIS", "ArcGis", "ARCGIS", "arcgis"], "ArcGIS"),
    ("software", ["Unscrambler", "The Unscrambler", "CAMO Unscrambler"], "Unscrambler"),
    ("software", ["bibliometrix", "bibliometRx"], "bibliometrix"),
    ("software", ["CiteSpace", "Citespace", "VOSviewer", "Vosviewer"], "Bibliometric Software"),

    # ── METHODS ───────────────────────────────────────────────────────────
    ("method", [
        "RCBD", "Randomized complete block design", "randomized complete block design",
        "Randomized Complete Block Design", "Randomized complete block design (RCBD)",
        "Randomized Complete Block Design (RCBD)", "Randomized Complete Block design",
        "Randomized Block Design", "randomized block design", "Randomised Complete Block Design",
        "randomised complete block design", "RCBD design", "RCB design",
        "Randomized complete block (RCB) design", "RCB Design",
    ], "Randomized Complete Block Design (RCBD)"),

    ("method", [
        "CRD", "Completely randomized design", "Completely Randomized Design",
        "completely randomized design", "Completely randomized design (CRD)",
        "Completely Randomized Design (CRD)", "Completely randomized feeding trial design",
        "Completely Randomized Feeding Trial Design",
    ], "Completely Randomized Design (CRD)"),

    ("method", [
        "Descriptive statistics", "descriptive statistics", "Descriptive Statistics",
        "Descriptive statistics (mean ± standard deviation)",
        "Descriptive statistics (mean ± SD)", "Descriptive statistics (mean, SD)",
        "Descriptive statistics (mean ± standard error)",
        "Descriptive statistics (mean, standard deviation)",
        "Descriptive statistics (mean, standard deviation, standard error)",
        "Descriptive statistics (mean ± standard error or standard deviation)",
        "Descriptive statistics (mean ± SE)", "Basic descriptive statistics",
        "Descriptive statistics (mean ± SEM)",
        "Descriptive statistics (mean ± standard deviation or standard error)",
    ], "Descriptive Statistics"),

    ("method", [
        "Principal component analysis", "principal component analysis", "Principal Component Analysis",
        "PCA", "Principal component analysis (PCA)", "principal component analysis (PCA)",
        "Principal Component Analysis (PCA)",
    ], "Principal Component Analysis (PCA)"),

    ("method", [
        "Cluster analysis", "cluster analysis", "Clustering analysis",
        "Cluster Analysis", "Hierarchical cluster analysis",
        "Hierarchical Cluster Analysis", "Ward's cluster analysis",
    ], "Cluster Analysis"),

    ("method", [
        "Correlation", "correlation", "Correlation analysis", "correlation analysis",
        "Pearson correlation", "Pearson correlation analysis", "Pearson's correlation",
        "Pearson correlation coefficient",
    ], "Correlation Analysis"),

    ("method", [
        "ANOVA", "Analysis of variance", "Analysis of Variance", "analysis of variance",
        "Analysis of variance (ANOVA)", "One-way ANOVA", "Two-way ANOVA",
        "One-Way ANOVA", "Two-Way ANOVA",
    ], "Analysis of Variance (ANOVA)"),

    ("method", [
        "Split-plot design", "split-plot design", "split plot design", "Split Plot Design",
        "Split plot", "Split-plot", "Split-Plot Design",
    ], "Split-Plot Design"),

    ("method", [
        "Logistic regression", "Binary logistic regression", "logistic regression",
        "Binary Logistic Regression", "Logit model", "Logit regression",
    ], "Logistic Regression"),

    ("method", [
        "Multiple linear regression", "multiple linear regression", "Multiple Linear Regression",
        "Multiple regression", "Multiple Regression", "OLS regression",
        "Ordinary Least Squares regression",
    ], "Multiple Linear Regression"),

    ("method", [
        "Heritability", "heritability", "Heritability estimation", "Heritability calculation",
        "Broad-sense heritability", "Narrow-sense heritability",
    ], "Heritability Estimation"),

    ("method", [
        "Path coefficient analysis", "path coefficient analysis", "Path Analysis",
        "path analysis", "Path Coefficient Analysis",
    ], "Path Coefficient Analysis"),

    ("method", [
        "Frequency distribution", "frequency distribution", "Frequency Distribution",
        "Frequency analysis", "frequency analysis", "Frequency counts",
        "Frequency and percentage analysis", "Frequency/percentage analysis",
    ], "Frequency Analysis"),

    ("method", [
        "Cost-benefit analysis", "Cost benefit analysis", "Benefit-cost analysis",
        "Benefit cost analysis", "Benefit-Cost Ratio", "Benefit-cost ratio (BCR) analysis",
        "BCR analysis", "Cost-return analysis", "Cost return analysis",
    ], "Cost-Benefit Analysis"),

    ("method", [
        "Regression analysis", "regression analysis", "Linear regression",
        "linear regression", "Simple linear regression", "Simple regression",
        "Regression Analysis",
    ], "Linear Regression"),

    ("method", [
        "Gross margin analysis", "Gross Margin Analysis", "gross margin analysis",
        "Gross return calculation", "Net return calculation", "Net Return Calculation",
    ], "Gross Margin / Net Return Analysis"),

    ("method", [
        "Percentage analysis", "Percentage/proportion analysis", "Proportion/percentage calculation",
        "Percentage and proportion analysis",
    ], "Percentage / Proportion Analysis"),

    ("method", [
        "Chi-square test", "Chi-square test of association", "Chi-square test of independence",
        "chi-square test", "Chi-square", "Chi-Square Test",
        "Pearson chi-square test",
    ], "Chi-Square Test"),

    ("method", [
        "Survival rate calculation", "Survival analysis", "survival analysis",
        "Kaplan-Meier survival analysis",
    ], "Survival Analysis"),

    ("method", [
        "Feed conversion ratio calculation", "Feed conversion ratio (FCR) calculation",
        "FCR calculation", "Feed Conversion Ratio",
    ], "Feed Conversion Ratio (FCR)"),

    ("method", [
        "Specific growth rate (SGR) calculation", "SGR calculation", "Specific Growth Rate",
        "Specific growth rate calculation",
    ], "Specific Growth Rate (SGR)"),

    ("method", [
        "Multiple sequence alignment", "Sequence alignment", "sequence alignment",
        "Pairwise sequence alignment",
    ], "Sequence Alignment"),

    ("method", [
        "Phylogenetic tree reconstruction", "Phylogenetic analysis", "Phylogenetic tree construction",
        "Maximum likelihood phylogenetic analysis", "Bayesian phylogenetic analysis",
        "Neighbor-joining tree", "NJ tree construction",
    ], "Phylogenetic Analysis"),

    ("method", [
        "Technical efficiency estimation", "Data envelopment analysis", "DEA",
        "Stochastic frontier analysis", "SFA",
    ], "Efficiency Analysis (DEA/SFA)"),

    ("method", [
        "Narrative evidence synthesis", "Narrative literature synthesis", "Literature synthesis",
        "Systematic review", "Systematic literature review", "Meta-analysis",
        "Narrative review",
    ], "Literature Review / Meta-analysis"),

    # ── PYTHON LIBRARIES ──────────────────────────────────────────────────
    ("python_lib", ["Biopython", "biopython", "BioPython"], "Biopython"),
    ("python_lib", ["pytorch", "PyTorch", "torch", "Torch"], "PyTorch"),
    ("python_lib", ["tensorflow", "TensorFlow", "Tensorflow"], "TensorFlow"),
    ("python_lib", ["keras", "Keras"], "Keras"),
    ("python_lib", ["scikit-learn", "sklearn", "Scikit-learn", "scikit learn", "Sklearn"], "scikit-learn"),
    ("python_lib", ["scikit-image", "skimage", "scikit image"], "scikit-image"),
    ("python_lib", ["scikit-bio", "scikit bio", "skbio"], "scikit-bio"),
    ("python_lib", ["geopandas", "GeoPandas", "geo-pandas"], "GeoPandas"),
    ("python_lib", ["opencv-python", "OpenCV", "cv2", "opencv"], "OpenCV-Python"),
    ("python_lib", ["matplotlib", "Matplotlib", "mpl"], "Matplotlib"),
    ("python_lib", ["pandas", "Pandas"], "Pandas"),
    ("python_lib", ["numpy", "NumPy", "Numpy"], "NumPy"),
    ("python_lib", ["seaborn", "Seaborn", "sns"], "Seaborn"),
    ("python_lib", ["scipy", "SciPy", "Scipy"], "SciPy"),
    ("python_lib", ["statsmodels", "StatsModels", "Statsmodels"], "Statsmodels"),
    ("python_lib", ["xgboost", "XGBoost", "Xgboost"], "XGBoost"),
    ("python_lib", ["lightgbm", "LightGBM", "lightGBM"], "LightGBM"),
    ("python_lib", ["plotly", "Plotly"], "Plotly"),
    ("python_lib", ["networkx", "NetworkX", "network-x"], "NetworkX"),
    ("python_lib", ["nltk", "NLTK"], "NLTK"),
    ("python_lib", ["Pillow", "PIL", "pillow"], "Pillow (PIL)"),
    ("python_lib", ["No Python libraries reported", "None", "none"], None),  # delete

    # ── R PACKAGES ────────────────────────────────────────────────────────
    ("r_package", ["ggplot2", "ggplot", "GGplot2", "GGplot"], "ggplot2"),
    ("r_package", ["dplyr", "Dplyr"], "dplyr"),
    ("r_package", ["vegan", "Vegan"], "vegan"),
    ("r_package", ["lme4", "LME4", "lme4 package"], "lme4"),
    ("r_package", ["ape", "APE", "APE package"], "ape"),
    ("r_package", ["randomForest", "random forest", "Random Forest", "randomForest package"], "randomForest"),
    ("r_package", ["tidyr", "Tidyr"], "tidyr"),
    ("r_package", ["ggmap", "GGmap"], "ggmap"),
    ("r_package", ["lubridate", "Lubridate"], "lubridate"),
    ("r_package", ["stringr", "Stringr"], "stringr"),
    ("r_package", ["car", "CAR", "Car package"], "car"),
    ("r_package", ["MASS", "Mass", "mass"], "MASS"),
    ("r_package", ["nlme", "NLME"], "nlme"),
    ("r_package", ["emmeans", "Emmeans"], "emmeans"),
    ("r_package", ["agricolae", "Agricolae"], "agricolae"),
    ("r_package", ["survival", "Survival"], "survival"),
    ("r_package", ["raster", "Raster"], "raster"),
    ("r_package", ["terra", "Terra"], "terra"),
    ("r_package", ["sp", "SP"], "sp"),
    ("r_package", ["sf", "SF"], "sf"),
    ("r_package", ["tmap", "Tmap"], "tmap"),
    ("r_package", ["ggpubr", "GGpubr", "ggPubr"], "ggpubr"),
    ("r_package", ["reshape2", "Reshape2"], "reshape2"),
    ("r_package", ["corrplot", "Corrplot"], "corrplot"),
    ("r_package", ["pheatmap", "Pheatmap"], "pheatmap"),
    ("r_package", ["e1071", "E1071"], "e1071"),
    ("r_package", ["caret", "Caret"], "caret"),
    ("r_package", ["pwr", "PWR"], "pwr"),
    ("r_package", ["lavaan", "Lavaan"], "lavaan"),
    ("r_package", ["FactoMineR", "factominer", "FactoMiner"], "FactoMineR"),
    ("r_package", ["factoextra", "Factoextra"], "factoextra"),
    ("r_package", ["cluster", "Cluster"], "cluster"),
    ("r_package", ["adegenet", "Adegenet"], "adegenet"),
    ("r_package", ["pegas", "Pegas"], "pegas"),
    ("r_package", ["hierfstat", "Hierfstat"], "hierfstat"),
    ("r_package", ["poppr", "Poppr"], "poppr"),
    ("r_package", ["FSA", "fsa"], "FSA"),
    ("r_package", ["meta", "Meta"], "meta"),
    ("r_package", ["metafor", "Metafor"], "metafor"),
    ("r_package", ["bibliometrix", "Bibliometrix"], "bibliometrix"),
    ("r_package", ["survey", "Survey"], "survey"),
    ("r_package", ["data.table", "Data.Table"], "data.table"),
    ("r_package", ["zoo", "Zoo"], "zoo"),
    ("r_package", ["tseries", "Tseries"], "tseries"),
    ("r_package", ["plm", "PLM"], "plm"),
    ("r_package", ["AER", "aer"], "AER"),
    ("r_package", ["Hmisc", "HMISC", "hmisc"], "Hmisc"),
    ("r_package", ["scales", "Scales"], "scales"),
    ("r_package", ["fishmethods", "FishMethods"], "fishmethods"),
    ("r_package", ["minpack.lm", "minpack"], "minpack.lm"),
    ("r_package", ["rstatix", "Rstatix"], "rstatix"),
    ("r_package", ["DescTools", "desctools"], "DescTools"),

    # ── AI/ML ─────────────────────────────────────────────────────────────
    ("ai_ml", ["machine learning", "Machine learning", "Machine Learning (ML)"], "Machine Learning"),
    ("ai_ml", ["deep learning", "Deep learning", "Deep Learning (DL)"], "Deep Learning"),
    ("ai_ml", ["random forest", "Random forest", "Random Forest (RF)"], "Random Forest"),
    ("ai_ml", ["artificial intelligence", "Artificial intelligence", "AI"], "Artificial Intelligence"),
    ("ai_ml", ["Hierarchical clustering", "hierarchical clustering", "hierarchical cluster analysis"], "Hierarchical Clustering"),
    ("ai_ml", ["Phylogenetic clustering", "phylogenetic clustering"], "Phylogenetic Clustering"),
    ("ai_ml", ["Unsupervised clustering", "unsupervised clustering", "k-means clustering", "K-means clustering"], "Unsupervised Clustering"),
    ("ai_ml", ["Bibliometric clustering", "bibliometric clustering", "co-citation clustering"], "Bibliometric Clustering"),
    ("ai_ml", ["Support vector machine", "SVM", "Support Vector Machine"], "Support Vector Machine (SVM)"),
    ("ai_ml", ["Neural network", "neural network", "Artificial neural network", "ANN"], "Neural Networks"),
    ("ai_ml", ["Convolutional neural network", "CNN", "Convolutional Neural Network"], "Convolutional Neural Network (CNN)"),
    ("ai_ml", ["YOLO", "YOLOv5", "YOLOv8"], "YOLO (Object Detection)"),

    # ── GIS ───────────────────────────────────────────────────────────────
    ("gis", ["QGIS", "qgis", "QGis", "QGIS 3"], "QGIS"),
    ("gis", ["ArcGIS", "ArcGis", "ArcGIS Pro", "ESRI ArcGIS"], "ArcGIS"),
    ("gis", ["Google Earth Engine", "Google Earth engine", "GEE"], "Google Earth Engine"),
    ("gis", ["Google Earth", "google earth"], "Google Earth"),
    ("gis", ["Landsat", "Landsat 8", "Landsat-8"], "Landsat"),
    ("gis", ["NDVI", "NDVI analysis"], "NDVI"),
    ("gis", ["Remote sensing", "remote sensing", "Remote Sensing"], "Remote Sensing"),
    ("gis", ["Sentinel", "Sentinel-2", "Sentinel 2", "Sentinel-1"], "Sentinel"),
    ("gis", ["GPS", "GPS data", "GPS tracking"], "GPS"),
    ("gis", ["Hyperspectral imaging", "hyperspectral imaging", "Hyperspectral analysis"], "Hyperspectral Imaging"),
    ("gis", ["GIS", "Geographic Information System"], "GIS"),
    ("gis", ["ENVI", "envi", "ENVI software"], "ENVI"),
    ("gis", ["MapInfo", "mapinfo", "MapInfo Pro"], "MapInfo"),
    ("gis", ["Habitat suitability mapping", "Habitat modeling"], "Habitat Suitability Mapping"),
]

normalized_total = 0
for item in NORMALIZATIONS:
    cat, variants, canonical = item
    if canonical is None:
        # Delete these entries
        placeholders = ",".join("?" * len(variants))
        conn.execute(
            f"DELETE FROM statistical_methods WHERE category=? AND method_name IN ({placeholders})",
            [cat] + variants
        )
        deleted = conn.total_changes
        normalized_total += deleted
        continue
    
    # Normalize: update variants to canonical, excluding the canonical itself
    to_update = [v for v in variants if v != canonical]
    if not to_update:
        continue
    
    for variant in to_update:
        # Check if this variant exists
        exists = conn.execute(
            "SELECT COUNT(*) FROM statistical_methods WHERE category=? AND method_name=?",
            (cat, variant)
        ).fetchone()[0]
        if exists == 0:
            continue
        
        # Check if canonical already exists for these papers
        # Strategy: UPDATE or DELETE if paper already has canonical
        # First update all to canonical (INSERT OR REPLACE won't work on this table)
        # Since there's no unique constraint on (paper_id, category, method_name), just update
        conn.execute(
            "UPDATE statistical_methods SET method_name=? WHERE category=? AND method_name=?",
            (canonical, cat, variant)
        )
        changed = conn.total_changes
        normalized_total += changed

conn.commit()
print(f"  Total normalized/deleted: {normalized_total:,}")

# ─── STEP 3: Fix encoding artifacts ──────────────────────────────────────
print("\n[step 3] Fixing encoding artifacts (±, Unicode issues)...")

# Fix ± symbol encoding issues in method names
rows = conn.execute(
    "SELECT DISTINCT method_name FROM statistical_methods WHERE method_name LIKE '%\xef\xbf\xbd%' OR method_name LIKE '%\ufffd%'"
).fetchall()
print(f"  Found {len(rows)} methods with encoding issues")

# Also fix the specific "mean ± " pattern issues
encoding_fixes = [
    ("Descriptive statistics (mean \ufffd standard deviation)", "Descriptive Statistics"),
    ("Descriptive statistics (mean \ufffd SD)", "Descriptive Statistics"),
    ("Descriptive statistics (mean \ufffd standard error)", "Descriptive Statistics"),
    ("Descriptive statistics (mean \ufffd SE)", "Descriptive Statistics"),
    ("Descriptive statistics (mean \ufffd SEM)", "Descriptive Statistics"),
]
for bad, good in encoding_fixes:
    conn.execute(
        "UPDATE statistical_methods SET method_name=? WHERE method_name LIKE ?",
        (good, f"%{bad[:20]}%")
    )

# General catch-all: any method with the replacement char gets its name cleaned
conn.execute("""
    UPDATE statistical_methods 
    SET method_name = 'Descriptive Statistics'
    WHERE method_name LIKE '%Descriptive statistics%' AND (
        method_name LIKE '%\ufffd%' OR method_name LIKE '%?%standard%'
    )
""")
conn.commit()

# ─── STEP 4: Remove duplicates within same paper ─────────────────────────
print("\n[step 4] Removing duplicate (paper_id, category, method_name) entries...")
# Keep the one with lowest rowid
conn.execute("""
    DELETE FROM statistical_methods
    WHERE rowid NOT IN (
        SELECT MIN(rowid)
        FROM statistical_methods
        GROUP BY paper_id, category, method_name
    )
""")
dupes_removed = conn.total_changes
conn.commit()
print(f"  Removed {dupes_removed:,} duplicate rows")

# ─── FINAL STATS ─────────────────────────────────────────────────────────
print("\n[done] Final stats:")
after = conn.execute("SELECT COUNT(*) FROM statistical_methods").fetchone()[0]
print(f"  Before: {before:,}")
print(f"  After:  {after:,}")
print(f"  Removed: {before - after:,} entries ({round((before - after) / before * 100, 1)}%)")
print()
for cat in ["method","software","r_package","python_lib","ai_ml","gis","other"]:
    n = conn.execute("SELECT COUNT(DISTINCT method_name) FROM statistical_methods WHERE category=?", (cat,)).fetchone()[0]
    total_cat = conn.execute("SELECT COUNT(*) FROM statistical_methods WHERE category=?", (cat,)).fetchone()[0]
    print(f"  [{cat}]: {n} distinct, {total_cat:,} entries")

print("\n[top software after cleanup]")
rows = conn.execute("""
    SELECT method_name, COUNT(*) as cnt FROM statistical_methods 
    WHERE category='software' GROUP BY method_name ORDER BY cnt DESC LIMIT 15
""").fetchall()
for r in rows:
    print(f"  {r[1]:5d}x  {r[0]}")

print("\n[top methods after cleanup]")
rows = conn.execute("""
    SELECT method_name, COUNT(*) as cnt FROM statistical_methods 
    WHERE category='method' GROUP BY method_name ORDER BY cnt DESC LIMIT 15
""").fetchall()
for r in rows:
    print(f"  {r[1]:5d}x  {r[0]}")

conn.close()
print("\n[DONE] cleanup_methods.py complete!")
