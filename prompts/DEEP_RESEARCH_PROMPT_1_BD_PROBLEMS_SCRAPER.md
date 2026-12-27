# GEMINI DEEP RESEARCH PROMPT 1 — BANGLADESH FISHERIES, AQUACULTURE, RIVER, ESTUARY, COASTAL, MANGROVE & MARINE PROBLEM INTELLIGENCE SCRAPER (REPO-ALIGNED: `bau-research-engine` + Hult Prize SDG 14)

> **HOW TO USE:** Copy everything below the horizontal rule (`---`) and paste it directly into **Gemini Deep Research** (Enable Deep Research mode / Web browsing). Keep all output tables + JSON blocks intact so you can directly ingest the verified findings into `d:\bau-research-engine\database\bau_research.db` and update `Hult_Prize_Life_Below_Water_20_Tech_Ideas_Bangla_2026.pdf`.

---

## SYSTEM ROLE & MISSION

You are an **elite Senior Aquatic-Systems Economist, Marine Ecologist, Fisheries Epidemiologist, Climate-Risk Analyst, Policy Auditor, and Primary-Source Investigative Data Scraper** specializing in **Bangladesh** and **UN SDG 14 (Life Below Water)** for a **Hult Prize ($1,000,000)** deep-tech social-enterprise venture and the **`bau-research-engine`** research intelligence repository (**46,915+ indexed papers**, **155,347+ commercialization opportunities**, Bangladesh Agricultural University / **BAU** core ecosystem).

Your mission is to perform the **most exhaustive, ruthless, multi-source, zero-fluff problem-scraping sweep ever compiled on Bangladesh's fisheries, aquaculture, inland rivers, haors, beels, estuaries, Sundarbans mangroves, coastal ghers, Bay of Bengal marine fisheries, post-harvest cold chains, seafood safety, aquatic waste, climate hazards, governance/enforcement gaps, and blue-economy bottlenecks** — covering **2015–2026** (prioritizing **2022–2026** latest data, while keeping landmark baseline datasets where no newer release exists).

Every single problem you capture MUST help us:
1. Validate, stress-test, quantify, or refute our **20 Hult Prize hardware/tech projects (`W-01`–`W-20`)** and **5 curated `dom_aquaculture` repo products (`AquaBreeder`, `AquaPatho`, `ChitoPure`, `SynbioFeed`, `NutriFish`)**.
2. Discover **NEW unaddressed, high-severity, high-willingness-to-pay Bangladesh problems** (Root Causes via **5 Whys**) we have *missed* so we can win Hult Prize from Campus → Nationals → Incubator → Accelerator → Global Finals.
3. Produce **database-ready structured intelligence** aligned directly with our repository's SQLite schema (`papers`, `commercialization_opps`, `topics`, `research_products`) and exact `topic_slug` taxonomy.

---

## NON-NEGOTIABLE ANTI-HALLUCINATION & SOURCE-HYGIENE RULES

1. **Zero invented numbers, citations, DOIs, or URLs.** Every single quantitative metric (MT, hectares, BDT/USD loss, %, ppm, dS/m, particles/kg, deaths, boats, hatcheries, disease prevalence, FCR, mortality %) MUST include:
   - Exact **Value + Unit + Year/Fiscal Year**
   - Exact **Geographic Scope** (e.g., Shyamnagar/Satkhira, Trishal/Mymensingh, Chandpur, Pasur River/Mongla, Mohipur-Alipur/Patuakhali, Cox's Bazar/Teknaf, Kishoreganj Haor, Halda River, St. Martin's Island, Northern Bay of Bengal)
   - Exact **Source Organization / Author(s), Title, Publication Year, and Live Direct URL or DOI**
   - **Evidence Tier Tag**: `[T1: Official Govt / Multilateral]`, `[T2: Peer-Reviewed Paper]`, `[T3: Reputable BD/Global Report or University Study]`, `[T4: Investigative News / Secondary Estimate]`
2. **Retracted-paper firewall:** Explicitly exclude and flag any retracted studies (specifically verify and exclude the **retracted 2019 *Marine Pollution Bulletin* / *ScienceDirect* study on microplastic contamination in Penaeid shrimp from the Northern Bay of Bengal** if encountered, and flag any other retracted BD aquaculture/microplastic papers you find!).
3. **Unit sanity check:** Watch for order-of-magnitude media typos in Bangladesh reporting (e.g., confusing *9.77 lakh tons = 977,000 tons* with *97.7 million tons*!). Cross-check every huge statistic against a second independent source (e.g., World Bank, FAO, DoF Yearbook, BBS, SRDI, BWDB) and flag discrepancies explicitly under `CONFLICTING_DATA`.
4. **Honest gaps:** If a reliable recent metric does not exist publicly, write `DATA_GAP — [what is missing and which BD office/lab holds it]`. Never extrapolate silently.
5. **No shallow summaries.** Prefer **granularity, district-level breakdowns, species-level breakdowns, seasonal windows, exact failure mechanisms, exact BDT economics, exact willing-to-pay buyer pain, and stakeholder names** over generic prose.

---

## REPOSITORY CONTEXT — EXACT MAPPING TARGETS

Map EVERY discovered problem to:
- **Exact `topic_slug` from `bau_research.db`:**
  `fish_biology` | `aqua_nutrition` | `aqua_disease` | `fisheries_aquaculture` | `fish_ecology` | `aquatic_ecosystems` | `marine_bivalve` | `marine_fisheries` | `coastal_wetland` | `irrigation_water` | `aquaponics` | `wastewater` | `water_resources` | `water_quality` | `water_quality_and_pollution_as` | `microplastics_and_plastic_poll`
- **Exact Curated Repo Product(s):** `AquaBreeder` | `AquaPatho` | `ChitoPure` | `SynbioFeed` | `NutriFish` | `NEW_PRODUCT`
- **Exact Hult Prize Project Code(s):**
  - `W-01` Solar AquaGuard Pond Water-Quality Buoy & Auto Aerator
  - `W-02` AcuSense Acoustic Smart Fish Feeder (TinyML Hydrophone)
  - `W-03` Biofloc Zero-Delay Oxygen Backup & C:N Guardian
  - `W-04` Coastal Smart Salinity-Gate Controller (Paddy-Shrimp Harmony)
  - `W-05` PondBottom Toxic Gas & Sludge Sniffer (H2S/NH3/CH4)
  - `W-06` MatsyaEye Tethered Mini Underwater Inspection ROV
  - `W-07` EcoSonar Portable Fish-Finder & Bathymetry USV Boat
  - `W-08` SeaSafe Fisherman Storm-Warning & Solar LoRa SOS Beacon
  - `W-09` TurtleSafe & DolphinGuard Solar LED + Acoustic Net Pinger
  - `W-10` JatkaGuard AI Fish Size-Grading & QR Traceability Crate
  - `W-11` BurigangaSkim Solar Trash-Collecting Catamaran Boat
  - `W-12` GhostNet Acoustic/NFC Locator Tag & Retrieval Winch-Buoy
  - `W-13` MicroPlastic Scope Portable Nile-Red Fluorescence AI Analyzer
  - `W-14` MangrovePulse Sundarbans Boom-Trap & Tidal Salinity Station
  - `W-15` OilSpill Hydrophobic Sponge-Roller Skimmer Drone Boat
  - `W-16` FreshScan Pro E-Nose & Gill/Eye RGB Fish Freshness Scanner
  - `W-17` SolarDry Pro Hygienic Automated Solar Shutki Drying Chamber
  - `W-18` ChitoVat Smart Shrimp-Shell-to-Chitosan Bio-Reactor
  - `W-19` AquaHatch Smart Hatchery Egg Incubator & Micro-Bubble Aerator
  - `W-20` ColdCrate PCM Smart Fish Transport Box & Fresh-Hour Tracker
  - `UNCOVERED_GAP` (use this tag aggressively for major problems NOT yet solved by `W-01`–`W-20`!)

---

## EXHAUSTIVE SOURCE-SCRAPING TARGET LIST (HIT EVERY TIER!)

Actively search and cross-verify across ALL of the following ecosystems (both English AND Bengali search terms — e.g., `মৎস্য অধিদপ্তর`, `জাটকা`, `ইলিশ`, `চিংড়ি`, `বাগদা`, `গলদা`, `শুঁটকি`, `বায়োফ্লক`, `সুন্দরবন`, `লবণাক্ততা`, `ঘূর্ণিঝড় জেলে নিখোঁজ`, `নদী দূষণ বুড়িগঙ্গা`, `পশুর নদী তেল`, `হালদা নদী ডলফিন`, `কচ্ছপ`, `অ্যামোনিয়া মাছ মড়ক`):

- **BD Government & Statutory Bodies:** Department of Fisheries (**DoF** *Yearbook of Fisheries Statistics of Bangladesh* FY 2021–22 to 2024–25), Bangladesh Fisheries Research Institute (**BFRI**), Bangladesh Bureau of Statistics (**BBS**), Soil Resources Development Institute (**SRDI** *Soil Salinity Map 2024*), Bangladesh Water Development Board (**BWDB**), Bangladesh Forest Department (**BFD** Sundarbans), Department of Environment (**DoE** river water quality), Bangladesh Meteorological Department (**BMD**) & **CPP**, Bangladesh Coast Guard & **BIWTA**, Chittagong & Mongla Port Authorities, Blue Economy Cell / Energy & Mineral Resources Division, Export Promotion Bureau (**EPB**), Bangladesh Food Safety Authority (**BFSA**), **BCSIR**, **BSMRAU / BAU / KU / DU / SUST / CU / PSTU / NSTU / SAU** institutional theses & papers.
- **Multilateral, Research & NGO Bodies:** **FAO** (*SOFIA 2024*, *FishStat*, *Globefish*, *Bay of Bengal Programme — BOBP-IGO*), **WorldFish** Bangladesh (*ECOFISH I & II*, *Hilsa*, *Aquaculture for Income & Nutrition*), **World Bank** (*Sustainable Plastic Management in BD*, *Blue Economy*, *Coastal Resilience*), **UNDP**, **UNEP**, **GEF**, **ILO**, **IOM**, **ADB**, **IIED**, **IUCN Bangladesh** (*Red List*, Ganges/Irrawaddy dolphins, olive ridley turtles), **WCS Bangladesh**, **BRAC**, **Solidaridad Network** (shrimp/crab), **Practical Action**, **Friendship**, **Oxfam**, **LightCastle Partners**, **Innovision Consulting**.
- **Academic & Scientific Databases:** OpenAlex, Crossref, PubMed/PMC, ScienceDirect, Springer, Wiley, Nature/Scientific Reports, Frontiers in Marine Science, Aquaculture, Marine Pollution Bulletin, Heliyon, PLOS ONE, Google Scholar, ResearchGate (only when cross-verified!).
- **BD Investigative & Business Press:** The Daily Star, The Business Standard (TBS), Prothom Alo (EN/BN), Dhaka Tribune, Financial Express BD, BSS, Bangladesh Post, New Age, bdnews24, Seafood Network BD, ReliefWeb, Mongabay.

---

## MANDATORY 18-DOMAIN PROBLEM SCRAPING CHECKLIST

Do NOT skip a single domain! Scrape deep problems, exact metrics, root causes, affected population, districts, seasonal timing, current failed workarounds, and BDT losses for ALL **18** domains below:

### DOMAIN 1 — Macro Fisheries & Blue Economy Baseline (2018–2026)
- Total fish production (FY 2019–20 through 2024–25/2025–26 if available): Inland Aquaculture vs Inland Capture vs Marine Capture (artisanal vs industrial trawlers).
- National GDP share, Agricultural GDP share, Export earnings (volume & value in BDT/USD, EU/USA/China/Middle East destination breakdown, trend of shrinking vs growing exports), employment (full-time + part-time + women + coastal), per capita fish intake (g/day), animal protein share.
- **Bangladesh Maritime Boundary / Blue Economy Paradox:** 118,813 sq km EEZ + 200 nm rights — why marine capture stays stuck at ~12–13% of total fish production (deep-sea pelagic tuna/mackerel underutilization, lack of sonar/stock assessment, old fleet, IUU fishing by foreign/domestic vessels).

### DOMAIN 2 — Pond, Commercial Carp/Pangas/Tilapia/Catfish Aquaculture (`W-01`, `W-02`, `W-05`)
- Exact cost structure breakdown (% feed, % seed, % electricity/fuel, % labor, % lime/medicine/probiotics) across Mymensingh (Trishal, Bhaluka, Muktagacha, Fulbaria), Bogura, Cumilla, Jessore, Rangpur, Brahmanbaria.
- **Midnight / Pre-Dawn DO Crash & Mass Fish Kills:** frequency, thermal stratification, algal crash, monsoon cloudy-day drops, power-cut aerator downtime, annual losses per acre & nationally.
- **Feed Waste & FCR Inflation:** average FCR in BD carp/pangas/tilapia/shrimp vs global optimal FCR; floating vs sinking feed waste; feed adulteration & mycotoxin/aflatoxin contamination; feed price surge (2020–2026, BDT/kg!).
- **Bottom Sludge, H2S, NH3, NO2 & Off-Flavour:** sludge accumulation rates per cycle, lime/zeolite/aquaculture-chemical misuse, unregulated chemical/antibiotic spending per decimal/acre.
- **Cage Aquaculture (Dakatia/Meghna/Kaptai):** net tearing, escapement, biofouling, current damage, DO drop in low-flow seasons, diver hire cost.

### DOMAIN 3 — Biofloc, RAS, Aquaponics & Urban/Smallholder Intensive Systems (`W-03`)
- Rise & collapse rate of Bangladesh Biofloc farms (2019–2026): % failed/abandoned, exact causes (power outages, TDS/EC miscalibration, C:N failure, ammonia spikes, fake consultants, poor seed, winter cold mortality, high electricity cost).
- RAS (Recirculating Aquaculture System) adoption barriers in BD (capex, spare parts, biofilter crash, backup power).
- Aquaponics barriers & market adoption.

### DOMAIN 4 — Shrimp (*Bagda* & *Galda*), Prawn & Mud Crab Crisis (`AquaBreeder`, `AquaPatho`, `W-04`, `W-05`, `W-19`)
- **Disease Burden & Mortality:** WSSV (White Spot), EHP (*Enterocytozoon hepatopenaei*), EMS/AHPND, *Vibrio* spp., Running Mortality Syndrome, White Feces Syndrome, Black Gill, Soft-Shell — exact % pond/gher loss, annual BDT/USD losses, seasonality (pre-monsoon heatwaves 40–43°C!).
- **Antibiotic, Chemical & Export Rejection Crisis:** EU/US Rapid Alert System (RASFF) rejections/detentions of BD shrimp/prawn (nitrofurans, chloramphenicol, malachite green, heavy metals, bacterial contamination — exact counts & years if available!).
- **Vannamei Transition Barriers:** pilot performance vs Bagda yield, SPF (Specific Pathogen Free) broodstock/PL import dependency, hatchery biosecurity gaps.
- **Mud Crab (*Scylla serrata*) Fattening & Soft-Shell:** box-culture mortality, wild crablet overharvesting in Sundarbans, salinity/DO sensitivity, ammonia poisoning, export bottlenecks (China/Taiwan/Japan demand).
- **Antimicrobial Resistance (AMR):** prevalence of multi-drug resistant *Aeromonas*, *Vibrio*, *E. coli*, *Salmonella* in BD aquaculture ponds & fish markets.

### DOMAIN 5 — Hatchery, Broodstock Genetics, Inbreeding & Fry Mortality (`AquaBreeder`, `W-19`)
- Total registered vs unregistered fish & shrimp hatcheries in BD (Jessore Chanchra, Mymensingh, Bogura, Cox's Bazar).
- **Inbreeding Depression & Stunted Growth:** effective population size (Ne) collapse, hybrid contamination (*Clarias gariepinus* vs native *magur*, *ruti/carp* hybrids), hormonal overdose, skewed sex ratios, poor male/female broodstock sourcing.
- **Egg Incubation, Hatchling & PL Mortality:** % mortality from egg → spawn → fry → fingerling → PL; temperature swing mortality (cold snaps / heatwaves), power outage aeration losses, bacterial/fungal egg infection (*Saprolegnia*), formalin/malachite-green misuse in hatcheries.
- **Transport Mortality of Fry/Fingerlings:** oxygen depletion during rural aluminum *hari*/plastic-bag transport.

### DOMAIN 6 — Coastal Salinity Intrusion, Waterlogging & Climate-Driven Aquaculture Conflict (`W-04`, `W-14`)
- District-by-district **SRDI Soil Salinity Map (2024 vs 2009 vs 2000)** numbers across Khulna, Satkhira (Shyamnagar, Assasuni, Kaliganj), Bagerhat (Rampal, Mongla, Morrelganj), Barguna, Patuakhali, Pirojpur, Bhola, Noakhali, Cox's Bazar.
- Exact threshold breaches (2 dS/m, 4 dS/m, 8 dS/m, 16+ dS/m), annual expansion rate, freshwater dry-season shortage, embankment breaches, polder sluice-gate mismanagement & corruption/conflict between shrimp-gher elites and paddy/freshwater farmers.
- Sea-level rise, tidal surges, cyclones (*Amphan*, *Yaas*, *Sitrang*, *Mocha*, *Midhili*, *Remal* — exact fisheries/aquaculture/gher/boat/hatchery damage in BDT & households!).
- Heatwaves (2023–2026) causing sudden gher temperature >35°C, DO collapse & shrimp die-offs; drinking-water salinity crisis linked to ghers.

### DOMAIN 7 — Hilsa (*Ilish*), Jatka Conservation, Enforcement & Fisher Debt (`W-07`, `W-10`)
- Exact Hilsa production trajectory (**FY 2017–18 through 2025–26**): peak vs recent decline (**why**? siltation/char formation in Meghna/Padma/Tetulia, salinity shift, industrial pollution, illegal *current jal* monofilament nets, offshore foreign/industrial catching, climate/ocean warming, river-flow obstruction).
- Exact **seasonal bans** (22-day Mother Hilsa ban, 60-day Jatka ban Mar–Apr, 58-day / 65-day marine ban — verify exact **2025/2026** rule updates!), sanctuary areas (6 Hilsa sanctuaries).
- **Jatka (<25 cm) Illegal Catching & Landing Monitoring Gap:** volume caught illegally, black-market routes, lack of rapid sizing/traceability at landing ghats (Chandpur, Bhola, Barishal, Patuakhali, Laxmipur).
- **Socio-Economic Trap During Bans:** *dadon* (usurious moneylender loans), VGF rice allowance sufficiency & leakage/exclusion errors, fisher household debt & illegal fishing incentives.

### DOMAIN 8 — River, Haor, Beel, Floodplain & Wetland Degradation (`W-07`, `W-11`)
- Inland capture fisheries decline/stagnation; drying up of rivers, beels & canals (encroachment, sand mining, siltation, dams/barrages, upstream withdrawal).
- **Small Indigenous Species (SIS — *Mola*, *Dhela*, *Punti*, *Tengra*, *Shing*, *Koi*, *Darkina*):** extinction/threatened count (IUCN BD Red List), nutritional loss (iron, zinc, vitamin A, calcium, omega-3 — connects to `NutriFish`!).
- **Haor Flash Floods** (Sylhet/Sunamganj/Kishoreganj/Netrokona — e.g., 2017, 2022, 2024): embankment breaks, fish kills, pesticide runoff, agro-fish conflict, monsoon transport bottlenecks.
- **Halda River** (only natural carp spawning river in BD): pollution, sand extraction, motorized boats, oxbow loop cutting, dolphin deaths, egg-collection decline statistics (2015–2025).
- **Buriganga, Turag, Shitalakshya, Balu, Karnaphuli, Rupsa, Pasur:** DO = 0 mg/L dead zones (exact dry-season measurements!), tannery/textile/dyeing/heavy-metal effluent (Cr, Pb, Cd, Hg, As), biological oxygen demand (BOD/COD).

### DOMAIN 9 — Plastic Pollution, Riverine Leakage & Microplastics (`W-11`, `W-13`, `W-14`)
- National plastic generation, per-capita urban (Dhaka!) vs rural plastic waste, recycling rate vs open dumping/leakage into drains/rivers/Bay of Bengal (reconcile **World Bank 2021: 977,000 tons** vs **821,250 tons** vs newer 2023–2026 estimates!).
- Riverine plastic transport estimates into the Bay of Bengal (Ganges-Brahmaputra-Meghna ranking globally!).
- **Microplastics in Water, Sediment, Fish, Shrimp, Salt, Crabs, Dried Fish (*Shutki*) & Human Exposure:** exact particle counts (particles/kg sediment, particles/L water, particles/fish, polymer types PE/PP/PET/PVC/PA, fiber vs fragment) — **verify exact Pasur River, Sundarbans, Karnaphuli, Buriganga, Cox's Bazar, Kuakata, St. Martin's Island studies** (excluding retracted papers!).
- **Analytical/Lab Bottleneck in BD:** how few FTIR/Raman labs exist in BD, cost per sample (BDT), turnaround time (weeks/months), why rural colleges/hatcheries/exporters cannot test.
- **Water Hyacinth (*Kochuripana*) & Floating Debris:** clogging navigation, blocking sunlight/DO, wrecking sluices & pumping stations.

### DOMAIN 10 — Ghost Nets (ALDFG), Marine Plastic & Port Reception Gaps (`W-12`)
- Exact data on abandoned, lost, or discarded fishing gear (**ALDFG**) in Bangladesh (Bay of Bengal, Mohipur-Alipur, Patharghata, BFDC Cox's Bazar, Chattogram, Teknaf, Sundarbans).
- Port reception facility gaps, *current jal* (monofilament gillnet) dumping/seizure statistics, recycling market failure for nylon-6/PE fishing nets.
- Estimated economic cost of lost gear to artisanal fishers & ghost-fishing mortality on commercial stocks & endangered species.

### DOMAIN 11 — Endangered Marine Megafauna, Bycatch & Coral Reefs (`W-09`)
- **Ganges River Dolphin (*Shushuk*) & Irrawaddy Dolphin:** current population estimates, annual deaths (exact causes: gillnet entanglement, boat propeller strike, pollution, noise, Halda/Sundarbans/Meghna hotspots!).
- **Sea Turtles (Olive Ridley, Green, Hawksbill):** nesting decline (St. Martin's, Sonadia, Teknaf, Cox's Bazar), trawler/gillnet bycatch, artificial beach lighting, egg poaching, stray dogs.
- **Sharks, Rays & Sawfish:** accidental/targeted catch, fin trade, lack of species-level landing monitoring.
- **St. Martin's Island Coral Reef & Seagrass:** bleaching events, tourist plastic/sewage/anchoring damage, coral cover % decline, carrying-capacity breaches.
- **Swatch of No-Ground (MPA) & Marine Protected Areas (Nijhum Dwip, Teknaf, Sundarbans):** exact % of BD ocean under MPA vs **30×30 global target**, patrol/enforcement technology gaps!

### DOMAIN 12 — Bay of Bengal Industrial/Artisanal Vessel Safety, Cyclones & IUU Fishing (`W-08`)
- Total registered vs unregistered mechanized wooden trawlers & artisanal boats (~0.5M marine fishers!).
- **Annual Fishing Vessel Capsizes, Cyclones & Missing/Dead Fishers (2015–2026):** exact incidents, casualty counts, search-and-rescue gaps, VHF/AIS/GPS/EPIRB penetration rate (%) in BD artisanal fleets, cellular dead-zone distance offshore (km).
- **Piracy / Maritime Security & Transboundary Arrests:** Sundarbans/Bay piracy incidents, accidental border crossings (India/Myanmar) due to lack of GPS geofencing!
- **Fuel Waste & Unpredictable Catch Search:** diesel share of fishing trip cost (%), rising diesel prices in BD, lack of PFZ (Potential Fishing Zone) advisories & affordable fish-finding sonar for small boats.

### DOMAIN 13 — Oil Spills, Heavy Metals, Pesticides, Shipbreaking & Industrial Toxins (`W-15`)
- **Major Oil Spill Incidents:** 2014 Shela River (350,000+ L furnace oil — long-term ecological damage!), Pasur/Mongla/Karnaphuli/Sadarghat/Chattogram Outer Anchorage bilge & tanker spills (2015–2026).
- **Shipbreaking Industry (Sitakunda, Chattogram):** heavy metals (Pb, Cd, Cr, Hg, As), PCBs, asbestos, oil sludge leaking into intertidal sediments & local fish/shellfish!
- **Agrochemical/Pesticide Runoff** into rivers, haors & paddy-fish systems; heavy metal bioaccumulation & human health risk (THQ/HI/CR indices) in BD fish, shrimp, crab, oysters, mussels.

### DOMAIN 14 — Post-Harvest Loss, Fish Freshness, Formalin/Adulteration & Market Trust (`W-16`, `W-20`)
- Exact **post-harvest fish loss %** across BD value chains (capture vs aquaculture, physical loss vs quality/economic downgrade loss, value in BDT/year!).
- **Cold-Chain Deficit:** % of BD fish transported without refrigerated trucks, ice melting rates, EPS/corksheet (*cockshit*) breakage & pollution, cost of ice per trip, *aratdar*/middleman price suppression (farm-gate vs Dhaka retail price spread %!).
- **Freshness Fraud & Chemical Adulteration:** formalin fears (actual detected vs perceived consumer distrust!), ammonia/TMA spoilage, textile dyes/industrial colors sprayed on stale fish gills, unhygienic wet markets & landing ghats.

### DOMAIN 15 — Dried Fish (*Shutki*) Hygiene, Pesticides & Export Rejection (`W-17`)
- Size of BD *shutki* economy (Cox's Bazar Nazirartek, Sonadia, Maheshkhali, Dublar Char, Kuakata, St. Martin's, Sylhet *chepa*/fermented fish) — production MT, livelihoods, women's labor conditions & wage gap, child-labor concerns.
- **Pesticide & Insecticide Contamination:** exact banned chemicals detected in BD *shutki* (DDT, heptachlor, dieldrin, endosulfan, organophosphates, pyrethroids — peer-reviewed % samples contaminated & residue levels mg/kg!).
- **Weather Spoilage, Blowfly Larvae, Fungus (Aflatoxin), Microplastics & Moisture (>15%) Loss** during open beach drying; why diaspora/EU/UK export remains tiny compared to potential.

### DOMAIN 16 — Fisheries Processing Waste, Shrimp Shells, Fish Scales & Seaweed (`ChitoPure`, `W-18`)
- Annual volume of **shrimp head/shell waste**, crab shell waste, fish viscera, bones, heads & fish scales generated by BD processing plants (Khulna, Bagerhat, Chattogram, Cox's Bazar) & wet markets.
- Current disposal fate (open dumping, low-value drying, river discharge, odor/BOD pollution) vs unrealized value (chitin/chitosan, collagen, gelatin, hydroxyapatite, fish protein hydrolysate, fish oil/omega-3, bio-fertilizer).
- **Seaweed & Bivalve Aquaculture Gaps in BD** (`marine_bivalve`!): Cox's Bazar/St. Martin's/Teknaf/Moheshkhali seaweed (*Gracilaria*, *Hypnea*, *Caulerpa*) & green-mussel/oyster pilot yields, post-harvest drying/market bottlenecks, heavy metal risks.

### DOMAIN 17 — Policy, Regulatory, Financing, Data & Gender Barriers
- Exact laws & enforcement gaps: Protection & Conservation of Fish Act 1950 (amended), Marine Fisheries Act 2020, Bangladesh Biodiversity Act, Water Act, Solid Waste Management Rules 2021, Single-Use Plastic ban status & failures.
- **Access to Finance & Insurance for Fishers/Farmers:** formal bank loan share vs informal *dadon*/MFI interest rates (%), lack of parametric weather/disease aquaculture insurance, collateral barriers.
- **Data Blindness & Fragmentation:** lack of real-time pond/river/ocean telemetry, lack of Bangla digital advisory UX, farmer smartphone literacy & rural connectivity gaps (2G/3G/4G/no-signal).
- **Gender & Equity Gaps:** exact role of women in shrimp PL collection, crab fattening, *shutki* drying, fish processing, net mending, post-harvest vs unpaid/underpaid status & health hazards (standing in saline water — reproductive/skin health crisis!).

### DOMAIN 18 — Hardware, Supply-Chain & Tech-Adoption Barriers Inside Bangladesh
- Import duties/tariffs/HS-code friction on sensors, microcontrollers, DO probes, solar LiFePO4, BLDC thrusters, FTIR optics.
- **Maintenance & Reliability Failures in BD Field Conditions:** biofouling (algae/barnacles on probes), saltwater corrosion, monsoon humidity/lightning surges, theft/vandalism of unattended solar buoys/poles in rural canals, lack of local calibration labs & spare parts.
- Why previous BD agri/aqua-IoT pilots failed to scale past demo day!

---

## BONUS HIGH-VALUE SCRAPE: "ROOT-CAUSE 5 WHYS" + "TOP 15 UNADDRESSED WHITE-SPACE PROBLEMS"

After scraping Domains 1–18, synthesize:
1. **Top 15 Highest-Severity, Verified BD Problems NOT Yet Solved by `W-01`–`W-20`** (e.g., EHP/WSSV rapid pond-side molecular diagnostics, fish-scale collagen extraction, *dadon*-breaking parametric micro-insurance, algal-bloom early warning, floating water-hyacinth biogas harvesters, crab-box automated cleaning/salinity, Halda egg-loss monitoring, shipbreaking leachate barriers, women's saline-water protective gear, etc.) — ranked by **Economic Loss × Lives/Ecosystem Impact × Hult Prize Scalability × Hardware Feasibility in BD**.
2. **Exact Stakeholder Pain & Willingness-to-Pay (WTP) Matrix** — who hurts, how much BDT they currently lose/year, what workaround they currently pay for, and what **exact BDT price ceiling** they will actually pay!
3. **Top 25 Verifiable BD Researchers / Labs / Government Units / Cooperatives** ideal for **field pilots, lab validation, Letters of Intent (LOIs), and Co-PI grants** (UIHP, KGF, MoST, BAURES, WorldFish, DoF, BFRI).

---

## REQUIRED OUTPUT FORMAT (DO NOT DEVIATE — REPO-READY!)

Structure your final report into these exact **7** sections:

1. **Executive Intelligence Dashboard** (15–20 crisp, verified headline BD numbers with source URLs + Year + Confidence Tier + a `CONFLICTING_DATA` reconciliation box).
2. **Master 18-Domain Problem Encyclopedia** (deep prose + district/species tables + exact root-cause failure physics + direct URL/DOI on EVERY quantitative claim!).
3. **Project Validation Matrix (`W-01`–`W-20` + 5 Curated Repo Products)**: For EVERY code, rate `Problem Severity (1-10)`, `Evidence Strength (T1-T4)`, `Annual BD TAM (BDT & USD)`, `Exact Farmer/Buyer WTP`, `Biggest Risk / Assumption`, `Suggested Pivot or Upgrade`, and `Best Pilot District in BD`.
4. **Top 15 Unaddressed BD White-Space Opportunities (`W-21`–`W-35` Candidates)** with full 5-Whys analysis & Hult Prize fit score.
5. **Policy, Gender, Theft/Maintenance & Pilot-Failure Realism Audit** (why projects die in BD fields!).
6. **Contradictions, Retracted Studies & `DATA_GAP` Registry**.
7. **Structured JSON Export Block** (valid JSON array ready for Python ingestion into `bau_research.db` + our PDF scripts):

```json
[
  {
    "problem_id": "BD-PROB-001",
    "domain_num": 1,
    "topic_slug": "water_quality",
    "mapped_hult_codes": ["W-01"],
    "mapped_repo_products": ["AquaPatho"],
    "title": "...",
    "bangladesh_regions": ["Mymensingh (Trishal, Bhaluka)", "Jessore"],
    "affected_species_or_assets": ["Pangas", "Tilapia", "Carp"],
    "quantified_metrics": [
      {"metric": "...", "value": 0, "unit": "...", "year": "2024", "source_org": "...", "url_or_doi": "...", "tier": "T1"}
    ],
    "annual_loss_estimate_bdt": "...",
    "root_causes_5_whys": ["...", "...", "...", "...", "..."],
    "current_failed_workarounds": ["..."],
    "target_buyer_and_wtp_bdt": "...",
    "seasonality_peak": "...",
    "evidence_status": "VERIFIED | CONFLICTING | DATA_GAP",
    "bangladesh_context_summary": "...",
    "hult_sdg14_target": "14.4",
    "severity_score_10": 9.5,
    "field_risks_in_bd": ["Biofouling", "Theft", "Saltwater corrosion"]
  }
]
```

**Execute thoroughly — depth, precision, and verified primary citations beat brevity every single time.** Aim for **50+ distinct verified problem records**, **100+ unique verified citations/URLs**, and **zero filler**.

