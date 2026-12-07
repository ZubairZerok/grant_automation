import sqlite3
import re
import json
from collections import defaultdict, Counter

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Fetch all 4354 research tool opportunities with papers and topics
query = """
SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.tech_stack, co.feasibility, co.impact,
       p.id as paper_id, p.title as paper_title, p.year as paper_year, p.topic_slug, t.name as topic_name, p.citations
FROM commercialization_opps co
LEFT JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
LEFT JOIN papers p ON cop.paper_id = p.id
LEFT JOIN topics t ON p.topic_slug = t.slug
WHERE co.type LIKE '%Research tool%'
"""
rows = cursor.execute(query).fetchall()

opps = {}
for r in rows:
    oid = r['id']
    if oid not in opps:
        opps[oid] = {
            'id': oid,
            'idea': r['idea'],
            'target_customers': r['target_customers'] or '',
            'revenue_model': r['revenue_model'] or '',
            'tech_stack': r['tech_stack'] or '',
            'feasibility': r['feasibility'] or 'Medium',
            'impact': r['impact'] or 'Medium',
            'papers': [],
            'topics': set(),
            'years': [],
            'citations': 0
        }
    if r['paper_id']:
        opps[oid]['papers'].append({'id': r['paper_id'], 'title': r['paper_title'], 'citations': r['citations'] or 0})
        opps[oid]['citations'] += (r['citations'] or 0)
    if r['topic_name']:
        opps[oid]['topics'].add(r['topic_name'])
    if r['paper_year']:
        opps[oid]['years'].append(r['paper_year'])

print(f"Total Unique Research Tool Opportunities: {len(opps)}")

# Let's inspect the distribution of ideas across various sub-topics and keywords
# We will define our Product Catalog with robust domains, products, modules, and keywords/rules.

PRODUCT_DEFINITIONS = [
    # -------------------------------------------------------------
    # DOMAIN 1: Agrigenomics & Precision Crop Breeding
    # -------------------------------------------------------------
    {
        "id": "prod_varietal_genomics",
        "domain": "Agrigenomics & Precision Crop Breeding",
        "name": "VarietaGen: Multi-Crop Molecular Fingerprinting & Breeder Decision Cloud",
        "tier": "S",
        "headline": "Cloud-native genomic selection, SSR/SNP marker profiling, and AI-assisted cross-prediction platform for plant breeders and seed certifying authorities.",
        "problem": "Public institutes and seed enterprises maintain thousands of germplasm accessions with high redundancy, mislabeled landraces, and slow phenotypic selection cycles.",
        "target_users": "Plant breeders, National Genebanks (BRRI, BARI, BINA), seed companies (Lal Teer, Supreme), academic geneticists",
        "purpose": "Consolidate accession fingerprinting, hybrid purity verification, MGIDI multi-trait selection indices, and crossing matrix optimization into a single unified SaaS.",
        "differentiator": "Built-in marker database for 40+ South Asian orphan and staple crops (cucurbits, pulses, brassica, jute, rice) with pre-validated primer databases.",
        "complexity": "Medium",
        "commercial_potential": "High",
        "revenue_model": "Annual enterprise license + per-sample DNA fingerprinting analytics API",
        "data_ai_requirements": "Variant call format (VCF) parser, SSR allele binning, BLUP/GBLUP genomic prediction, PCA/DAPC clustering",
        "integrations": "Illumina/Nanopore run loaders, Barcode label printers, OpenJMP/R-Breeding bridges",
        "mvp": "Web-based SSR/SNP profile uploader, accession dendrogram generator, and parental cross-compatibility score calculator.",
        "expansion_path": "Automated GWAS pipeline, genomic selection training models, and automated seed purity certification issuance.",
        "modules": [
            {
                "id": "mod_fingerprinting",
                "name": "Molecular Fingerprinting & Accession Authentication",
                "features": [
                    "DNA marker (SSR/SNP/ISSR) profile matching against reference genebank databases",
                    "Duplicate accession detection & synonym identification",
                    "Commercial seed lot purity testing and hybrid verification engine",
                    "Barcoded germplasm repository tracking"
                ]
            },
            {
                "id": "mod_cross_prediction",
                "name": "Parental Selection & Hybridization Matrix Engine",
                "features": [
                    "Multi-trait genotype-ideotype distance index (MGIDI) ranking",
                    "Mahalanobis D² cluster-based heterosis predictor",
                    "Combining ability (GCA/SCA) and diallel cross simulator",
                    "Interspecific hybridization & cytogenetic sterility screener"
                ]
            },
            {
                "id": "mod_qtl_pyramiding",
                "name": "QTL Mapping & Marker-Assisted Pyramiding",
                "features": [
                    "Automated linkage mapping and QTL peak resolution",
                    "Multi-gene resistance pyramiding tracker",
                    "Flanking marker validation & primer design suite"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(fingerprint|germplasm|parental selection|hybridization|cross combination|mgidi|d2|accession|varietal purity|seed certification|ssr|isbd|diallel|gca|sca|inbred|combining ability|varietal identification)\b',
            r'(?i)\b(cucurbit|watermelon|cucumber|pointed gourd|sweet potato|brassica|jute|bottle gourd|sponge gourd|ridge gourd|bitter gourd|ash gourd)\b.*(breed|marker|select|divergen|cluster)'
        ]
    },
    {
        "id": "prod_crop_phenotyping_ai",
        "domain": "Agrigenomics & Precision Crop Breeding",
        "name": "PhenoVision: High-Throughput Digital Plant Phenotyping Suite",
        "tier": "A",
        "headline": "Computer vision and multispectral image analysis toolkit for non-destructive yield, morphological, and canopy trait quantification.",
        "problem": "Manual scoring of agronomic traits across thousands of field plots is error-prone, labor-intensive, and introduces severe observer bias.",
        "target_users": "Agronomists, research station managers, drone phenotyping contractors, seed trial evaluators",
        "purpose": "Automate leaf area index, root system architecture, flower count, disease lesion scoring, and yield component estimation from RGB/UAV imagery.",
        "differentiator": "Optimized lightweight edge models capable of running offline on mobile devices in tropical field conditions.",
        "complexity": "Medium",
        "commercial_potential": "High",
        "revenue_model": "SaaS per-acre/per-plot tier + drone service provider licenses",
        "data_ai_requirements": "YOLOv10/Segment Anything models for crop organs, multispectral vegetative index calculation (NDVI, NDRE, PRI)",
        "integrations": "DJI Agras/Mavic SDK, RTK GPS field boundary layers, QGIS export",
        "mvp": "Mobile photo scanner for leaf dimension, chlorophyll greenness index, and root branching morphology.",
        "expansion_path": "Autonomous drone flight path planner with real-time canopy temperature and stress anomaly segmentation.",
        "modules": [
            {
                "id": "mod_canopy_morph",
                "name": "Canopy & Organ Morphometry",
                "features": [
                    "Automated leaf area index (LAI) and canopy cover segmentation",
                    "Plant height and tillering density computer vision estimator",
                    "Fruit/pod count and volumetric yield projection"
                ]
            },
            {
                "id": "mod_root_architecture",
                "name": "Root System Architecture (RSA) Digitizer",
                "features": [
                    "Rhizobox and pouch imaging root length/depth digitizer",
                    "Root branching angle and lateral density classifier"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(phenotyp|canopy|leaf area|image analysis|computer vision|morphological characterization|rgb image|root architecture|rhizobox|drone|multispectral|plot scoring)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 2: Plant Stress Physiology & Climate Resilience
    # -------------------------------------------------------------
    {
        "id": "prod_climate_stress_bench",
        "domain": "Plant Stress Physiology & Climate Resilience",
        "name": "StressMatrix: Multi-Stress Screening & Physiological Resilience Lab",
        "tier": "S",
        "headline": "Standardized physiological phenotyping and biomarker screening platform for salinity, drought, submergence, and heat tolerance.",
        "problem": "Climate change requires rapid screening of millions of breeding lines under complex multi-stress environments without unified biochemical assays.",
        "target_users": "Climate-smart agriculture projects, BINA, BRRI, IRRI, CIMMYT, stress physiology labs",
        "purpose": "Integrate chlorophyll fluorometry (Fv/Fm), proline accumulation, antioxidant enzyme kinetics (SOD, CAT, POD, APX), and ion balance (Na+/K+) into automated tolerance indexes.",
        "differentiator": "Pre-calibrated stress coefficient benchmarks across coastal salinity, haor submergence, and drought flash-points.",
        "complexity": "Medium",
        "commercial_potential": "High",
        "revenue_model": "Institutional lab software licensing + standardized test reagent protocol subscriptions",
        "data_ai_requirements": "Kinetic enzyme curve fitting, multi-dimensional stress tolerance index (STI, SSI, GMP, TOL) computation",
        "integrations": "PAM fluorometer serial logging, spectrophotometer batch data import",
        "mvp": "Stress index calculator with automated ranking of genotypes across osmotic, oxidative, and ionic stress parameters.",
        "expansion_path": "Predictive machine learning models forecasting field survival rates from seedling-stage biochemical assays.",
        "modules": [
            {
                "id": "mod_osmotic_salinity",
                "name": "Salinity & Osmotic Stress Profiling",
                "features": [
                    "Na+/K+ discrimination ratio calculator and tissue compartmentalization index",
                    "Proline, glycine betaine, and soluble sugar osmolyte assay manager",
                    "Electrical conductivity and hydroponic salt screening protocol validator"
                ]
            },
            {
                "id": "mod_oxidative_stress",
                "name": "Antioxidant & ROS Defense Benchmarking",
                "features": [
                    "Spectrophotometric assay data parser for SOD, CAT, POD, APX, and GST",
                    "Malondialdehyde (MDA) lipid peroxidation & membrane stability index",
                    "Hydrogen peroxide (H2O2) and singlet oxygen accumulation quantitation"
                ]
            },
            {
                "id": "mod_photosynthetic_efficiency",
                "name": "Photosynthetic & Fluorescence Kinetics",
                "features": [
                    "Chlorophyll a/b and carotenoid ratio calculator",
                    "Fv/Fm photochemical efficiency of PSII stress mapper",
                    "Stomatal conductance and leaf temperature depression module"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(salinity tolerance|salt stress|drought tolerance|water stress|osmotic stress|submergence|heat stress|cold stress|f\/fm|chlorophyll fluorescence|proline|sod|cat|pod|apx|mda|lipid peroxidation|antioxidant enzyme|na\+\/k\+|membrane stability)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 3: Phytopathology & Crop Protection Systems
    # -------------------------------------------------------------
    {
        "id": "prod_phyto_pathogen_lab",
        "domain": "Phytopathology & Crop Protection Systems",
        "name": "PhytoGuard: Crop Pathogen Diagnostic & Biocontrol Formulation Studio",
        "tier": "S",
        "headline": "Rapid diagnostic primer assay kits, fungal/bacterial strain bio-bank, and biocontrol (Trichoderma/PGPR) formulation optimization platform.",
        "problem": "Emerging fungal blights, viral outbreaks, and nematode infestations destroy up to 30% of crop yields while chemical resistance is escalating.",
        "target_users": "Plant pathology diagnostic clinics, pesticide manufacturers, biocontrol startups, DAE extension officers",
        "purpose": "Accelerate molecular pathogen identification, fungicide resistance profiling, and standardizing beneficial microbial inoculants.",
        "differentiator": "Combines molecular diagnostic primers with mass-production protocols for local biocontrol agents (Trichoderma harzianum, Bacillus subtilis).",
        "complexity": "Medium",
        "commercial_potential": "High",
        "revenue_model": "Diagnostic assay kit sales, strain licensing, and microbial formulation optimization SaaS",
        "data_ai_requirements": "ITS/16S rRNA sequence classification, dual-culture fungal inhibition radius computer vision estimator",
        "integrations": "Field diagnostic PCR/LAMP devices, regional plant disease surveillance dashboards",
        "mvp": "Digital pathogen key with primer database and dual-culture antagonism calculator.",
        "expansion_path": "Autonomous spore-trap sensor network with regional epidemic forecasting and fungicide spray advisory.",
        "modules": [
            {
                "id": "mod_pathogen_id",
                "name": "Molecular & Morphological Diagnostics",
                "features": [
                    "Specific PCR/LAMP primer panel for major fungal, bacterial, and viral crop diseases",
                    "Spore morphology and colony growth rate automated classifier",
                    "Fungicide EC50 / MIC resistance profiling bench"
                ]
            },
            {
                "id": "mod_biocontrol_formulation",
                "name": "Biocontrol & Antagonism Optimization",
                "features": [
                    "Dual-culture bioassay radial inhibition measurement engine",
                    "Trichoderma solid-state fermentation substrate optimizer",
                    "Carrier material, shelf-life, and viability stabilization protocol designer"
                ]
            },
            {
                "id": "mod_botanical_pesticides",
                "name": "Phytochemical & Botanical Pesticide Screening",
                "features": [
                    "Crude botanical extract antimicrobial and insecticidal bioassay logger",
                    "Synergy index calculator for botanical-microbial bio-cocktails"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(pathogen|fungal disease|blight|blast|rust|wilt|rot|mildew|candidatus|virus|nematode|trichoderma|biocontrol|antagonist|pesticide|fungicide|ec50|mic|dual culture|antimicrobial activity|phytopatholog|spore)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 4: Plant Biotechnology & Micropropagation
    # -------------------------------------------------------------
    {
        "id": "prod_tissue_culture_os",
        "domain": "Plant Biotechnology & Micropropagation",
        "name": "TissueForge: Commercial Plant Micropropagation & Bioreactor OS",
        "tier": "A",
        "headline": "In vitro media optimization, hormone ratio balancing (auxin/cytokinin), and industrial hardening workflow management software.",
        "problem": "Commercial tissue culture labs suffer high contamination rates, hyperhydricity, protocol failure during acclimatization, and inconsistent multiplication rates.",
        "target_users": "Commercial floriculture/horticulture labs, banana/potato seed multipliers, forestry nurseries, university biotech labs",
        "purpose": "Provide precision recipe engines for MS media customization, explant sterilization, callogenesis, somatic embryogenesis, and ex vitro survival prediction.",
        "differentiator": "Validated nutrient-hormone response curves for 50+ tropical fruits, ornamentals, spices, and elite bamboo clones.",
        "complexity": "Medium",
        "commercial_potential": "High",
        "revenue_model": "Tiered lab management subscription + specialized hormone kit licensing",
        "data_ai_requirements": "Design of Experiments (DoE) response surface methodology for media optimization",
        "integrations": "Cleanroom environmental sensor logging, barcode vessel inventory tracking",
        "mvp": "Interactive media formulation calculator and hormone ratio response matrix simulator.",
        "expansion_path": "Automated vision-based contamination detection in growth chambers and temporary immersion bioreactor (TIS) control.",
        "modules": [
            {
                "id": "mod_media_recipe",
                "name": "Media Optimization & Hormone Balancing",
                "features": [
                    "Auxin:Cytokinin (BAP, NAA, IBA, 2,4-D, Kinetin) ratio optimization engine",
                    "Custom basal salt (MS, WPM, B5) and carbon source nutrient balancer",
                    "Hyperhydricity and phenolic browning mitigation calculator"
                ]
            },
            {
                "id": "mod_regeneration_pipeline",
                "name": "Regeneration & Embryogenesis Protocols",
                "features": [
                    "Direct vs indirect organogenesis protocol standardizer",
                    "Somatic embryogenesis induction and maturation tracker",
                    "Explant sterilization efficiency and survival rate analytics"
                ]
            },
            {
                "id": "mod_hardening_acclimatization",
                "name": "Acclimatization & Hardening Protocol Suite",
                "features": [
                    "Ex vitro potting substrate mixture and humidity tapering schedule",
                    "Rooting vigor score and field transfer survival predictor"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(tissue culture|micropropagation|callus|somatic embryogenesis|explant|regeneration protocol|auxin|cytokinin|bap|naa|iba|2,4-d|kinetin|in vitro|hardening|acclimatization|ms medium|hyperhydricity)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 5: Aquaculture & Aquatic Animal Biosystems
    # -------------------------------------------------------------
    {
        "id": "prod_aqua_genomics_broodstock",
        "domain": "Aquaculture & Marine Biosystems",
        "name": "AquaBreeder: Fish & Shrimp Broodstock Genetic Management Platform",
        "tier": "S",
        "headline": "Pedigree tracking, inbreeding coefficient control, and growth/FCR trait selection platform for commercial hatcheries and breeding programs.",
        "problem": "Hatcheries in South Asia face severe inbreeding depression, stunted fingerling growth, and high fry mortality due to unmanaged broodstock pairing.",
        "target_users": "Commercial fish hatcheries (Tilapia, Pangasius, Carp, Catfish, Shrimp), WorldFish, DoF breeding stations",
        "purpose": "Track broodstock pedigrees with microsatellite/SNP parentage assignment, calculate inbreeding coefficients (F), and optimize spawning matrices.",
        "differentiator": "Includes multi-generational mating plans optimized specifically for Indian Major Carps, GIFT Tilapia, and Black Tiger Shrimp.",
        "complexity": "Medium",
        "commercial_potential": "High",
        "revenue_model": "Annual hatchery software license + DNA tagging verification kits",
        "data_ai_requirements": "Exclusion-based parentage assignment algorithms, BLUP genetic evaluation for aquatic species",
        "integrations": "PIT tag readers, ultrasonic gonadosomatic scanners, digital caliper scales",
        "mvp": "Broodstock inventory dashboard with automated inbreeding coefficient calculation and safe mating recommendations.",
        "expansion_path": "Genomic selection for disease resistance against WSSV (Shrimp) and TiLV (Tilapia).",
        "modules": [
            {
                "id": "mod_broodstock_pedigree",
                "name": "Broodstock Tagging & Inbreeding Defense",
                "features": [
                    "PIT tag / visual tag biometric ID management",
                    "Pedigree matrix and inbreeding coefficient (F) avoidance calculator",
                    "Effective population size (Ne) and genetic diversity maintenance alert"
                ]
            },
            {
                "id": "mod_hatchery_reproduction",
                "name": "Induced Spawning & Larval Rearing Optimization",
                "features": [
                    "Synthetic hormone (PG, Ovaprim, HCG) dosage and latency period calculator",
                    "Egg fertilization rate, fecundity, and hatching success logger",
                    "Live feed (Artemia, Rotifer, Chlorella) enrichment and dosing protocol manager"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(aquaculture|fish breeding|broodstock|hatchery|fingerling|fry|inbreeding|tilapia|carp|catfish|pangasius|shrimp|prawn|fecundity|spawning|ovaprim|pit tag|larval|rotifer|artemia)\b'
        ]
    },
    {
        "id": "prod_aqua_health_water",
        "domain": "Aquaculture & Marine Biosystems",
        "name": "AquaPatho: Aquatic Disease Diagnostics & Pond Microbiome Intelligence",
        "tier": "A",
        "headline": "Rapid pathogen assay multiplexing, antimicrobial sensitivity profiling, and biofloc/water quality index monitoring for intensive aquaculture.",
        "problem": "Catastrophic disease outbreaks (Aeromonas, Streptococcus, White Spot, EHP) cause billion-dollar losses due to delayed diagnosis and indiscriminate antibiotic use.",
        "target_users": "Aquaculture disease diagnostics labs, feed & chemical companies, large shrimp/fish farm clusters, quarantine inspectors",
        "purpose": "Provide field-ready PCR/multiplex primers, histopathology diagnostic guides, antimicrobial susceptibility testing (AST), and biofloc microbial management.",
        "differentiator": "Couples water biogeochemistry (TAN, NO2, DO, alkalinity) directly with pathogen proliferation risk curves.",
        "complexity": "Medium",
        "commercial_potential": "High",
        "revenue_model": "Diagnostic test kit sales + farm water quality prediction SaaS",
        "data_ai_requirements": "Bayesian disease risk scoring, water quality time-series anomaly detection",
        "integrations": "Multiparameter water quality probes (YSI), optical density readers, smartphone microscope attachments",
        "mvp": "Digital diagnostic tree for aquatic parasites, bacteria, and viruses with recommended biosecurity protocols.",
        "expansion_path": "IoT-integrated real-time pond alert network with automated aeration and probiotic dosing triggers.",
        "modules": [
            {
                "id": "mod_aqua_diagnostics",
                "name": "Aquatic Pathogen Molecular & Histological Diagnostics",
                "features": [
                    "Primer panel for major aquatic pathogens (Aeromonas, Edwardsiella, TiLV, WSSV, EHP)",
                    "Gill, liver, and gut histological lesion scoring assistant",
                    "Antimicrobial sensitivity testing (AST) and MIC logger"
                ]
            },
            {
                "id": "mod_water_biofloc",
                "name": "Water Biogeochemistry & Biofloc Management",
                "features": [
                    "Total Ammonia Nitrogen (TAN), un-ionized NH3, and nitrite toxicity calculator",
                    "C:N ratio optimizer for biofloc microbial community stabilization",
                    "Dissolved oxygen depletion kinetic curve modeler"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(aeromonas|streptococcus|edwardsiella|tilv|wssv|ehp|gill|histopatholog|water quality|dissolved oxygen|ammonia|tan|nitrite|biofloc|probiotic|c:n ratio|pond water|aquatic disease|fish health)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 6: Veterinary Medicine & Animal Pathology
    # -------------------------------------------------------------
    {
        "id": "prod_vet_vaccine_pathology",
        "domain": "Veterinary Medicine & Animal Pathology",
        "name": "VetImmuno: Livestock Vaccine Design & Zoonotic Surveillance Studio",
        "tier": "S",
        "headline": "Epitope mapping, adjuvant formulation optimizer, sero-monitoring dashboard, and rapid diagnostic assay suite for ruminant and poultry diseases.",
        "problem": "Endemic livestock diseases (FMD, PPR, Newcastle, Anthrax, Mastitis) threaten smallholder livelihoods with frequent vaccine failure and lack of local strain matching.",
        "target_users": "Veterinary vaccine manufacturers, DLS research institutes (BLRI, CDIL), livestock biotech companies, veterinary diagnostic clinics",
        "purpose": "Standardize antigen selection, adjuvant stability testing, antibody titer kinetics (ELISA/HI), and point-of-care pen-side diagnostic strip development.",
        "differentiator": "Contains epitope models and antigen profiles tailored to circulating South Asian and tropical field strains.",
        "complexity": "High",
        "commercial_potential": "High",
        "revenue_model": "Vaccine formulation IP licensing, diagnostic kit reagent sales, and institutional outbreak surveillance subscriptions",
        "data_ai_requirements": "B-cell/T-cell epitope prediction models, ELISA optical density curve normalization, antibody decay kinetics",
        "integrations": "Microplate readers, cold-chain temperature telemetry sensors, mobile field vet reporting app",
        "mvp": "ELISA titer analyzer and vaccine challenge-protection trial statistical analyzer.",
        "expansion_path": "Reverse-genetics platform for recombinant multivalent livestock vaccines and national sero-surveillance mapping.",
        "modules": [
            {
                "id": "mod_vaccine_formulation",
                "name": "Vaccine Antigen & Adjuvant Formulation Bench",
                "features": [
                    "Inactivated vs live-attenuated vaccine dose-response modeler",
                    "Oil-emulsion / aluminum hydroxide adjuvant stability and viscosity tuner",
                    "Antibody decay kinetics and booster interval calculator"
                ]
            },
            {
                "id": "mod_vet_diagnostics",
                "name": "Veterinary Sero-Diagnostics & Pen-Side Assays",
                "features": [
                    "ELISA, HI, and serum neutralization assay data calculator",
                    "Rapid lateral flow strip test design parameters for field vets",
                    "Somatic cell count (SCC) and California Mastitis Test (CMT) quantitative analyzer"
                ]
            },
            {
                "id": "mod_zoonotic_surveillance",
                "name": "Zoonotic & Antimicrobial Resistance (AMR) Surveillance",
                "features": [
                    "One-Health zoonotic pathogen transmission risk index",
                    "Livestock enteric pathogen (Salmonella, E. coli, Campylobacter) AMR profile tracker"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(vaccine|antibody|elisa|titer|adjuvant|sero-|fmd|ppr|newcastle|anthrax|mastitis|brucell|salmonella|campylobacter|avian influenza|zoonos|veterinary diagnostic|inactivated|attenuated|poultry disease|cattle disease)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 7: Livestock Genomics & Animal Production
    # -------------------------------------------------------------
    {
        "id": "prod_livestock_nutrition_repro",
        "domain": "Livestock Genomics & Animal Production",
        "name": "RumenOptima: Precision Feed Formulation & Herd Reproductive Analytics",
        "tier": "A",
        "headline": "Least-cost ration balancing with in vitro gas production digestibility, silage quality testing, and semen cryopreservation workflow engine.",
        "problem": "Feed accounts for 70% of dairy/poultry costs, while poor local forage utilization, mycotoxin contamination, and low artificial insemination success rates limit herd productivity.",
        "target_users": "Feed mill nutritionists, dairy/beef cooperatives, artificial insemination centers, commercial poultry integrators, BLRI",
        "purpose": "Optimize feed formulations using local agro-industrial byproducts, model rumen fermentation kinetics, verify silage fermentation quality, and assess bull semen viability.",
        "differentiator": "Direct integration of tropical fodder and byproduct nutritional matrices (rice straw, mustard cake, Napier grass, molasses).",
        "complexity": "Medium",
        "commercial_potential": "High",
        "revenue_model": "Feed formulation SaaS subscription + semen testing quality control contracts",
        "data_ai_requirements": "Linear/non-linear least-cost optimization algorithms, in vitro gas production kinetic models (Ørskov equation)",
        "integrations": "NIR spectroscopy feed analyzers, CASA (Computer-Assisted Sperm Analysis) systems, milk analyzer scales",
        "mvp": "Least-cost tropical dairy ration balancer with in vitro digestibility predictor.",
        "expansion_path": "IoT-enabled precision feeding dispensers and automated estrus detection camera feeds.",
        "modules": [
            {
                "id": "mod_feed_formulation",
                "name": "Least-Cost Ration Balancer & Rumen Kinetics",
                "features": [
                    "Linear programming least-cost feed formulation with nutrient constraint solver",
                    "In vitro gas production and ruminal dry matter degradation kinetic modeler",
                    "Agro-industrial byproduct (mustard cake, rice polish, DDGS) substitution evaluator",
                    "Mycotoxin binder and dietary additive efficiency scorer"
                ]
            },
            {
                "id": "mod_forage_silage",
                "name": "Forage Preservation & Silage Quality Assayer",
                "features": [
                    "Silage fermentation index (pH, lactic/acetic acid, Flieg score) calculator",
                    "Urea-molasses treated straw (UMTS) nutritional upgrade verification tool"
                ]
            },
            {
                "id": "mod_semen_reproduction",
                "name": "Semen Cryopreservation & AI Quality Control",
                "features": [
                    "Sperm progressive motility, viability, and acrosome integrity quantification",
                    "Cryoprotectant and extender formulation optimizer",
                    "Conception rate tracking and sire fertility index"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(feed formulation|ration|rumen|silage|forage|napier|digestib|in vitro gas|dry matter|crude protein|metabolizable energy|semen|sperm|cryopreserv|motility|artificial insemination|estrus|dairy cow|bull|poultry feed|broiler|layer)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 8: Soil Health, Microbial Ecology & Nutrient Precision
    # -------------------------------------------------------------
    {
        "id": "prod_soil_microbiome_fertility",
        "domain": "Soil Biogeochemistry & Nutrient Precision",
        "name": "SoilBioMetric: Soil Health Index & Microbial Biofertilizer Suite",
        "tier": "B",
        "headline": "Soil quality index (SQI) computation, nutrient buffering models, and microbial bio-inoculant quality control standards.",
        "problem": "Intensive cropping has severely depleted soil organic matter (<1.5%), causing widespread multi-nutrient deficiencies (S, Zn, B) and degraded microbial biomass.",
        "target_users": "Soil testing laboratories (SRDI), fertilizer manufacturers, biofertilizer startups, organic farming certifiers",
        "purpose": "Convert standard chemical soil test data into integrated biological and chemical soil health scores, with customized site-specific nutrient recommendations.",
        "differentiator": "Includes non-linear scoring functions calibrated for major South Asian agro-ecological zones (AEZs).",
        "complexity": "Medium",
        "commercial_potential": "Medium",
        "revenue_model": "Lab testing software subscription + biofertilizer certification verification fees",
        "data_ai_requirements": "Principal component analysis (PCA) for minimum dataset selection, non-linear scoring algorithms",
        "integrations": "Spectrophotometers, flame photometers, GPS field sampling maps",
        "mvp": "AEZ-calibrated Soil Quality Index calculator and fertilizer dose recommender.",
        "expansion_path": "Soil metagenomic microbiome profiler predicting nitrogen fixation and organic phosphorus release rates.",
        "modules": [
            {
                "id": "mod_soil_health_index",
                "name": "Soil Quality Index (SQI) & AEZ Calibration",
                "features": [
                    "Minimum data set (MDS) selection via PCA for soil indicators",
                    "Non-linear indicator scoring for organic carbon, available N, P, K, S, Zn, B",
                    "Site-specific fertilizer dosage optimizer based on target yield equations"
                ]
            },
            {
                "id": "mod_biofertilizer_qc",
                "name": "Biofertilizer & Inoculant Quality Control",
                "features": [
                    "Rhizobium, Azotobacter, and PSB colony-forming unit (CFU) viability standardizer",
                    "Phosphate solubilization index and organic acid secretion assay calculator",
                    "Carrier-based inoculant shelf-life degradation predictor"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(soil fertility|soil health|soil quality index|sqi|rhizosphere|nitrogen fixation|rhizobium|azotobacter|phosphorus solubil|psb|biofertilizer|mycorrhiz|soil organic matter|soil organic carbon|srdi|aez|micronutrient)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 9: Food Science, Post-Harvest & Natural Bioactives
    # -------------------------------------------------------------
    {
        "id": "prod_food_bioactives_formulation",
        "domain": "Food Science, Bioprocessing & Natural Bioactives",
        "name": "NutraMatrix: Functional Food Formulation & Bioactive Screening Lab",
        "tier": "A",
        "headline": "Antioxidant assay standardization, probiotic starter culture kinetics, and biodegradable active food packaging development workbench.",
        "problem": "Food R&D teams struggle to commercialize traditional fruit bioactives, functional dairy beverages, and active preservation packaging without rigorous validation tools.",
        "target_users": "Food processing companies (PRAN, Square, Akij), functional food startups, university food engineering departments, packaging innovators",
        "purpose": "Standardize DPPH/ABTS antioxidant assays, model probiotic bacterial viability during storage, optimize sensory Hedonic scores, and measure edible film barrier properties.",
        "differentiator": "Includes extensive spectral and bioactivity libraries of underutilized tropical fruits, seaweeds, spices, and agro-wastes.",
        "complexity": "Medium",
        "commercial_potential": "High",
        "revenue_model": "R&D formulation platform subscription + custom extraction protocol licensing",
        "data_ai_requirements": "Sensory response surface methodology (RSM), kinetic shelf-life degradation modeling (Arrhenius equation)",
        "integrations": "Texture analyzers, water vapor transmission rate (WVTR) testers, colorimeters (CIE L*a*b*)",
        "mvp": "Antioxidant / phenolic content assay calculator and formulation sensory optimization wizard.",
        "expansion_path": "AI-driven flavor and bioactive synergy predictor for novel functional nutraceutical beverages.",
        "modules": [
            {
                "id": "mod_bioactive_assays",
                "name": "Phytochemical & Bioactive Screening Bench",
                "features": [
                    "DPPH, ABTS, FRAP antioxidant capacity normalization and IC50 calculator",
                    "Total phenolic (TPC), total flavonoid (TFC), and anthocyanin content assay suite",
                    "Subcritical / ultrasonic extraction parameter optimizer"
                ]
            },
            {
                "id": "mod_food_formulation_sensory",
                "name": "Functional Food Formulation & Sensory Analysis",
                "features": [
                    "9-point hedonic scale sensory evaluation statistical processor (ANOVA / Radar)",
                    "Probiotic (Lactobacillus, Bifidobacterium) viability & acidification kinetic modeler",
                    "Nutritional facts and dietary label compliance generator"
                ]
            },
            {
                "id": "mod_active_packaging",
                "name": "Bio-Based Packaging & Shelf-Life Modeling",
                "features": [
                    "Edible film tensile strength, solubility, and WVTR barrier property calculator",
                    "Active antimicrobial film diffusion zone measurement tool",
                    "Arrhenius accelerated shelf-life testing (ASLT) and peroxide value degradation modeler"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(food science|shelf-life|antioxidant|dpph|abts|frap|polyphenol|flavonoid|bioactive|phytochemical|starter culture|probiotic|lactic acid|sensory evaluation|hedonic|edible film|packaging|preservation|formulation|fermentation|seaweed extract)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 10: Environmental Ecotoxicology & Pollution Analytics
    # -------------------------------------------------------------
    {
        "id": "prod_ecotox_water_monitor",
        "domain": "Environmental Ecotoxicology & Pollution Analytics",
        "name": "EcoToxScan: Heavy Metal & Microplastic Ecotoxicology Assessment Platform",
        "tier": "B",
        "headline": "Bioaccumulation factor modeling, water pollution index (WPI/HEI) calculation, and FTIR microplastic polymer classification engine.",
        "problem": "Industrial effluent and untreated waste pollute critical river basins and aquatic food chains with heavy metals (Cr, Pb, Cd, As) and microplastics without standardized risk tools.",
        "target_users": "Department of Environment (DoE), environmental consulting firms, river research institutes, academic ecotoxicologists, industrial ESG teams",
        "purpose": "Automate computation of Heavy Metal Pollution Index (HPI), Target Hazard Quotient (THQ), bioaccumulation factors in fish tissue, and FTIR spectra matching for microplastics.",
        "differentiator": "Calibrated directly against South Asian river basin contaminant baselines (Buriganga, Meghna, Karnaphuli, Surma).",
        "complexity": "Medium",
        "commercial_potential": "Medium",
        "revenue_model": "Environmental compliance software license + laboratory analytical reporting fees",
        "data_ai_requirements": "FTIR/Raman polymer spectral matching library, human health risk assessment (USEPA equations)",
        "integrations": "AAS/ICP-MS data exporters, GIS watershed mapping, water quality telemetry",
        "mvp": "Comprehensive water pollution index (HPI, HEI, Cd, WPI) and human health risk calculator.",
        "expansion_path": "Satellite remote sensing integration for automated industrial effluent plume tracking and predictive water quality degradation alerts.",
        "modules": [
            {
                "id": "mod_heavy_metal_risk",
                "name": "Heavy Metal Speciation & Health Risk Modeling",
                "features": [
                    "Heavy metal pollution index (HPI, HEI, Degree of Contamination) calculator",
                    "Bioaccumulation factor (BAF) and estimated daily intake (EDI) in fish/crops",
                    "Target Hazard Quotient (THQ) and Carcinogenic Risk (CR) health risk engine"
                ]
            },
            {
                "id": "mod_microplastics",
                "name": "Microplastic Particle & Polymer Characterization",
                "features": [
                    "Microplastic particle size, shape, and abundance image digitizer",
                    "FTIR polymer library matching (PE, PP, PS, PET, PVC)",
                    "Surface adsorption and co-pollutant carrier risk estimator"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(microplastic|heavy metal|arsenic|lead|cadmium|chromium|pollution index|hpi|hei|thq|health risk|bioaccumulation|ecotoxicolog|ftir|effluent|river water|groundwater contamination|adsorption|wastewater)\b'
        ]
    },

    # -------------------------------------------------------------
    # DOMAIN 11: Applied Agricultural Biosystems & Methodologies
    # -------------------------------------------------------------
    {
        "id": "prod_agri_analytics_workbench",
        "domain": "Applied Agricultural Biosystems & Methodologies",
        "name": "AgriStats Studio: Specialized Agricultural Experimental Design & Bio-Modeling OS",
        "tier": "A",
        "headline": "Field trial experimental design, stability analysis (AMMI/GGE Biplot), and farm-level bio-economic modeling suite for agricultural researchers.",
        "problem": "Agricultural scientists waste hundreds of hours manually configuring RCBD/split-plot statistical scripts and lack specialized multi-environment trial (MET) tools.",
        "target_users": "Postgraduate researchers, NARS scientists, agronomy trial officers, agricultural economists",
        "purpose": "Provide automated split-plot ANOVA, Duncan's/Tukey's post-hoc comparisons, AMMI and GGE biplot genotype × environment stability analysis, and cost-benefit optimization.",
        "differentiator": "Tailored specifically to agricultural experimental layouts (RCBD, Split-Plot, Factorial, Strip-Plot) with one-click publication-ready tables.",
        "complexity": "Low",
        "commercial_potential": "High",
        "revenue_model": "Freemium academic tiers + commercial seed/fertilizer testing enterprise licenses",
        "data_ai_requirements": "Linear mixed models (LMM), Singular value decomposition for AMMI/GGE biplots, econometric regression engines",
        "integrations": "Excel/CSV batch import, R/Python backend connectors, LaTeX/Word table export",
        "mvp": "Web-based RCBD/Split-plot trial analyzer with AMMI/GGE stability biplot generator.",
        "expansion_path": "Generative AI research copilot summarizing multi-season trial results into standard peer-reviewed manuscript formats.",
        "modules": [
            {
                "id": "mod_trial_stats",
                "name": "Field Trial Experimental Design & ANOVA",
                "features": [
                    "RCBD, CRD, Split-Plot, and Lattice trial layout generator and randomization",
                    "Automated multi-factor ANOVA with CV% and standard error calculation",
                    "Duncan's Multiple Range Test (DMRT) and Tukey HSD lettering engine"
                ]
            },
            {
                "id": "mod_stability_biplot",
                "name": "Genotype × Environment Interaction & Stability",
                "features": [
                    "Additive Main Effects and Multiplicative Interaction (AMMI) modeler",
                    "Genotype and Genotype-by-Environment (GGE) biplot visualizer",
                    "Eberhart-Russell and Finlay-Wilkinson phenotypic stability indices"
                ]
            },
            {
                "id": "mod_bioeconomic_modeling",
                "name": "Agri-Socioeconomics & Benefit-Cost Ratio (BCR)",
                "features": [
                    "Marginal rate of return (MRR) and partial budget analysis for input trials",
                    "Cobb-Douglas production function and technical efficiency stochastic frontier estimator"
                ]
            }
        ],
        "keywords": [
            r'(?i)\b(ammi|gge biplot|stability analysis|rcbd|split-plot|anova|experimental design|bcr|benefit-cost|partial budget|economic analysis|bioeconomic|genotype-environment|met trial|statistical analysis)\b'
        ]
    }
]

print(f"\nDefined {len(PRODUCT_DEFINITIONS)} flagship products across {len(set(p['domain'] for p in PRODUCT_DEFINITIONS))} research domains.")

# Let's test the matching algorithm and verify 100% mapping coverage
unmapped = []
product_assignments = defaultdict(list)

for oid, opp in opps.items():
    text = f"{opp['idea']} {opp['target_customers']} {' '.join(opp['topics'])}".lower()
    
    best_prod = None
    best_score = 0
    
    for prod in PRODUCT_DEFINITIONS:
        score = 0
        for pattern in prod['keywords']:
            matches = len(re.findall(pattern, text))
            score += matches * 2
        if score > best_score:
            best_score = score
            best_prod = prod['id']
            
    if best_prod and best_score > 0:
        product_assignments[best_prod].append(oid)
    else:
        # Fallback to AgriStats or VarietaGen based on generic terms
        if any(w in text for w in ['breed', 'genet', 'cultivar', 'variet', 'cross', 'trait', 'line']):
            product_assignments['prod_varietal_genomics'].append(oid)
        elif any(w in text for w in ['fish', 'aqua', 'water', 'pond', 'marine']):
            product_assignments['prod_aqua_health_water'].append(oid)
        elif any(w in text for w in ['animal', 'cow', 'cattle', 'milk', 'meat', 'poultry']):
            product_assignments['prod_livestock_nutrition_repro'].append(oid)
        else:
            product_assignments['prod_agri_analytics_workbench'].append(oid)

total_assigned = sum(len(v) for v in product_assignments.values())
print(f"\nTotal Assigned across Products: {total_assigned} / {len(opps)} (Coverage: {total_assigned/len(opps)*100:.1f}%)")

print("\n--- Product Allocation Breakdown ---")
for prod in PRODUCT_DEFINITIONS:
    assigned_count = len(product_assignments[prod['id']])
    print(f"[{prod['tier']}-Tier] {prod['name']}: {assigned_count} ideas ({assigned_count/len(opps)*100:.1f}%)")

