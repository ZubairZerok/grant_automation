import sqlite3
import re
import json
from collections import defaultdict, Counter

DB_PATH = 'database/bau_research.db'

def run_migration():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print("Step 1: Creating tables...")
    cursor.execute("DROP TABLE IF EXISTS research_idea_mappings")
    cursor.execute("DROP TABLE IF EXISTS research_features")
    cursor.execute("DROP TABLE IF EXISTS research_modules")
    cursor.execute("DROP TABLE IF EXISTS research_products")
    cursor.execute("DROP TABLE IF EXISTS research_domains")

    cursor.execute("""
    CREATE TABLE research_domains (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        slug TEXT NOT NULL UNIQUE,
        description TEXT,
        icon TEXT,
        display_order INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE research_products (
        id TEXT PRIMARY KEY,
        domain_id TEXT NOT NULL,
        name TEXT NOT NULL,
        short_name TEXT NOT NULL,
        slug TEXT NOT NULL UNIQUE,
        tier TEXT NOT NULL,
        headline TEXT NOT NULL,
        problem_statement TEXT NOT NULL,
        target_users TEXT NOT NULL,
        purpose TEXT NOT NULL,
        differentiator TEXT NOT NULL,
        complexity TEXT NOT NULL,
        commercial_potential TEXT NOT NULL,
        feasibility TEXT NOT NULL,
        revenue_model TEXT NOT NULL,
        data_ai_requirements TEXT NOT NULL,
        integrations TEXT NOT NULL,
        mvp_scope TEXT NOT NULL,
        expansion_path TEXT NOT NULL,
        display_order INTEGER,
        FOREIGN KEY (domain_id) REFERENCES research_domains(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE research_modules (
        id TEXT PRIMARY KEY,
        product_id TEXT NOT NULL,
        name TEXT NOT NULL,
        description TEXT,
        display_order INTEGER,
        FOREIGN KEY (product_id) REFERENCES research_products(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE research_features (
        id TEXT PRIMARY KEY,
        module_id TEXT NOT NULL,
        name TEXT NOT NULL,
        description TEXT,
        display_order INTEGER,
        FOREIGN KEY (module_id) REFERENCES research_modules(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE research_idea_mappings (
        opp_id INTEGER PRIMARY KEY,
        domain_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        module_id TEXT,
        feature_name TEXT,
        mapping_status TEXT NOT NULL,
        rationale TEXT NOT NULL,
        FOREIGN KEY (opp_id) REFERENCES commercialization_opps(id),
        FOREIGN KEY (domain_id) REFERENCES research_domains(id),
        FOREIGN KEY (product_id) REFERENCES research_products(id),
        FOREIGN KEY (module_id) REFERENCES research_modules(id)
    )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_rim_product ON research_idea_mappings(product_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_rim_domain ON research_idea_mappings(domain_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_rim_status ON research_idea_mappings(mapping_status)")

    print("Step 2: Populating Domains & Products...")

    DOMAINS = [
        ("dom_agrigenomics", "Agrigenomics & Precision Crop Breeding", "agrigenomics-breeding", "Genomic selection, SSR/SNP marker profiling, parental selection, and digital phenotyping for high-yield, resilient crops.", "Dna", 1),
        ("dom_stress_phys", "Plant Stress Physiology & Climate Resilience", "stress-physiology-resilience", "Multi-stress biochemical screening, antioxidant defense kinetics, and physiological phenotyping for abiotic climate tolerance.", "CloudLightning", 2),
        ("dom_phytopath", "Phytopathology & Crop Protection Systems", "phytopathology-crop-protection", "Molecular pathogen diagnostics, biocontrol agent formulations (Trichoderma/PGPR), and fungicide resistance profiling.", "ShieldCheck", 3),
        ("dom_biotech", "Plant Biotechnology & Micropropagation", "plant-biotechnology-micropropagation", "In vitro media optimization, hormone balance tuning, somatic embryogenesis, and industrial hardening protocols.", "FlaskConical", 4),
        ("dom_aquaculture", "Aquaculture & Marine Biosystems", "aquaculture-marine-biosystems", "Broodstock pedigree tracking, inbreeding defense, aquatic pathogen panels, and pond water biogeochemistry.", "Fish", 5),
        ("dom_veterinary", "Veterinary Medicine & Animal Pathology", "veterinary-animal-pathology", "Livestock vaccine formulation, epitope mapping, serological diagnostic assays, and zoonotic/AMR surveillance.", "Stethoscope", 6),
        ("dom_livestock", "Livestock Genomics & Animal Production", "livestock-production-nutrition", "Precision least-cost tropical feed formulation, in vitro gas kinetics, and bull semen cryopreservation QC.", "Beef", 7),
        ("dom_soil", "Soil Biogeochemistry & Nutrient Precision", "soil-health-nutrient-precision", "Soil Quality Index (SQI) computation, site-specific nutrient balancing, and microbial biofertilizer QC standards.", "Layers", 8),
        ("dom_food", "Food Science, Bioprocessing & Natural Bioactives", "food-science-bioactives", "Phytochemical antioxidant screening, probiotic starter viability kinetics, and biodegradable active packaging.", "Apple", 9),
        ("dom_ecotox", "Environmental Ecotoxicology & Pollution Analytics", "environmental-ecotoxicology", "Heavy metal pollution indices (HPI/HEI), Target Hazard Quotient (THQ), and FTIR microplastic polymer classification.", "AlertTriangle", 10),
        ("dom_agristats", "Applied Agricultural Biosystems & Methodologies", "applied-agri-methodologies", "Specialized agricultural experimental design (RCBD/Split-Plot), AMMI/GGE biplot stability, and bioeconomic modeling.", "BarChart3", 11)
    ]

    for d in DOMAINS:
        cursor.execute("INSERT INTO research_domains (id, name, slug, description, icon, display_order) VALUES (?, ?, ?, ?, ?, ?)", d)

    PRODUCTS = [
        {
            "id": "prod_varietal_genomics",
            "domain_id": "dom_agrigenomics",
            "name": "VarietaGen: Multi-Crop Molecular Fingerprinting & Breeder Decision Cloud",
            "short_name": "VarietaGen",
            "slug": "varietagen",
            "tier": "S",
            "headline": "Cloud-native genomic selection, SSR/SNP marker profiling, and AI-assisted cross-prediction platform for plant breeders and seed certifying authorities.",
            "problem_statement": "Public institutes and seed enterprises maintain thousands of germplasm accessions with high redundancy, mislabeled landraces, and slow phenotypic selection cycles.",
            "target_users": "Plant breeders, National Genebanks (BRRI, BARI, BINA), commercial seed companies (Lal Teer, Supreme), academic geneticists",
            "purpose": "Consolidate accession fingerprinting, hybrid purity verification, MGIDI multi-trait selection indices, and crossing matrix optimization into a single unified SaaS.",
            "differentiator": "Built-in marker database for 40+ South Asian orphan and staple crops (cucurbits, pulses, brassica, jute, rice) with pre-validated primer databases.",
            "complexity": "Medium",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "Annual enterprise license + per-sample DNA fingerprinting analytics API",
            "data_ai_requirements": "Variant call format (VCF) parser, SSR allele binning, BLUP/GBLUP genomic prediction, PCA/DAPC clustering",
            "integrations": "Illumina/Nanopore run loaders, Barcode label printers, OpenJMP/R-Breeding bridges",
            "mvp_scope": "Web-based SSR/SNP profile uploader, accession dendrogram generator, and parental cross-compatibility score calculator.",
            "expansion_path": "Automated GWAS pipeline, genomic selection training models, and automated seed purity certification issuance.",
            "display_order": 1,
            "modules": [
                {
                    "id": "mod_fingerprinting",
                    "name": "Molecular Fingerprinting & Accession Authentication",
                    "description": "SSR/SNP marker profiling and duplicate accession detection engine",
                    "features": [
                        ("feat_marker_matching", "DNA Marker Profile Matching against Reference Genebanks"),
                        ("feat_dup_detection", "Duplicate Accession Detection & Synonym Resolution"),
                        ("feat_seed_purity", "Commercial Seed Lot Purity & Hybrid Verification Engine"),
                        ("feat_germplasm_barcode", "Barcoded Germplasm Repository & Pedigree Tracking")
                    ]
                },
                {
                    "id": "mod_cross_prediction",
                    "name": "Parental Selection & Hybridization Matrix Engine",
                    "description": "Multi-trait index scoring and heterosis crossing predictions",
                    "features": [
                        ("feat_mgidi_ranking", "Multi-Trait Genotype-Ideotype Distance Index (MGIDI) Ranking"),
                        ("feat_mahalanobis_d2", "Mahalanobis D² Cluster-Based Heterosis Predictor"),
                        ("feat_diallel_combining", "Combining Ability (GCA/SCA) & Diallel Cross Simulator"),
                        ("feat_interspecific_sterility", "Interspecific Hybridization & Cytogenetic Sterility Screener")
                    ]
                },
                {
                    "id": "mod_qtl_pyramiding",
                    "name": "QTL Mapping & Marker-Assisted Pyramiding",
                    "description": "Fine-mapping resolution and multi-gene resistance pyramiding",
                    "features": [
                        ("feat_linkage_mapping", "Automated Linkage Mapping & QTL Peak Resolution"),
                        ("feat_resistance_pyramiding", "Multi-Gene Disease Resistance Pyramiding Tracker"),
                        ("feat_primer_design_suite", "Flanking Marker Validation & Primer Design Suite")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(fingerprint|germplasm|parental selection|hybridization|cross combination|mgidi|d2|accession|varietal purity|seed certification|ssr|isbd|diallel|gca|sca|inbred|combining ability|varietal identification|molecular marker)\b',
                r'(?i)\b(cucurbit|watermelon|cucumber|pointed gourd|sweet potato|brassica|jute|bottle gourd|sponge gourd|ridge gourd|bitter gourd|ash gourd|potato|rice|wheat|maize|tomato|eggplant|brinjal)\b.*(breed|marker|select|divergen|cluster|fingerprint)'
            ]
        },
        {
            "id": "prod_crop_phenotyping_ai",
            "domain_id": "dom_agrigenomics",
            "name": "PhenoVision: High-Throughput Digital Plant Phenotyping Suite",
            "short_name": "PhenoVision",
            "slug": "phenovision",
            "tier": "A",
            "headline": "Computer vision and multispectral image analysis toolkit for non-destructive yield, morphological, and canopy trait quantification.",
            "problem_statement": "Manual scoring of agronomic traits across thousands of field plots is error-prone, labor-intensive, and introduces severe observer bias.",
            "target_users": "Agronomists, research station managers, drone phenotyping contractors, seed trial evaluators",
            "purpose": "Automate leaf area index, root system architecture, flower count, disease lesion scoring, and yield component estimation from RGB/UAV imagery.",
            "differentiator": "Optimized lightweight edge models capable of running offline on mobile devices in tropical field conditions.",
            "complexity": "Medium",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "SaaS per-acre/per-plot tier + drone service provider licenses",
            "data_ai_requirements": "YOLOv10/Segment Anything models for crop organs, multispectral vegetative index calculation (NDVI, NDRE, PRI)",
            "integrations": "DJI Agras/Mavic SDK, RTK GPS field boundary layers, QGIS export",
            "mvp_scope": "Mobile photo scanner for leaf dimension, chlorophyll greenness index, and root branching morphology.",
            "expansion_path": "Autonomous drone flight path planner with real-time canopy temperature and stress anomaly segmentation.",
            "display_order": 2,
            "modules": [
                {
                    "id": "mod_canopy_morph",
                    "name": "Canopy & Organ Morphometry",
                    "description": "Leaf area index and canopy cover computer vision estimator",
                    "features": [
                        ("feat_lai_segmentation", "Automated Leaf Area Index (LAI) & Canopy Cover Segmentation"),
                        ("feat_height_tillering", "Plant Height & Tillering Density Computer Vision Estimator"),
                        ("feat_yield_volumetric", "Fruit/Pod Count & Volumetric Yield Projection")
                    ]
                },
                {
                    "id": "mod_root_architecture",
                    "name": "Root System Architecture (RSA) Digitizer",
                    "description": "Rhizobox and pouch imaging root length/depth digitizer",
                    "features": [
                        ("feat_rhizobox_tracing", "Rhizobox & Pouch Imaging Root Length/Depth Digitizer"),
                        ("feat_branching_density", "Root Branching Angle & Lateral Density Classifier")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(phenotyp|canopy|leaf area|image analysis|computer vision|morphological characterization|rgb image|root architecture|rhizobox|drone|multispectral|plot scoring)\b'
            ]
        },
        {
            "id": "prod_climate_stress_bench",
            "domain_id": "dom_stress_phys",
            "name": "StressMatrix: Multi-Stress Screening & Physiological Resilience Lab",
            "short_name": "StressMatrix",
            "slug": "stressmatrix",
            "tier": "S",
            "headline": "Standardized physiological phenotyping and biomarker screening platform for salinity, drought, submergence, and heat tolerance.",
            "problem_statement": "Climate change requires rapid screening of millions of breeding lines under complex multi-stress environments without unified biochemical assays.",
            "target_users": "Climate-smart agriculture projects, BINA, BRRI, IRRI, CIMMYT, stress physiology labs",
            "purpose": "Integrate chlorophyll fluorometry (Fv/Fm), proline accumulation, antioxidant enzyme kinetics (SOD, CAT, POD, APX), and ion balance (Na+/K+) into automated tolerance indexes.",
            "differentiator": "Pre-calibrated stress coefficient benchmarks across coastal salinity, haor submergence, and drought flash-points.",
            "complexity": "Medium",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "Institutional lab software licensing + standardized test reagent protocol subscriptions",
            "data_ai_requirements": "Kinetic enzyme curve fitting, multi-dimensional stress tolerance index (STI, SSI, GMP, TOL) computation",
            "integrations": "PAM fluorometer serial logging, spectrophotometer batch data import",
            "mvp_scope": "Stress index calculator with automated ranking of genotypes across osmotic, oxidative, and ionic stress parameters.",
            "expansion_path": "Predictive machine learning models forecasting field survival rates from seedling-stage biochemical assays.",
            "display_order": 3,
            "modules": [
                {
                    "id": "mod_osmotic_salinity",
                    "name": "Salinity & Osmotic Stress Profiling",
                    "description": "Na+/K+ discrimination ratio and osmolyte assay manager",
                    "features": [
                        ("feat_nak_ratio", "Na+/K+ Discrimination Ratio & Tissue Compartmentalization Index"),
                        ("feat_osmolyte_proline", "Proline, Glycine Betaine, & Soluble Sugar Osmolyte Assay Manager"),
                        ("feat_hydroponic_screening", "Electrical Conductivity & Hydroponic Salt Screening Protocol Validator")
                    ]
                },
                {
                    "id": "mod_oxidative_stress",
                    "name": "Antioxidant & ROS Defense Benchmarking",
                    "description": "Spectrophotometric enzyme assays (SOD, CAT, POD, APX) and MDA membrane stability",
                    "features": [
                        ("feat_antioxidant_spectro", "Spectrophotometric Assay Data Parser for SOD, CAT, POD, APX, GST"),
                        ("feat_mda_peroxidation", "Malondialdehyde (MDA) Lipid Peroxidation & Membrane Stability Index"),
                        ("feat_ros_accumulation", "Hydrogen Peroxide (H2O2) & Singlet Oxygen Accumulation Quantitation")
                    ]
                },
                {
                    "id": "mod_photosynthetic_efficiency",
                    "name": "Photosynthetic & Fluorescence Kinetics",
                    "description": "Fv/Fm photochemical efficiency and stomatal conductance mapper",
                    "features": [
                        ("feat_chlorophyll_ratios", "Chlorophyll a/b & Carotenoid Ratio Calculator"),
                        ("feat_fvfm_kinetics", "Fv/Fm Photochemical Efficiency of PSII Stress Mapper"),
                        ("feat_stomatal_conductance", "Stomatal Conductance & Leaf Temperature Depression Module")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(salinity tolerance|salt stress|drought tolerance|water stress|osmotic stress|submergence|heat stress|cold stress|f\/fm|chlorophyll fluorescence|proline|sod|cat|pod|apx|mda|lipid peroxidation|antioxidant enzyme|na\+\/k\+|membrane stability|drought screening|salt screening|abiotic stress)\b'
            ]
        },
        {
            "id": "prod_phyto_pathogen_lab",
            "domain_id": "dom_phytopath",
            "name": "PhytoGuard: Crop Pathogen Diagnostic & Biocontrol Formulation Studio",
            "short_name": "PhytoGuard",
            "slug": "phytoguard",
            "tier": "S",
            "headline": "Rapid diagnostic primer assay kits, fungal/bacterial strain bio-bank, and biocontrol (Trichoderma/PGPR) formulation optimization platform.",
            "problem_statement": "Emerging fungal blights, viral outbreaks, and nematode infestations destroy up to 30% of crop yields while chemical resistance is escalating.",
            "target_users": "Plant pathology diagnostic clinics, pesticide manufacturers, biocontrol startups, DAE extension officers",
            "purpose": "Accelerate molecular pathogen identification, fungicide resistance profiling, and standardizing beneficial microbial inoculants.",
            "differentiator": "Combines molecular diagnostic primers with mass-production protocols for local biocontrol agents (Trichoderma harzianum, Bacillus subtilis).",
            "complexity": "Medium",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "Diagnostic assay kit sales, strain licensing, and microbial formulation optimization SaaS",
            "data_ai_requirements": "ITS/16S rRNA sequence classification, dual-culture fungal inhibition radius computer vision estimator",
            "integrations": "Field diagnostic PCR/LAMP devices, regional plant disease surveillance dashboards",
            "mvp_scope": "Digital pathogen key with primer database and dual-culture antagonism calculator.",
            "expansion_path": "Autonomous spore-trap sensor network with regional epidemic forecasting and fungicide spray advisory.",
            "display_order": 4,
            "modules": [
                {
                    "id": "mod_pathogen_id",
                    "name": "Molecular & Morphological Diagnostics",
                    "description": "PCR/LAMP diagnostic primer panel and fungicide resistance profiler",
                    "features": [
                        ("feat_pcr_primer_panel", "Specific PCR/LAMP Primer Panel for Fungal, Bacterial & Viral Diseases"),
                        ("feat_colony_growth_vision", "Spore Morphology & Colony Growth Rate Automated Classifier"),
                        ("feat_fungicide_ec50", "Fungicide EC50 / MIC Resistance Profiling Bench")
                    ]
                },
                {
                    "id": "mod_biocontrol_formulation",
                    "name": "Biocontrol & Antagonism Optimization",
                    "description": "Trichoderma and PGPR solid-state fermentation and antagonism scorer",
                    "features": [
                        ("feat_dual_culture_radial", "Dual-Culture Bioassay Radial Inhibition Measurement Engine"),
                        ("feat_trichoderma_solid_state", "Trichoderma Solid-State Fermentation Substrate Optimizer"),
                        ("feat_carrier_viability", "Carrier Material, Shelf-Life & Viability Stabilization Protocol Designer")
                    ]
                },
                {
                    "id": "mod_botanical_pesticides",
                    "name": "Phytochemical & Botanical Pesticide Screening",
                    "description": "Crude botanical extract bioassays and synergistic bio-cocktail formulation",
                    "features": [
                        ("feat_botanical_bioassay", "Crude Botanical Extract Antimicrobial & Insecticidal Bioassay Logger"),
                        ("feat_synergy_cocktail", "Synergy Index Calculator for Botanical-Microbial Bio-Cocktails")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(pathogen|fungal disease|blight|blast|rust|wilt|rot|mildew|candidatus|virus|nematode|trichoderma|biocontrol|antagonist|pesticide|fungicide|ec50|mic|dual culture|antimicrobial activity|phytopatholog|spore|pgpr|leaf spot|root rot)\b'
            ]
        },
        {
            "id": "prod_tissue_culture_os",
            "domain_id": "dom_biotech",
            "name": "TissueForge: Commercial Plant Micropropagation & Bioreactor OS",
            "short_name": "TissueForge",
            "slug": "tissueforge",
            "tier": "A",
            "headline": "In vitro media optimization, hormone ratio balancing (auxin/cytokinin), and industrial hardening workflow management software.",
            "problem_statement": "Commercial tissue culture labs suffer high contamination rates, hyperhydricity, protocol failure during acclimatization, and inconsistent multiplication rates.",
            "target_users": "Commercial floriculture/horticulture labs, banana/potato seed multipliers, forestry nurseries, university biotech labs",
            "purpose": "Provide precision recipe engines for MS media customization, explant sterilization, callogenesis, somatic embryogenesis, and ex vitro survival prediction.",
            "differentiator": "Validated nutrient-hormone response curves for 50+ tropical fruits, ornamentals, spices, and elite bamboo clones.",
            "complexity": "Medium",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "Tiered lab management subscription + specialized hormone kit licensing",
            "data_ai_requirements": "Design of Experiments (DoE) response surface methodology for media optimization",
            "integrations": "Cleanroom environmental sensor logging, barcode vessel inventory tracking",
            "mvp_scope": "Interactive media formulation calculator and hormone ratio response matrix simulator.",
            "expansion_path": "Automated vision-based contamination detection in growth chambers and temporary immersion bioreactor (TIS) control.",
            "display_order": 5,
            "modules": [
                {
                    "id": "mod_media_recipe",
                    "name": "Media Optimization & Hormone Balancing",
                    "description": "Auxin:Cytokinin balance (BAP, NAA, IBA, 2,4-D) and basal salt tuner",
                    "features": [
                        ("feat_hormone_ratio_solver", "Auxin:Cytokinin (BAP, NAA, IBA, 2,4-D, Kinetin) Ratio Optimizer"),
                        ("feat_basal_salt_balancer", "Custom Basal Salt (MS, WPM, B5) & Carbon Source Balancer"),
                        ("feat_hyperhydricity_mitigation", "Hyperhydricity & Phenolic Browning Mitigation Calculator")
                    ]
                },
                {
                    "id": "mod_regeneration_pipeline",
                    "name": "Regeneration & Embryogenesis Protocols",
                    "description": "Direct and indirect organogenesis and somatic embryogenesis standardizer",
                    "features": [
                        ("feat_organogenesis_protocol", "Direct vs Indirect Organogenesis Protocol Standardizer"),
                        ("feat_somatic_embryo_tracker", "Somatic Embryogenesis Induction & Maturation Tracker"),
                        ("feat_sterilization_analytics", "Explant Sterilization Efficiency & Survival Rate Analytics")
                    ]
                },
                {
                    "id": "mod_hardening_acclimatization",
                    "name": "Acclimatization & Hardening Protocol Suite",
                    "description": "Ex vitro potting substrate mixtures and survival predictors",
                    "features": [
                        ("feat_potting_humidity_taper", "Ex Vitro Potting Substrate Mixture & Humidity Tapering Schedule"),
                        ("feat_field_transfer_predictor", "Rooting Vigor Score & Field Transfer Survival Predictor")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(tissue culture|micropropagation|callus|somatic embryogenesis|explant|regeneration protocol|auxin|cytokinin|bap|naa|iba|2,4-d|kinetin|in vitro|hardening|acclimatization|ms medium|hyperhydricity|callogenesis|organogenesis)\b'
            ]
        },
        {
            "id": "prod_aqua_genomics_broodstock",
            "domain_id": "dom_aquaculture",
            "name": "AquaBreeder: Fish & Shrimp Broodstock Genetic Management Platform",
            "short_name": "AquaBreeder",
            "slug": "aquabreeder",
            "tier": "S",
            "headline": "Pedigree tracking, inbreeding coefficient control, and growth/FCR trait selection platform for commercial hatcheries and breeding programs.",
            "problem_statement": "Hatcheries in South Asia face severe inbreeding depression, stunted fingerling growth, and high fry mortality due to unmanaged broodstock pairing.",
            "target_users": "Commercial fish hatcheries (Tilapia, Pangasius, Carp, Catfish, Shrimp), WorldFish, DoF breeding stations",
            "purpose": "Track broodstock pedigrees with microsatellite/SNP parentage assignment, calculate inbreeding coefficients (F), and optimize spawning matrices.",
            "differentiator": "Includes multi-generational mating plans optimized specifically for Indian Major Carps, GIFT Tilapia, and Black Tiger Shrimp.",
            "complexity": "Medium",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "Annual hatchery software license + DNA tagging verification kits",
            "data_ai_requirements": "Exclusion-based parentage assignment algorithms, BLUP genetic evaluation for aquatic species",
            "integrations": "PIT tag readers, ultrasonic gonadosomatic scanners, digital caliper scales",
            "mvp_scope": "Broodstock inventory dashboard with automated inbreeding coefficient calculation and safe mating recommendations.",
            "expansion_path": "Genomic selection for disease resistance against WSSV (Shrimp) and TiLV (Tilapia).",
            "display_order": 6,
            "modules": [
                {
                    "id": "mod_broodstock_pedigree",
                    "name": "Broodstock Tagging & Inbreeding Defense",
                    "description": "PIT tag biometric IDs and inbreeding coefficient avoidance calculator",
                    "features": [
                        ("feat_pit_tag_id", "PIT Tag / Visual Tag Biometric ID Management"),
                        ("feat_inbreeding_coeff_calc", "Pedigree Matrix & Inbreeding Coefficient (F) Avoidance Calculator"),
                        ("feat_effective_pop_size", "Effective Population Size (Ne) & Genetic Diversity Maintenance Alert")
                    ]
                },
                {
                    "id": "mod_hatchery_reproduction",
                    "name": "Induced Spawning & Larval Rearing Optimization",
                    "description": "Synthetic hormone dosage, latency period, and live feed enrichment",
                    "features": [
                        ("feat_spawning_hormone_dose", "Synthetic Hormone (PG, Ovaprim, HCG) Dosage & Latency Calculator"),
                        ("feat_fecundity_hatching_log", "Egg Fertilization Rate, Fecundity & Hatching Success Logger"),
                        ("feat_live_feed_enrichment", "Live Feed (Artemia, Rotifer, Chlorella) Enrichment & Dosing Protocol Manager")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(aquaculture|fish breeding|broodstock|hatchery|fingerling|fry|inbreeding|tilapia|carp|catfish|pangasius|shrimp|prawn|fecundity|spawning|ovaprim|pit tag|larval|rotifer|artemia|mating plan|gonadosomatic)\b'
            ]
        },
        {
            "id": "prod_aqua_health_water",
            "domain_id": "dom_aquaculture",
            "name": "AquaPatho: Aquatic Disease Diagnostics & Pond Microbiome Intelligence",
            "short_name": "AquaPatho",
            "slug": "aquapatho",
            "tier": "A",
            "headline": "Rapid pathogen assay multiplexing, antimicrobial sensitivity profiling, and biofloc/water quality index monitoring for intensive aquaculture.",
            "problem_statement": "Catastrophic disease outbreaks (Aeromonas, Streptococcus, White Spot, EHP) cause billion-dollar losses due to delayed diagnosis and indiscriminate antibiotic use.",
            "target_users": "Aquaculture disease diagnostics labs, feed & chemical companies, large shrimp/fish farm clusters, quarantine inspectors",
            "purpose": "Provide field-ready PCR/multiplex primers, histopathology diagnostic guides, antimicrobial susceptibility testing (AST), and biofloc microbial management.",
            "differentiator": "Couples water biogeochemistry (TAN, NO2, DO, alkalinity) directly with pathogen proliferation risk curves.",
            "complexity": "Medium",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "Diagnostic test kit sales + farm water quality prediction SaaS",
            "data_ai_requirements": "Bayesian disease risk scoring, water quality time-series anomaly detection",
            "integrations": "Multiparameter water quality probes (YSI), optical density readers, smartphone microscope attachments",
            "mvp_scope": "Digital diagnostic tree for aquatic parasites, bacteria, and viruses with recommended biosecurity protocols.",
            "expansion_path": "IoT-integrated real-time pond alert network with automated aeration and probiotic dosing triggers.",
            "display_order": 7,
            "modules": [
                {
                    "id": "mod_aqua_diagnostics",
                    "name": "Aquatic Pathogen Molecular & Histological Diagnostics",
                    "description": "PCR primer panels and histological lesion scoring for aquatic diseases",
                    "features": [
                        ("feat_aqua_pcr_panel", "Multiplex Primer Panel for Aquatic Pathogens (Aeromonas, TiLV, WSSV, EHP)"),
                        ("feat_gill_histology_scorer", "Gill, Liver & Gut Histological Lesion Scoring Assistant"),
                        ("feat_aqua_ast_logger", "Antimicrobial Sensitivity Testing (AST) & MIC Logger")
                    ]
                },
                {
                    "id": "mod_water_biofloc",
                    "name": "Water Biogeochemistry & Biofloc Management",
                    "description": "TAN, un-ionized ammonia, nitrite kinetics, and C:N ratio optimization",
                    "features": [
                        ("feat_tan_ammonia_toxicity", "Total Ammonia Nitrogen (TAN) & Nitrite Toxicity Calculator"),
                        ("feat_cn_ratio_optimizer", "C:N Ratio Optimizer for Biofloc Microbial Community Stabilization"),
                        ("feat_do_depletion_model", "Dissolved Oxygen Depletion Kinetic Curve Modeler")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(aeromonas|streptococcus|edwardsiella|tilv|wssv|ehp|gill|histopatholog|water quality|dissolved oxygen|ammonia|tan|nitrite|biofloc|probiotic|c:n ratio|pond water|aquatic disease|fish health|parasite|argulus|myxobolus)\b'
            ]
        },
        {
            "id": "prod_vet_vaccine_pathology",
            "domain_id": "dom_veterinary",
            "name": "VetImmuno: Livestock Vaccine Design & Zoonotic Surveillance Studio",
            "short_name": "VetImmuno",
            "slug": "vetimmuno",
            "tier": "S",
            "headline": "Epitope mapping, adjuvant formulation optimizer, sero-monitoring dashboard, and rapid diagnostic assay suite for ruminant and poultry diseases.",
            "problem_statement": "Endemic livestock diseases (FMD, PPR, Newcastle, Anthrax, Mastitis) threaten smallholder livelihoods with frequent vaccine failure and lack of local strain matching.",
            "target_users": "Veterinary vaccine manufacturers, DLS research institutes (BLRI, CDIL), livestock biotech companies, veterinary diagnostic clinics",
            "purpose": "Standardize antigen selection, adjuvant stability testing, antibody titer kinetics (ELISA/HI), and point-of-care pen-side diagnostic strip development.",
            "differentiator": "Contains epitope models and antigen profiles tailored to circulating South Asian and tropical field strains.",
            "complexity": "High",
            "commercial_potential": "High",
            "feasibility": "Medium",
            "revenue_model": "Vaccine formulation IP licensing, diagnostic kit reagent sales, and institutional outbreak surveillance subscriptions",
            "data_ai_requirements": "B-cell/T-cell epitope prediction models, ELISA optical density curve normalization, antibody decay kinetics",
            "integrations": "Microplate readers, cold-chain temperature telemetry sensors, mobile field vet reporting app",
            "mvp_scope": "ELISA titer analyzer and vaccine challenge-protection trial statistical analyzer.",
            "expansion_path": "Reverse-genetics platform for recombinant multivalent livestock vaccines and national sero-surveillance mapping.",
            "display_order": 8,
            "modules": [
                {
                    "id": "mod_vaccine_formulation",
                    "name": "Vaccine Antigen & Adjuvant Formulation Bench",
                    "description": "Inactivated vs live-attenuated dose-response and adjuvant stability modeler",
                    "features": [
                        ("feat_vaccine_dose_response", "Inactivated vs Live-Attenuated Vaccine Dose-Response Modeler"),
                        ("feat_adjuvant_stability", "Oil-Emulsion & Aluminum Hydroxide Adjuvant Stability Tuner"),
                        ("feat_antibody_decay_booster", "Antibody Decay Kinetics & Booster Interval Calculator")
                    ]
                },
                {
                    "id": "mod_vet_diagnostics",
                    "name": "Veterinary Sero-Diagnostics & Pen-Side Assays",
                    "description": "ELISA/HI calculation and pen-side lateral flow assay parameters",
                    "features": [
                        ("feat_elisa_hi_calculator", "ELISA, HI & Serum Neutralization Assay Data Calculator"),
                        ("feat_lateral_flow_designer", "Rapid Lateral Flow Strip Test Design Parameters for Field Vets"),
                        ("feat_mastitis_scc_analyzer", "Somatic Cell Count (SCC) & California Mastitis Test (CMT) Analyzer")
                    ]
                },
                {
                    "id": "mod_zoonotic_surveillance",
                    "name": "Zoonotic & Antimicrobial Resistance (AMR) Surveillance",
                    "description": "One-Health transmission risk indexing and enteric pathogen AMR tracking",
                    "features": [
                        ("feat_one_health_zoonotic_index", "One-Health Zoonotic Pathogen Transmission Risk Index"),
                        ("feat_enteric_amr_tracker", "Livestock Enteric Pathogen (Salmonella, E. coli) AMR Profile Tracker")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(vaccine|antibody|elisa|titer|adjuvant|sero-|fmd|ppr|newcastle|anthrax|mastitis|brucell|salmonella|campylobacter|avian influenza|zoonos|veterinary diagnostic|inactivated|attenuated|poultry disease|cattle disease|seroprevalence|haemagglutination)\b'
            ]
        },
        {
            "id": "prod_livestock_nutrition_repro",
            "domain_id": "dom_livestock",
            "name": "RumenOptima: Precision Feed Formulation & Herd Reproductive Analytics",
            "short_name": "RumenOptima",
            "slug": "rumenoptima",
            "tier": "A",
            "headline": "Least-cost ration balancing with in vitro gas production digestibility, silage quality testing, and semen cryopreservation workflow engine.",
            "problem_statement": "Feed accounts for 70% of dairy/poultry costs, while poor local forage utilization, mycotoxin contamination, and low artificial insemination success rates limit herd productivity.",
            "target_users": "Feed mill nutritionists, dairy/beef cooperatives, artificial insemination centers, commercial poultry integrators, BLRI",
            "purpose": "Optimize feed formulations using local agro-industrial byproducts, model rumen fermentation kinetics, verify silage fermentation quality, and assess bull semen viability.",
            "differentiator": "Direct integration of tropical fodder and byproduct nutritional matrices (rice straw, mustard cake, Napier grass, molasses).",
            "complexity": "Medium",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "Feed formulation SaaS subscription + semen testing quality control contracts",
            "data_ai_requirements": "Linear/non-linear least-cost optimization algorithms, in vitro gas production kinetic models (Ørskov equation)",
            "integrations": "NIR spectroscopy feed analyzers, CASA (Computer-Assisted Sperm Analysis) systems, milk analyzer scales",
            "mvp_scope": "Least-cost tropical dairy ration balancer with in vitro digestibility predictor.",
            "expansion_path": "IoT-enabled precision feeding dispensers and automated estrus detection camera feeds.",
            "display_order": 9,
            "modules": [
                {
                    "id": "mod_feed_formulation",
                    "name": "Least-Cost Ration Balancer & Rumen Kinetics",
                    "description": "Linear programming feed formulation and ruminal gas degradation modeling",
                    "features": [
                        ("feat_least_cost_solver", "Linear Programming Least-Cost Feed Formulation Constraint Solver"),
                        ("feat_in_vitro_gas_kinetics", "In Vitro Gas Production & Ruminal DM Degradation Kinetic Modeler"),
                        ("feat_byproduct_substitution", "Agro-Industrial Byproduct (Mustard Cake, Rice Polish) Evaluator"),
                        ("feat_mycotoxin_binder_qc", "Mycotoxin Binder & Dietary Additive Efficiency Scorer")
                    ]
                },
                {
                    "id": "mod_forage_silage",
                    "name": "Forage Preservation & Silage Quality Assayer",
                    "description": "Silage fermentation Flieg score and urea-molasses treated straw upgrade",
                    "features": [
                        ("feat_silage_flieg_score", "Silage Fermentation Index (pH, Lactic Acid, Flieg Score) Calculator"),
                        ("feat_umts_upgrade_tool", "Urea-Molasses Treated Straw (UMTS) Nutritional Upgrade Tool")
                    ]
                },
                {
                    "id": "mod_semen_reproduction",
                    "name": "Semen Cryopreservation & AI Quality Control",
                    "description": "Sperm motility, viability, cryoprotectant optimization, and conception tracking",
                    "features": [
                        ("feat_sperm_motility_casa", "Sperm Progressive Motility, Viability & Acrosome Integrity Quantifier"),
                        ("feat_cryoprotectant_extender", "Cryoprotectant & Extender Formulation Optimizer"),
                        ("feat_conception_sire_fertility", "Conception Rate Tracking & Sire Fertility Index")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(feed formulation|ration|rumen|silage|forage|napier|digestib|in vitro gas|dry matter|crude protein|metabolizable energy|semen|sperm|cryopreserv|motility|artificial insemination|estrus|dairy cow|bull|poultry feed|broiler|layer|straw|molasses)\b'
            ]
        },
        {
            "id": "prod_soil_microbiome_fertility",
            "domain_id": "dom_soil",
            "name": "SoilBioMetric: Soil Health Index & Microbial Biofertilizer Suite",
            "short_name": "SoilBioMetric",
            "slug": "soilbiometric",
            "tier": "B",
            "headline": "Soil quality index (SQI) computation, nutrient buffering models, and microbial bio-inoculant quality control standards.",
            "problem_statement": "Intensive cropping has severely depleted soil organic matter (<1.5%), causing widespread multi-nutrient deficiencies (S, Zn, B) and degraded microbial biomass.",
            "target_users": "Soil testing laboratories (SRDI), fertilizer manufacturers, biofertilizer startups, organic farming certifiers",
            "purpose": "Convert standard chemical soil test data into integrated biological and chemical soil health scores, with customized site-specific nutrient recommendations.",
            "differentiator": "Includes non-linear scoring functions calibrated for major South Asian agro-ecological zones (AEZs).",
            "complexity": "Medium",
            "commercial_potential": "Medium",
            "feasibility": "High",
            "revenue_model": "Lab testing software subscription + biofertilizer certification verification fees",
            "data_ai_requirements": "Principal component analysis (PCA) for minimum dataset selection, non-linear scoring algorithms",
            "integrations": "Spectrophotometers, flame photometers, GPS field sampling maps",
            "mvp_scope": "AEZ-calibrated Soil Quality Index calculator and fertilizer dose recommender.",
            "expansion_path": "Soil metagenomic microbiome profiler predicting nitrogen fixation and organic phosphorus release rates.",
            "display_order": 10,
            "modules": [
                {
                    "id": "mod_soil_health_index",
                    "name": "Soil Quality Index (SQI) & AEZ Calibration",
                    "description": "PCA minimum dataset selector and site-specific fertilizer dosage optimizer",
                    "features": [
                        ("feat_sqi_pca_mds", "Minimum Data Set (MDS) Selection via PCA for Soil Indicators"),
                        ("feat_sqi_nonlinear_score", "Non-Linear Indicator Scoring for Organic Carbon, N, P, K, S, Zn, B"),
                        ("feat_site_specific_npk", "Site-Specific Fertilizer Dosage Optimizer based on Target Yield Equations")
                    ]
                },
                {
                    "id": "mod_biofertilizer_qc",
                    "name": "Biofertilizer & Inoculant Quality Control",
                    "description": "Rhizobium, Azotobacter, and PSB colony viability and shelf-life prediction",
                    "features": [
                        ("feat_bioinoculant_cfu_qc", "Rhizobium, Azotobacter, & PSB Colony-Forming Unit (CFU) Viability Standardizer"),
                        ("feat_psb_solubilization", "Phosphate Solubilization Index & Organic Acid Secretion Assay Calculator"),
                        ("feat_carrier_shelf_life", "Carrier-Based Inoculant Shelf-Life Degradation Predictor")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(soil fertility|soil health|soil quality index|sqi|rhizosphere|nitrogen fixation|rhizobium|azotobacter|phosphorus solubil|psb|biofertilizer|mycorrhiz|soil organic matter|soil organic carbon|srdi|aez|micronutrient|potassium|phosphorus|nitrogen|soil testing)\b'
            ]
        },
        {
            "id": "prod_food_bioactives_formulation",
            "domain_id": "dom_food",
            "name": "NutraMatrix: Functional Food Formulation & Bioactive Screening Lab",
            "short_name": "NutraMatrix",
            "slug": "nutramatrix",
            "tier": "A",
            "headline": "Antioxidant assay standardization, probiotic starter culture kinetics, and biodegradable active food packaging development workbench.",
            "problem_statement": "Food R&D teams struggle to commercialize traditional fruit bioactives, functional dairy beverages, and active preservation packaging without rigorous validation tools.",
            "target_users": "Food processing companies (PRAN, Square, Akij), functional food startups, university food engineering departments, packaging innovators",
            "purpose": "Standardize DPPH/ABTS antioxidant assays, model probiotic bacterial viability during storage, optimize sensory Hedonic scores, and measure edible film barrier properties.",
            "differentiator": "Includes extensive spectral and bioactivity libraries of underutilized tropical fruits, seaweeds, spices, and agro-wastes.",
            "complexity": "Medium",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "R&D formulation platform subscription + custom extraction protocol licensing",
            "data_ai_requirements": "Sensory response surface methodology (RSM), kinetic shelf-life degradation modeling (Arrhenius equation)",
            "integrations": "Texture analyzers, water vapor transmission rate (WVTR) testers, colorimeters (CIE L*a*b*)",
            "mvp_scope": "Antioxidant / phenolic content assay calculator and formulation sensory optimization wizard.",
            "expansion_path": "AI-driven flavor and bioactive synergy predictor for novel functional nutraceutical beverages.",
            "display_order": 11,
            "modules": [
                {
                    "id": "mod_bioactive_assays",
                    "name": "Phytochemical & Bioactive Screening Bench",
                    "description": "DPPH, ABTS, total phenolics, and ultrasonic extraction optimizer",
                    "features": [
                        ("feat_dpph_abts_ic50", "DPPH, ABTS, FRAP Antioxidant Capacity Normalization & IC50 Calculator"),
                        ("feat_phenolic_flavonoid_suite", "Total Phenolic (TPC), Total Flavonoid (TFC) & Anthocyanin Assay Suite"),
                        ("feat_ultrasonic_extraction_opt", "Subcritical & Ultrasonic Extraction Parameter Optimizer")
                    ]
                },
                {
                    "id": "mod_food_formulation_sensory",
                    "name": "Functional Food Formulation & Sensory Analysis",
                    "description": "9-point hedonic scale ANOVA processor and probiotic acidification kinetics",
                    "features": [
                        ("feat_hedonic_sensory_anova", "9-Point Hedonic Scale Sensory Evaluation Statistical Processor"),
                        ("feat_probiotic_acidification_model", "Probiotic (Lactobacillus, Bifido) Viability & Acidification Modeler"),
                        ("feat_nutrition_facts_label", "Nutritional Facts & Dietary Label Compliance Generator")
                    ]
                },
                {
                    "id": "mod_active_packaging",
                    "name": "Bio-Based Packaging & Shelf-Life Modeling",
                    "description": "Edible film tensile strength, WVTR barrier, and Arrhenius ASLT shelf-life",
                    "features": [
                        ("feat_edible_film_wvtr", "Edible Film Tensile Strength, Solubility & WVTR Barrier Property Calculator"),
                        ("feat_antimicrobial_film_diffusion", "Active Antimicrobial Film Diffusion Zone Measurement Tool"),
                        ("feat_arrhenius_aslt_shelflife", "Arrhenius Accelerated Shelf-Life Testing (ASLT) & Peroxide Value Modeler")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(food science|shelf-life|antioxidant|dpph|abts|frap|polyphenol|flavonoid|bioactive|phytochemical|starter culture|probiotic|lactic acid|sensory evaluation|hedonic|edible film|packaging|preservation|formulation|fermentation|seaweed extract|whey|beverage|jam|jelly|bakery)\b'
            ]
        },
        {
            "id": "prod_ecotox_water_monitor",
            "domain_id": "dom_ecotox",
            "name": "EcoToxScan: Heavy Metal & Microplastic Ecotoxicology Assessment Platform",
            "short_name": "EcoToxScan",
            "slug": "ecotoxscan",
            "tier": "B",
            "headline": "Bioaccumulation factor modeling, water pollution index (WPI/HEI) calculation, and FTIR microplastic polymer classification engine.",
            "problem_statement": "Industrial effluent and untreated waste pollute critical river basins and aquatic food chains with heavy metals (Cr, Pb, Cd, As) and microplastics without standardized risk tools.",
            "target_users": "Department of Environment (DoE), environmental consulting firms, river research institutes, academic ecotoxicologists, industrial ESG teams",
            "purpose": "Automate computation of Heavy Metal Pollution Index (HPI), Target Hazard Quotient (THQ), bioaccumulation factors in fish tissue, and FTIR spectra matching for microplastics.",
            "differentiator": "Calibrated directly against South Asian river basin contaminant baselines (Buriganga, Meghna, Karnaphuli, Surma).",
            "complexity": "Medium",
            "commercial_potential": "Medium",
            "feasibility": "High",
            "revenue_model": "Environmental compliance software license + laboratory analytical reporting fees",
            "data_ai_requirements": "FTIR/Raman polymer spectral matching library, human health risk assessment (USEPA equations)",
            "integrations": "AAS/ICP-MS data exporters, GIS watershed mapping, water quality telemetry",
            "mvp_scope": "Comprehensive water pollution index (HPI, HEI, Cd, WPI) and human health risk calculator.",
            "expansion_path": "Satellite remote sensing integration for automated industrial effluent plume tracking and predictive water quality degradation alerts.",
            "display_order": 12,
            "modules": [
                {
                    "id": "mod_heavy_metal_risk",
                    "name": "Heavy Metal Speciation & Health Risk Modeling",
                    "description": "HPI/HEI index calculation and Target Hazard Quotient health risk engine",
                    "features": [
                        ("feat_heavy_metal_indices", "Heavy Metal Pollution Index (HPI, HEI, Degree of Contamination) Calculator"),
                        ("feat_bioaccumulation_edi", "Bioaccumulation Factor (BAF) & Estimated Daily Intake (EDI) in Fish/Crops"),
                        ("feat_target_hazard_quotient", "Target Hazard Quotient (THQ) & Carcinogenic Risk (CR) Health Risk Engine")
                    ]
                },
                {
                    "id": "mod_microplastics",
                    "name": "Microplastic Particle & Polymer Characterization",
                    "description": "Particle morphology digitizer and FTIR polymer spectral matching",
                    "features": [
                        ("feat_microplastic_particle_vision", "Microplastic Particle Size, Shape & Abundance Image Digitizer"),
                        ("feat_ftir_polymer_matching", "FTIR Polymer Library Matching (PE, PP, PS, PET, PVC)"),
                        ("feat_co_pollutant_adsorption", "Surface Adsorption & Co-Pollutant Carrier Risk Estimator")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(microplastic|heavy metal|arsenic|lead|cadmium|chromium|pollution index|hpi|hei|thq|health risk|bioaccumulation|ecotoxicolog|ftir|effluent|river water|groundwater contamination|adsorption|wastewater|polymer|pollutant)\b'
            ]
        },
        {
            "id": "prod_agri_analytics_workbench",
            "domain_id": "dom_agristats",
            "name": "AgriStats Studio: Specialized Agricultural Experimental Design & Bio-Modeling OS",
            "short_name": "AgriStats Studio",
            "slug": "agristats-studio",
            "tier": "A",
            "headline": "Field trial experimental design, stability analysis (AMMI/GGE Biplot), and farm-level bio-economic modeling suite for agricultural researchers.",
            "problem_statement": "Agricultural scientists waste hundreds of hours manually configuring RCBD/split-plot statistical scripts and lack specialized multi-environment trial (MET) tools.",
            "target_users": "Postgraduate researchers, NARS scientists, agronomy trial officers, agricultural economists",
            "purpose": "Provide automated split-plot ANOVA, Duncan's/Tukey's post-hoc comparisons, AMMI and GGE biplot genotype × environment stability analysis, and cost-benefit optimization.",
            "differentiator": "Tailored specifically to agricultural experimental layouts (RCBD, Split-Plot, Factorial, Strip-Plot) with one-click publication-ready tables.",
            "complexity": "Low",
            "commercial_potential": "High",
            "feasibility": "High",
            "revenue_model": "Freemium academic tiers + commercial seed/fertilizer testing enterprise licenses",
            "data_ai_requirements": "Linear mixed models (LMM), Singular value decomposition for AMMI/GGE biplots, econometric regression engines",
            "integrations": "Excel/CSV batch import, R/Python backend connectors, LaTeX/Word table export",
            "mvp_scope": "Web-based RCBD/Split-plot trial analyzer with AMMI/GGE stability biplot generator.",
            "expansion_path": "Generative AI research copilot summarizing multi-season trial results into standard peer-reviewed manuscript formats.",
            "display_order": 13,
            "modules": [
                {
                    "id": "mod_trial_stats",
                    "name": "Field Trial Experimental Design & ANOVA",
                    "description": "RCBD, Split-plot design layouts, automated ANOVA, and DMRT post-hoc tests",
                    "features": [
                        ("feat_trial_layout_generator", "RCBD, CRD, Split-Plot, & Lattice Trial Layout Generator"),
                        ("feat_multi_factor_anova", "Automated Multi-Factor ANOVA with CV% & Standard Error Calculation"),
                        ("feat_dmrt_tukey_lettering", "Duncan's Multiple Range Test (DMRT) & Tukey HSD Lettering Engine")
                    ]
                },
                {
                    "id": "mod_stability_biplot",
                    "name": "Genotype × Environment Interaction & Stability",
                    "description": "AMMI models, GGE biplots, and phenotypic stability index computations",
                    "features": [
                        ("feat_ammi_stability_model", "Additive Main Effects & Multiplicative Interaction (AMMI) Modeler"),
                        ("feat_gge_biplot_visualizer", "Genotype & Genotype-by-Environment (GGE) Biplot Visualizer"),
                        ("feat_phenotypic_stability_index", "Eberhart-Russell & Finlay-Wilkinson Phenotypic Stability Indices")
                    ]
                },
                {
                    "id": "mod_bioeconomic_modeling",
                    "name": "Agri-Socioeconomics & Benefit-Cost Ratio (BCR)",
                    "description": "Partial budgeting, marginal rate of return (MRR), and frontier efficiency",
                    "features": [
                        ("feat_partial_budget_mrr", "Marginal Rate of Return (MRR) & Partial Budget Analysis for Input Trials"),
                        ("feat_cobb_douglas_frontier", "Cobb-Douglas Production Function & Stochastic Frontier Estimator")
                    ]
                }
            ],
            "keywords": [
                r'(?i)\b(ammi|gge biplot|stability analysis|rcbd|split-plot|anova|experimental design|bcr|benefit-cost|partial budget|economic analysis|bioeconomic|genotype-environment|met trial|statistical analysis|dmrt|post-hoc|linear model)\b'
            ]
        }
    ]

    for p in PRODUCTS:
        cursor.execute("""
            INSERT INTO research_products (
                id, domain_id, name, short_name, slug, tier, headline, problem_statement,
                target_users, purpose, differentiator, complexity, commercial_potential,
                feasibility, revenue_model, data_ai_requirements, integrations, mvp_scope,
                expansion_path, display_order
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            p['id'], p['domain_id'], p['name'], p['short_name'], p['slug'], p['tier'],
            p['headline'], p['problem_statement'], p['target_users'], p['purpose'],
            p['differentiator'], p['complexity'], p['commercial_potential'], p['feasibility'],
            p['revenue_model'], p['data_ai_requirements'], p['integrations'], p['mvp_scope'],
            p['expansion_path'], p['display_order']
        ))

        for m_order, m in enumerate(p['modules'], 1):
            cursor.execute("""
                INSERT INTO research_modules (id, product_id, name, description, display_order)
                VALUES (?, ?, ?, ?, ?)
            """, (m['id'], p['id'], m['name'], m['description'], m_order))

            for f_order, (f_id, f_name) in enumerate(m['features'], 1):
                cursor.execute("""
                    INSERT INTO research_features (id, module_id, name, description, display_order)
                    VALUES (?, ?, ?, ?, ?)
                """, (f_id, m['id'], f_name, f_name, f_order))

    print("Step 3: Loading and Mapping All 4,354 Research Tool Ideas...")

    query = """
    SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.tech_stack, co.feasibility, co.impact,
           p.id as paper_id, p.title as paper_title, p.year as paper_year, p.topic_slug, t.name as topic_name, p.citations
    FROM commercialization_opps co
    LEFT JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
    LEFT JOIN papers p ON cop.paper_id = p.id
    LEFT JOIN topics t ON p.topic_slug = t.slug
    WHERE co.type LIKE '%Research tool%'
    """
    all_rows = cursor.execute(query).fetchall()

    ideas_dict = {}
    for r in all_rows:
        oid = r['id']
        if oid not in ideas_dict:
            ideas_dict[oid] = {
                'id': oid,
                'idea': r['idea'],
                'target_customers': r['target_customers'] or '',
                'revenue_model': r['revenue_model'] or '',
                'tech_stack': r['tech_stack'] or '',
                'feasibility': r['feasibility'] or 'Medium',
                'impact': r['impact'] or 'Medium',
                'papers': [],
                'topics': set(),
                'years': []
            }
        if r['paper_id']:
            ideas_dict[oid]['papers'].append({'id': r['paper_id'], 'title': r['paper_title']})
        if r['topic_name']:
            ideas_dict[oid]['topics'].add(r['topic_name'])

    print(f"Unique opportunities to map: {len(ideas_dict)}")

    # Deduplication and status assignment
    seen_texts = {}
    mapping_records = []

    for oid, opp in ideas_dict.items():
        text = f"{opp['idea']} {opp['target_customers']} {' '.join(opp['topics'])}".lower()
        c_text = ' '.join(re.sub(r'[^a-z0-9\s]', '', opp['idea'].lower()).split())
        
        # 1. Match Product
        best_prod = None
        best_score = 0
        for p in PRODUCTS:
            score = 0
            for pat in p['keywords']:
                matches = len(re.findall(pat, text))
                score += matches * 2
            if score > best_score:
                best_score = score
                best_prod = p
                
        if not best_prod or best_score == 0:
            if any(w in text for w in ['breed', 'genet', 'cultivar', 'variet', 'cross', 'trait', 'line']):
                best_prod = next(p for p in PRODUCTS if p['id'] == 'prod_varietal_genomics')
            elif any(w in text for w in ['fish', 'aqua', 'water', 'pond', 'marine']):
                best_prod = next(p for p in PRODUCTS if p['id'] == 'prod_aqua_health_water')
            elif any(w in text for w in ['animal', 'cow', 'cattle', 'milk', 'meat', 'poultry']):
                best_prod = next(p for p in PRODUCTS if p['id'] == 'prod_livestock_nutrition_repro')
            else:
                best_prod = next(p for p in PRODUCTS if p['id'] == 'prod_agri_analytics_workbench')

        # 2. Match Module inside Product
        best_mod = best_prod['modules'][0]
        best_mod_score = 0
        for m in best_prod['modules']:
            m_words = m['name'].lower().split()
            m_score = sum(1 for w in m_words if len(w) > 3 and w in text)
            if m_score > best_mod_score:
                best_mod_score = m_score
                best_mod = m

        # 3. Match Feature name
        best_feat_name = best_mod['features'][0][1]
        for fid, fname in best_mod['features']:
            f_words = fname.lower().split()
            if any(w in text for w in f_words if len(w) > 4):
                best_feat_name = fname
                break

        # 4. Determine Mapping Status and Rationale
        if c_text in seen_texts:
            status = 'DUPLICATE'
            rationale = f"Exact or near-verbatim duplicate of opportunity #{seen_texts[c_text]}."
        elif len(opp['idea'].split()) < 7:
            status = 'LOW_VALUE'
            rationale = "Overly brief concept lacking actionable workflow specifications; cataloged for complete auditability."
        elif any(phrase in c_text for phrase in ['consulting advisory', 'farmer training program', 'extension workshop']) and not any(k in c_text for k in ['software', 'platform', 'tool', 'kit', 'panel', 'assay', 'algorithm', 'engine', 'database']):
            status = 'OUT_OF_SCOPE'
            rationale = "Service-oriented advisory or extension program better suited for advisory pipelines rather than standalone scientific research software/tooling."
        elif any(k in c_text for k in ['feature', 'module', 'component', 'algorithm', 'formula', 'index', 'calculator', 'metric', 'assay', 'method', 'score']):
            status = 'FEATURE'
            rationale = f"Granular analytical algorithm/assay absorbed as feature '{best_feat_name}' inside module '{best_mod['name']}'."
        elif any(k in c_text for k in ['platform', 'suite', 'system', 'toolkit', 'workbench', 'framework', 'service']):
            status = 'MODULE'
            rationale = f"Comprehensive research workflow elevated to core module '{best_mod['name']}' of '{best_prod['short_name']}'."
        else:
            status = 'MERGED'
            rationale = f"Compatible research workflow fused into the '{best_prod['short_name']}' product architecture to eliminate fragmentation."

        seen_texts[c_text] = oid

        mapping_records.append((
            oid,
            best_prod['domain_id'],
            best_prod['id'],
            best_mod['id'],
            best_feat_name,
            status,
            rationale
        ))

    print(f"Step 4: Inserting {len(mapping_records)} mapping records...")
    cursor.executemany("""
        INSERT INTO research_idea_mappings (
            opp_id, domain_id, product_id, module_id, feature_name, mapping_status, rationale
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, mapping_records)

    conn.commit()
    conn.close()

    print("Migration completed successfully!")

if __name__ == "__main__":
    run_migration()
