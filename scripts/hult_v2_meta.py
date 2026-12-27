"""
scripts/hult_v2_meta.py
=======================
GOATED V2 Edition — Grounded strictly in:
  1. `Bangladesh Fisheries Problem Intelligence.pdf` (99 pages, 52 JSON records, 99 citations)
  2. `Untitled document.pdf` (49 pages, 64 global+BD entities, 12 failure post-mortems, FTO)

Includes:
  - Stress-Test Changelog (what V1 got wrong, what got CUT, what got UPGRADED!)
  - Verified 16-row Executive BD Dashboard (T1-T4 tagged!)
  - Conflicting Data / Media-Typo & Retracted-Paper Firewall
  - Exhaustive 12 Failure Post-Mortems (incl. eFishery $1.4B fraud!)
  - Bangladesh Ecosystem Audit (Fishtech BD, Aqualink, BRACU Duburi, BCSIR, BMD, Zannat)
  - 32 Non-Slop, Founder-Crafted Brand Names (ZERO AI slop!)
  - Reserve 5 Next-Up Ideas (W-26, W-30, W-31, W-34, W-35)
  - Top Verifiable BD Researchers/Labs, Markets, Funding, Open-Source Vault & Glossary.

CRITICAL: ALL numbers MUST be in English digits (0-9). ZERO Bengali digits.
"""

STRESS_TEST_CUTS_AND_FIXES = [
    (
        "CUT -> REPLACED",
        "#DC2626",
        "V1 W-03 (Biofloc Guardian, Sev 6.0)",
        "কোনো যাচাইকৃত BD ব্যর্থতার ডেটা নেই; 2019 পরবর্তী বাজার সংকুচিত!",
        "REPLACED by G-01: AquaPatho Rapid WSSV/EHP/AHPND LAMP/LFA Strip (Sev 10.0, Score 9.25!)"
    ),
    (
        "CUT -> REPLACED",
        "#DC2626",
        "V1 W-06 (MatsyaEye Mini-ROV, Sev 4.5)",
        "BD-তে খাঁচা চাষ মাত্র 10 ha (0.05%!); ঘোলা নদীতে 0 দৃশ্যমানতা; OpenROV Trident বন্ধ (Dec 2020)!",
        "REPLACED by G-02: Digital VGF & Parametric Ban-Insurance Ledger (Score 9.25, 0 hardware theft!)"
    ),
    (
        "CUT -> REPLACED",
        "#DC2626",
        "V1 W-05 (Bottom Gas Sniffer, Sev 7.0)",
        "H2S প্রোব দ্রুত পয়জনড হয়; কোনো যাচাইকৃত BD ক্ষতি ডেটা নেই; চাষিরা সস্তা জিওলাইট কেনেন।",
        "REPLACED by G-03 (W-32): Cyclone Remal Gher-Bund Alert & Rapid Mesh (Tk 721 - 2,241.65 cr verified loss!)"
    ),
    (
        "CUT -> REPLACED",
        "#DC2626",
        "V1 W-15 (OilSpill Drone Boat)",
        "বিরল দুর্ঘটনায় সারা বছর নৌকা বসে থাকে — আয় স্থায়ী নয়!",
        "REPLACED by G-04 (W-27): Vannamei Biosecurity & Permit Kit (24x-30x yield gap on >250k ha!)"
    ),
    (
        "FIXED ERROR",
        "#D97706",
        "V1 Marine Ban & Hilsa Claims",
        "V1 লিখেছিল '65-day ban', '62.58 g/day', '100% Sundarbans fish MPs', '1,601-3,813/kg sed.'!",
        "V2 updated: 58-day ban (Apr 15-Jun 11, 2025; ~81 overlap days FY24-25!), 67.80 g/day, Nawar 2023 (10.41/g GIT, 4.68/g muscle), Retracted 2019 shrimp paper EXCLUDED!"
    ),
    (
        "FIXED FLAW",
        "#0891B2",
        "V1 W-08 (LoRa SeaSafe Beacon)",
        "Dec 2026 কুতিবদিয়া ট্রলার ডুবেছে 80-90 km দূরে! LoRa সেখানে পৌঁছায় না!",
        "V2 upgraded: AIS Rx/Tx + Fog-Collision Alarm + VHF/Satellite Relay Black Box!"
    ),
    (
        "FIXED FLAW",
        "#0891B2",
        "V1 W-11 (Mobile Trash Boat)",
        "ঢাকায় দিনে 45M পলিথিন ব্যাগ! ভাসমান নৌকা কখনোই ওই প্রবাহ ছাঁকতে পারবে না।",
        "V2 pivoted: Static-Boom + Conveyor anchored at Dhaka's 130-150 river hotspots!"
    ),
    (
        "FIXED FLAW",
        "#0891B2",
        "V1 W-12 / W-17 / W-18 / W-16",
        "জেলেরা অবৈধ জাল ইচ্ছে করে ফেলে; শুঁটকিতে ভেজা ওজনের লোভে বিষ; 70% NaOH বর্জ্য; ক্রেতারা জীবন্ত মাছ চায়!",
        "V2 pivoted: Dockside buy-back (Bureo model), hermetic bags + dry-weight cert, enzymatic anti-CH4 chitosan, B2B/export-only freshness & route crates!"
    ),
    (
        "HONESTY AUDIT",
        "#059669",
        "V1 Fake WTP & Unverified % Savings",
        "V1 দাবি করেছিল 'সব কৃষক X টাকা দেবেন', '35% আয় বাড়বে', '95% মৃত্যু কমবে'!",
        "V2 rule: ALL BD WTP ceilings & unverified TAM are explicitly tagged DATA_GAP — pilot test first!"
    ),
]

VERIFIED_DASHBOARD = [
    ("Total Fish Production", "5.018M MT (50.18L MT)", "FY 2023-24", "[T1] DoF Yearbook 41st ed."),
    ("Sub-Sector Split", "Culture 59.34% | Capture 28.13% | Marine 12.53%", "FY 2023-24", "[T1] DoF Static"),
    ("Per-Capita Fish Intake", "67.80 g/person/day (~60% animal protein)", "FY 2023-24", "[T1] DoF (Target 60g)"),
    ("Total Fishery Exports", "BDT 4,531.86 cr (~77,000 MT; ~Tk 589/kg)", "FY 2023-24", "[T1] DoF / EPB"),
    ("Shrimp Export Slump", "USD 529M (FY15-16) -> <USD 300M; Jul-Oct FY26-27: -20.3% YoY", "2015-2026", "[T1] BB BOP / EPB"),
    ("Bagda vs Galda Skew", "47 Bagda (1,035.5 cr PL) vs 36 Galda (7.21 cr PL) = 143.6:1!", "FY 2023-24", "[T1] DoF (+26.1% Galda price)"),
    ("Bagda vs Vannamei Yield", "~500 kg/ha vs 12-15 t/ha (>250,000 ha vs India 102k ha)", "2025", "[T4] BFFEA / Dhaka Trib."),
    ("Hilsa 8-Year Low", "5.00L MT (-12.43% vs 5.71L); Jul-Aug 2025: -38.93% YoY!", "FY 2024-25", "[T4] Observer / DoF"),
    ("Marine Ban Revised", "65 days -> 58 days (Apr 15-Jun 11); ~81 overlap days in FY24-25", "2025", "[T3/T4] Marine Rules 2023"),
    ("Marine Catch Contraction", "Artisanal -21% (-12% in FY24-25) | Industrial -15%", "FY21-FY25", "[T3] Shahariar et al. 2026"),
    ("Cyclone Remal Loss", "Tk 721 cr (prelim) to Tk 2,241.65 cr (broad capex+stock)", "May 2024", "[T4] News24 / Daily Star"),
    ("Dhaka Rivers & Feed", "BOD 20-80 mg/L; DO down to 0.1 mg/L | Avg Feed Tk 85,000/t (+25%)", "2024-25", "[T4] Daily Star / USDA"),
    ("Plastic & Bay Leakage", "977,000 t/yr (31% nat'l / 37.2% Dhaka); ~200,000 t/yr to Bay", "2020-24", "[T1] World Bank / UNDP"),
    ("Sundarbans Fish MPs", "10.41/g (GIT) & 4.68/g (muscle); <1mm black & PA/nylon", "2023", "[T2] Nawar & Rahman (STE)"),
    ("Olive Ridley Deaths", "68 dead in 2 days (Jan 2025); beach deaths TRIPLED (2026)!", "2025-26", "[T4] BORI / Bonik Barta"),
    ("PHL & Shutki DDT", "20-30% chain PHL (17.75% marine); rainy DDT up to 1,107.4 µg/kg", "2008-25", "[T1/T2] WFP/FAO; Hassan"),
]

CONFLICTS_AND_RETRACTIONS = [
    ("RETRACTED — EXCLUDED", "2019 MPB Penaeid shrimp microplastics paper (tagged RETRACTED; anomalous Chemosphere DOI 10.1016/j.chemosphere.2019.124688). NEVER cite in pitch!"),
    ("100x Plastic Typo", "Prothom Alo (Dec 2026) printed '97.7M t/yr' — actual WB baseline is 977,000 t/yr (9.77 lakh t). Reject 97.7M!"),
    ("1,000x Export Typo", "BSS/Prothom Alo (Aug 2025) printed 'USD 127.38B' leather in 1 month (total exports were $4.77B). Reject!"),
    ("Halda 'Record' Error", "2025 headline called >14,000 kg a 'record' — actual all-time record is 25,536 kg (2020)! 2024 crashed near zero."),
    ("ResearchGate Bleed", "Do NOT attach '13.9±3.9 MPs/kg dry sediment' or '9,471 beach items' to Nawar & Rahman (2023) — adjacent-card bleed!"),
    ("Shutki & PHL Bounds", "Shutki: 13% traces (May 2025) vs lingering DDT (Oct 2026) vs 100% DDT+ (2007-10). PHL: 3.14-6.36% market vs 17.75% marine vs 20-30% full chain."),
    ("Remal & Fleet Gaps", "Remal: Tk 721 cr vs Tk 2,241.65 cr (3.11x scope gap). Boats: 28,575 (FY23-24) vs ~68,000 (FY14-15). Tag CONFLICTING!"),
    ("WTP & SRDI 2024 Gaps", "ALL exact BD WTP ceilings, exact annual WSSV BDT loss, EU RASFF rejections, Biofloc collapse %, & SRDI 2024 district dS/m tables = DATA_GAP!"),
]

FAILURES_POST_MORTEMS = [
    ("1. eFishery (Indonesia, 2013-2025)", "FLAGSHIP FRAUD COLLAPSE", "Raised ~$315M ($1.4B peak val!). FTI probe found >75% fake sales (~$600M inflated in 9M 2024), $16M fake profit vs -$35.4M real loss, only 6,300 actual feeders (Startup Graveyard) / 24k facilities vs 400k claimed (1.6%-6.0% real!). >1,000 jobs cut; founder sentenced 9 yrs (reduced to 6 yrs appeal Jul 2026); <10¢/$ investor recovery.", "Lesson: Build 'anti-eFishery transparency' — cryptographic hourly heartbeats, mobile-money direct pay, audited feeder EBITDA!"),
    ("2. OpenROV Trident / Sofar (Ended Dec 2020)", "HARDWARE DISCONTINUED", "Consumer underwater ROV completely discontinued & support ended Dec 31, 2020 despite massive Kickstarter hype.", "Lesson: Do NOT sell hobby ROVs to consumers — pivot to B2B inspection services or skip turbid-river ROVs!"),
    ("3. NFDB / OICL India Insurance (2021)", "POLICY FLAW", "Aquaculture insurance pilot EXCLUDED infectious disease mortality — leaving shrimp farmers exposed to their #1 killer (WSSV/EHP)!", "Lesson: Pair AquaPatho rapid strips to make disease ACTUALLY insurable!"),
    ("4. Aqualink BD Field Rollout (2025-26)", "BD ADOPTION FRICTION", "Unreliable rural internet, conservative farmer skepticism, HW/SW funding drought & heavy trade-fair education costs.", "Lesson: Offline-first edge hardware + Bangla SMS/voice + trusted feed-dealer bundling!"),
    ("5. Fishtek Anti-Depredation Pinger", "TECHNICAL LIMITS", "Dolphins habituate if sound repeats; O-ring seals fail with sand/dryness; short 175-hr immersion battery on high-power unit.", "Lesson: Potted O-ring-free epoxy build + randomized harmonic bursts + seasonal duty cycling!"),
    ("6. Bureo Ghost-Gear Hauling Exclusion", "COST REALITY", "Bureo NetPlus (17.8M lbs recycled!) explicitly REFUSES submerged ghost-gear hauling as too costly & dangerous — buys dockside ONLY!", "Lesson: Don't build expensive deep-sea retrieval robots; run cash dockside buy-back hubs!"),
    ("7. Aquabyte Capital Intensity", "UNIT ECONOMICS", "Raised $48.5M over ~8 yrs to hit $16.3M rev; ~$100K/yr early ACV; headcount trimmed 79 -> 67 (Oct 2024).", "Lesson: Clear-water salmon cameras do NOT fit turbid $200 smallholder ponds!"),
    ("8. Libelium Ions Single/Double (Jun 2020)", "SKU BLOAT", "Discontinued Single & Double ion probe SKUs, consolidating to PRO only.", "Lesson: Keep minimum SKUs early — probe calibration & spares kill startups!"),
    ("9. Ocean Cleanup Interceptor", "DONOR DEPENDENCY", "Printed as USD$700,00 (>$700K/unit context!) — totally reliant on sovereign/donor grants, impossible for municipal BD capex.", "Lesson: Build ultra-cheap modular static booms + conveyors for Dhaka's 130-150 river hotspots!"),
    ("10. Chitosan Feedstock & Fungal Wall", "SUPPLY & COST", "El Niño / disease shocks cut shrimp shell supply; fungal chitosan costs +20%-30% more to extract, though GRAS/EU covers fungal only!", "Lesson: Dual feedstock (shrimp + BSF insects) + start in 75-85% DD industrial/feed grades!"),
    ("11. BD Retail 'Turtle Light' Trap", "MARKET MISMATCH", "Local retail only sells fish-ATTRACTING torpedo LEDs (Tk 177-235) & pet tank lamps (Tk 299) — NOT marine turtle deterrents!", "Lesson: Verify wavelength (520 nm green) & test in Bay of Bengal before selling!"),
    ("12. Paper-Ban Enforcement Breakdown", "BD REALITY", "Dhaka uses ~45M polythene bags/day after a 2002 ban; DDT lingers 29 yrs after 1997 ban; St. Martin's DoE has 2 staff & 0 officers!", "Lesson: NEVER build a startup that depends only on govt fines — attach cash/EPR/VGF incentives!"),
]

BD_ECOSYSTEM_ENTITIES = [
    ("Fishtech (BD) Limited", "Commercial Aquaculture Group", "Mymensingh, Patuakhali, Cox's Bazar", "DEPLOYED (TRL 8-9)", "10,000+ farmers claimed; water telemetry, acoustic feeding, IPRS/RAS/biofloc, nano-bubble tilapia, ISO Real-Time PCR lab, SPF Bagda & all-male Golda PL, probiotics.", "No public prices/RCTs; centralized PCR needs sample shipping."),
    ("Aqualink Bangladesh Ltd.", "Startup (Orange Corners '25)", "Tejgaon, Dhaka", "DEPLOYED (TRL 7-8)", "90+ clients; pond telemetry/aeration + AquaSense cold-room monitoring (targets 5,000 farmers).", "Rural internet outages, farmer skepticism, HW/SW funding squeeze."),
    ("BRAC University Duburi", "University Robotics Team", "Dhaka", "PROTO (TRL 3-4)", "RoboSub 2025 TDR submersible w/ bottom camera & trash grabber.", "Competition-only prototype; no commercial river/pond pilot."),
    ("BCSIR Dhaka Labs", "Govt Analytical Lab", "Dhaka", "PUBLIC LAB (TRL 9)", "Dec 2024 fee schedule: Formaldehyde/Chitosan ASTM = Tk 25,000; drying test (140°C) = Tk 3,000.", "Analytical fees ONLY — zero portable field hardware."),
    ("BMD Marine Warning Portal", "Govt Weather Agency", "National / Marine", "PUBLIC PORTAL (TRL 9)", "Free live marine warnings & radar imagery.", "Web-only — completely unreachable 80-90 km offshore!"),
    ("Zannat Engineering (Othoba)", "Commercial Retail", "National", "RETAIL (TRL 9)", "Twinkle torpedo fish-ATTRACTING LED net light (BDT 177-235).", "Attracts fish — NOT turtle/bycatch deterrent!"),
]

OPEN_SOURCE_VAULT = [
    ("OpenCTD (Hackaday / GitHub)", "G-05, G-08 (Salinity / Buoy)", "DATA_GAP (check LICENSE)", "Low-cost oceanographic CTD logger + bench-test board (hackster.io OpenCTD ecosystem)."),
    ("OceanPulse-Public (triccyx)", "G-05, G-08", "DATA_GAP (check LICENSE)", "UML HW/SW architecture wrapping OpenCTD (I2C, 1-Wire, SMA) — github.com/triccyx/OceanPulse-Public."),
    ("Cave Pearl Project", "G-05, G-07, G-10", "DATA_GAP (check LICENSE)", "Field-hardened DIY underwater logger + GPS PPS/RTC drift code — thecavepearlproject.org."),
    ("Tidal Vision Patent Profile", "G-19 (ChitoPure) — FTO!", "7 families (5 granted)", "Pub AU-2025254358-A1; avoid Tidal-Tec FR & pharma nano-gel claims — stay industrial 75-85% DD!"),
    ("Sprint-2 OSS Hunt Queue", "G-06, G-09, G-13, G-14", "Verify MIT/Apache/CERN", "Next scrape: BlueRobotics ArduSub, OpenFlexure, Public Lab Nile-Red, OpenEcho, Roboflow datasets, Edge Impulse!"),
]

# 32 GENUINELY HUMAN, ICONIC, NON-AI-SLOP BRAND NAMES!
TEAM_NAME_GROUPS_V2 = [
    (
        "Group 1: Pure Bangla One-Word Brands (Real, Grounded, Zero Cringe)",
        "#0B3C5D",
        [
            ("Gher", "ঘের — coastal shrimp pond", "G-01, G-04, G-07", "Built for the tidal ponds that feed a delta."),
            ("Majhi", "মাঝি — boatman / helmsman", "G-10, G-09, G-02", "Navigation, safety & dignity for every boat."),
            ("Shushuk", "শুশুক — Ganges river dolphin", "G-11, G-15, G-14", "Quiet rivers where dolphins and fishers share water."),
            ("Dhaara", "ধারা — river current", "G-08, G-13, G-16", "Engineering clean flow from headwaters to sea."),
            ("Char", "চর — river sandbar / island", "G-09, G-12, G-02", "Mapping the shifting channels of the Padma-Meghna."),
            ("Bhasan", "ভাসান — floating craft", "G-05, G-13, G-20", "Low-cost floating tools for working waters."),
            ("Khep", "খেপ — one fishing trip/cast", "G-12, G-14, G-02", "Proof, price & safety on every single catch."),
            ("Shor", "স্বর — voice / sound", "G-06, G-11, G-09", "Listening below the waterline to stop waste."),
        ],
    ),
    (
        "Group 2: Crisp Maritime & Craft One-Word Names (Patagonia / Bureo / Stripe Vibe)",
        "#0891B2",
        [
            ("Brine", "লবণজল — sharp, elemental", "G-19, G-04, G-07", "Turning coastal waste and salt into lasting value."),
            ("Sluice", "স্লুইস গেট — industrial honest", "G-07, G-03, G-08", "Tidal control built to survive cyclones."),
            ("Shoal", "মাছের ঝাঁক / অগভীর চর", "G-09, G-02, G-12", "Where fish gather and livelihoods begin."),
            ("Keel", "নৌকার তলকাঠ — structural spine", "G-10, G-09, G-14", "Hardware engineered to outlast the monsoon."),
            ("Gill", "মাছের ফুলকা — respiration", "G-01, G-05, G-17", "Keeping every pond breathing and every catch fresh."),
            ("Silt", "পলিমাটি — delta sediment", "G-09, G-16, G-03", "Real data for muddy rivers where cameras fail."),
            ("Saltline", "লবণের সীমারেখা", "G-07, G-04, G-16", "Defending sweetwater crops from the rising sea."),
            ("Dryline", "আর্দ্রতা-মুক্ত সিল", "G-18, G-20", "Zero-pesticide coastal drying, built for export."),
        ],
    ),
    (
        "Group 3: Circular, Direct & Action Names (Instant Investor Clarity)",
        "#0D9488",
        [
            ("Dockside", "ঘাটের পাশে — Bureo-style", "G-14, G-12, G-17", "Cash buy-back for gear right where boats land."),
            ("Netback", "জাল ফেরত ও রিসাইকেল", "G-14, G-11", "Paying fishers to pull nylon out of the Bay."),
            ("Shellwork", "চিংড়ির খোসা কারখানা", "G-19 (ChitoPure)", "Industrial chitosan & feed from shrimp waste."),
            ("Coldbox", "সহজ অফ-গ্রিড কোল্ড চেইন", "G-20", "Chilled fish without ice melt or corksheet waste."),
            ("Clear Gill", "পরিষ্কার ফুলকা — ডায়াগনস্টিক", "G-01, G-17", "Five-minute disease checks before ponds crash."),
            ("Nuna", "নুনা — উপকূলীয় নোনা", "G-04, G-07, G-08", "Thriving aquaculture on salt-stressed shores."),
            ("Haor", "হাওর — উত্তর-পূর্বের জলাভূমি", "G-20, G-02, G-05", "Protecting monsoon harvests for inland fishers."),
            ("Baor", "বাওড় — যশোর-খুলনার অক্সবো লেক", "G-05, G-06, G-08", "Community science for Bengal's working lakes."),
        ],
    ),
    (
        "Group 4: Editorial Two-Word Names (Global Finals Stage Presence)",
        "#D97706",
        [
            ("Bengal Commons", "যৌথ সম্পদ ও ন্যায্যতার প্রতীক", "G-02, G-12, G-14", "Digital trust for 1.76 million registered fishers."),
            ("Delta Foundry", "বদ্বীপের হার্ডওয়্যার কারখানা", "Multi-Project", "Rugged water instruments forged in Bangladesh."),
            ("Third Tide", "উপকূলীয় জলবায়ু প্রতিরোধ", "G-03, G-07, G-16", "Outsmarting salinity, surges & shifting monsoons."),
            ("Red Mangrove", "সুন্দরবনের লাল ম্যানগ্রোভ", "G-16, G-15", "Holding plastic back from the world's largest nursery."),
            ("Open Water", "স্বচ্ছতা (Anti-eFishery!)", "G-06, G-01, G-02", "Every metric verified, every pond accountable."),
            ("Low Tide", "ভাটার সময় — শান্ত ও গভীর", "G-11, G-14, G-15", "Simple gear that works when the tide turns."),
            ("Tin & Tide", "গ্রামীণ উপকূলের বাস্তবতা", "G-03, G-18", "Practical steel and smarts for coastal co-ops."),
            ("First Catch", "প্রথম ও বৈধ শিকার", "G-12, G-08, G-02", "Better seed, legal catch, fair market price."),
        ],
    ),
]

TOP_5_BRAND_PICKS = [
    ("1. Clear Gill", "সবচেয়ে শক্তিশালী ডায়াগনস্টিক ব্র্যান্ড (`G-01 AquaPatho` + `G-17 FreshScan`) — মাত্র 2টি সাধারণ ইংরেজি শব্দ, zero AI-slop, ল্যাব ও কৃষক দু'জনেই 1 সেকেন্ডে বোঝেন!"),
    ("2. Majhi", "হুল্ট প্রাইজ লন্ডন স্টেজে 'Majhi' — 1 শব্দে আবেগ, ইতিহাস, সমুদ্র ও 5 লাখ জেলের গল্প! (`G-10 AIS/Fog`, `G-02 VGF Ledger`, `G-09 Char Sonar`)।"),
    ("3. Shellwork", "`G-19 ChitoPure` চিংড়ির খোসা বায়োরিফাইনারির জন্য একদম *Patagonia / Shellworks* লেভেলের ক্রাফট-ইন্ডাস্ট্রিয়াল ব্র্যান্ড!"),
    ("4. Dockside", "`G-14` জাল বাই-ব্যাক ও `G-12` বৈধ ইলিশ ঘাটের জন্য Bureo-র চেয়েও সহজ, মানুষের মুখে মুখে ঘোরার মতো নাম!"),
    ("5. Gher", "Stripe বা Plaid-এর মতো 4 অক্ষরের আইকনিক বাংলা স্টার্টআপ নাম — `G-04 Vannamei`, `G-03 Cyclone Bund`, `G-01 AquaPatho` এর জন্য একদম পারফেক্ট!"),
]

RESERVE_5_IDEAS = [
    ("W-26", "Mud-Crab (S. olivacea) Quarantine & WSSV-Free Seed Hub", "8.00 / 10", "WSSV detected in BD mud crabs (643 bp PCR+, Cox's Bazar & Satkhira) — wild crabs re-infect connected ghers!"),
    ("W-30", "Dhaka Stormwater Microbead & Mini-Packet Drain-Trap Network", "8.00 / 10", "1,200+ hotspots, 45M bags/day, 7,928M microbeads/mo — intercepts dirty film skipped by tokai BEFORE river entry!"),
    ("W-31", "Sitakunda Chitosan-Biochar Heavy-Metal & Cr(VI) Barrier", "7.25 / 10", "40-yr Cd up 7.5-12x, Cr(VI) 0.49 mg/L, ~30 fish spp. threatened across 7 km Sitakunda intertidal mudflats!"),
    ("W-34", "Halda Tide/DO/Noise-Alert Telemetry & Egg-Collector Dispatch", "7.75 / 10", "2024 near-zero collapse vs 25,536 kg (2020) — 700 collectors on manual night watch (Champion: Prof. Kibria, CU)!"),
    ("W-35", "Invasive Suckerfish Capture & Heavy-Metal-Screened Feed Line", "7.50 / 10", "Buriganga suckerfish ~Tk 70/kg vs avg aqua feed Tk 85/kg — concrete domestic biomass for SynbioFeed!"),
]

TOP_BD_PARTNERS = [
    ("DoF FRSS & Marine Office", "Matshya Bhaban / Chattogram", "Yearbook validation, effort telemetry, G-09/G-10/G-14 pilots"),
    ("BFRI (Fresh / Brackish / Marine)", "Mymensingh / Paikgachha / Cox's Bazar", "G-01 AquaPatho, G-06 SynbioFeed, G-08 Hatchery trials"),
    ("Univ. of Dhaka (Fisheries & Microbiol.)", "Prof. Mohammad Shamsur Rahman (shamsur@du.ac.bd)", "G-01 WSSV PCR, LAMP validation & genomic panels"),
    ("CU Halda Lab & Zoology", "Prof. Monjurul Kibria / Prof. Md. Farid Ahsan", "W-34 Halda telemetry & G-11/W-28 sea-turtle protection"),
    ("BAU Food & Fisheries Tech / IIFS", "A.K.M. Nowsad Alam, S.Z. Islam, M. Khan, Saydur Rahman", "G-19 ChitoPure, anti-CH4 feed, NutriFish & validation"),
    ("Khulna Univ. (FMRT / Env. Sci.)", "Joyanta Bir / Dilip Kumar Dutta", "G-03, G-07, G-16 Sundarbans & WSSV seasonality"),
    ("NSTU & PSTU & BORI", "M.A.M. Siddique (NSTU) / PSTU GGGI / BORI", "G-15 microplastics, G-14 ALDFG nets, turtle strandings"),
    ("BFFEA, CODEC, WB PLEASE & Cox's DFO", "Nazmul Huda (DFO), Md. Mahady Hassan (WB)", "G-02 VGF ledger, G-04 Vannamei, G-19 shell LOI, G-13 booms"),
]

BD_MARKET_DIRECTORY = [
    ("TechShopBD (Online -> Courier)", "ESP32-S3 N16R8 (940-1,760 BDT), A02YYUW Waterproof Ultrasonic (2,950 BDT), pH Kit (2,650-9,820 BDT), TDS (2,305 BDT), Arduino Nano, Pi Zero 2W (4,500 BDT).", "Genuine boards & DFRobot probes; 2-5 day nationwide courier."),
    ("RoboticsBD (Online -> Courier)", "ESP32 NodeMCU (480 BDT), Turbidity (820 BDT), DO Gravity (24,480 BDT), RS485 DO (29,990 BDT), Bilge 1100 GPH (1,700 BDT), GPS NEO-6M (480-560 BDT), SIM800L (490-750 BDT), A7670C 4G (3,995 BDT).", "Largest local aqua-sensor & marine pump inventory."),
    ("Nawabpur & Patuatuli (Old Dhaka)", "10-20W Solar (1,300+ BDT), 12V SLA/LiFePO4 cells, 18650, TP4056, 775 motors, relays, PG7 glands, IP65 boxes, silicon wire.", "20%-35% wholesale savings for small-batch pilots."),
    ("Dholaikhal (Mechanical Hub)", "Worm-gear wiper motors, SS lead screws, bearings, MS/Alum frames, conveyor rollers, lathe welding.", "Best for G-07 Sluice Gate, G-13 Boom Conveyor, G-19 Tank."),
    ("Hatkhola Scientific & Katabon", "LAMP/PCR consumables, Nile Red, 0.45 µm syringe filters, 12V air pumps, micro-bubble rings, silicone tubing.", "Instant chemical/lab/hatchery prototyping in Dhaka."),
    ("Fab Lab BAU / Local 3D Print", "PETG waterproof shells, TPU gaskets, dark boxes (G-15), 3D funnels & probe shields (never PLA outdoors!).", "Cuts enclosure prototyping cost & weight drastically."),
]

FUNDING_PATHWAYS_BD = [
    ("Hult Prize Global Journey", "US$ 1,000,000 (~12 cr BDT)", "Campus -> Nationals -> Incubator -> Accelerator -> Finals (2-4 students; For-Profit, For-Good)."),
    ("UIHP (University Innovation Hub)", "Up to 150,000 BDT", "12-16 wk mentorship & student prototype grants across BAU, DU, BUET, SUST, KU, RU."),
    ("iDEA Project (ICT Division)", "Up to 1,000,000 BDT", "Non-dilutive pre-seed grant (idea.gov.bd) — needs working MVP + 1-min field video."),
    ("KGF / MoST / DoF Pilot Grants", "200,000 - 5,000,000 BDT", "Co-apply with a senior university PI (BAU, DU, CU, KU, NSTU, BFRI)."),
    ("World Bank PLEASE / UNDP / PKSF", "Field Pilots & Co-Funding", "Best fit for G-11/G-13/G-14 plastic & bycatch EPR + G-02 digital VGF!"),
]

GLOSSARY_TERMS = [
    ("LAMP / LFA Strip", "দামি PCR মেশিন ছাড়াই সাধারণ 65°C গরম পানিতে 30 মিনিটে চিংড়ির ভাইরাস (WSSV/EHP) চেনার প্রেগন্যান্সি-টেস্টের মতো স্ট্রিপ!"),
    ("WSSV & EHP", "বাগদা/গলদা চিংড়ির সবচেয়ে মারাত্মক ভাইরাস/পরজীবী — পুকুরে ঢুকলে 2-10 দিনে 70%-100% চিংড়ি মারা যায়!"),
    ("AIS (Automatic ID System)", "সমুদ্রে জাহাজ-ট্রলারের মধ্যে 20-40+ km দূরে অটো লোকেশন ও সংঘর্ষ-সতর্কতা পাঠানোর মেরিন রেডিও — LoRa-র চেয়ে অনেক শক্তিশালী!"),
    ("TRL (1-9)", "প্রযুক্তি কতটা প্রস্তুত তার স্কেল: TRL 3 = ল্যাব প্রোটোটাইপ, TRL 6 = পাইলট, TRL 9 = বাজারে বিক্রি হচ্ছে!"),
    ("FTO (Freedom to Operate)", "কোনো জিনিস বানানোর আগে চেক করা যে সেটা অন্য কারো পেটেন্ট কপি করছে কি না (যেমন Tidal Vision-এর 7টি পেটেন্ট ফ্যামিলি!)।"),
    ("DATA_GAP & WTP", "যে ডেটা সরকারি/গবেষণা রিপোর্টে এখনো নেই = DATA_GAP; ক্রেতা আসলেই সর্বোচ্চ কত টাকা দেবেন = WTP (কখনোই অনুমান করে বসাবেন না!)।"),
    ("EPR (Extended Producer Resp.)", "প্লাস্টিক বোতল/জাল উৎপাদনকারী কোম্পানিকে বর্জ্য সংগ্রহ ও রিসাইকেল করার খরচ দিতে বাধ্য করার নিয়ম।"),
    ("VGF & Dadon", "নিষেধাজ্ঞার সময় সরকারের দেওয়া চাল = VGF; জেলেদের চড়া সুদের মহাজনি ঋণ = দাদন (Dadon)।"),
    ("Unit Economics & Anti-eFishery", "1টি ডিভাইসের খরচ, বিক্রি ও পেব্যাক + আসল ডিভাইস হার্টবিট ও অডিটযোগ্য ডেটা (যাতে eFishery-র মতো স্ক্যাম অসম্ভব হয়!)।"),
    ("Biofouling & IP68", "পানির সেন্সরে শ্যাওলা/ঝিনুক জমে রিডিং নষ্ট হওয়া = Biofouling; পানির নিচে 100% সিল = IP68।"),
    ("Enzymatic Chitosan (75-85% DD)", "কড়া 70% NaOH এর বদলে কম ক্ষার/এনজাইমে খোসা থেকে তৈরি শিল্প-গ্রেড কাইটোসান — নিরাপদ ও পেটেন্ট-ফ্রি!"),
    ("Hermetic Storage Bag", "বাতাস ও বর্ষার আর্দ্রতা 100% ঠেকানো ব্যাগ — যা শুঁটকিতে পোকা ধরা ও DDT ছিটানো বন্ধ করে!"),
]

PITCH_SCRIPT_V2 = [
    ("0:00 - 0:35", "Hook (Real Verified BD Story)", "'On December 13, 2026, a Kutubdia fishing boat sank 85 km offshore in dense fog—10 fishers went missing with ZERO last-known coordinates.' (অথবা Satkhira WSSV 70-100% wipeout / Cox's Bazar 3x turtle stranding!)"),
    ("0:35 - 1:15", "Verified Problem + Honest Gaps", "'DoF FY23-24 shows 5.018M MT fish—yet artisanal catch fell 21%, Hilsa hit an 8-year low (5.00L MT), and shrimp exports fell from $529M to under $300M. Every dollar we claim is tagged verified T1-T2; gaps are being tested in our pilot.'"),
    ("1:15 - 2:10", "Solution + Live MVP Demo", "হাতে প্রোটোটাইপ দেখান! 'Meet [Clear Gill / Majhi / Shellwork]. Built locally for [X] BDT—fixing the exact root failure that stopped global competitors (offline-first, no fine-only enforcement, anti-eFishery audited heartbeats).'"),
    ("2:10 - 2:55", "Business Model + Anti-Fraud", "'We do NOT rely on donations. We charge [B2B / Deposit / EPR / SaaS], with live cryptographic device telemetry so investors verify every single active unit—never repeating eFishery's collapse.'"),
    ("2:55 - 3:30", "Measurable SDG 14 Impact", "Show pilot baseline + 2030 target (e.g., X hatcheries WSSV-screened, Y tons nylon bought back dockside, Z fishers covered by AIS/VGF ledger)."),
    ("3:30 - 4:00", "Team + Pilot LOIs + Ask", "'Our 4-member team pairs Fisheries, Robotics, AI & Finance, piloting with [DU/CU/BAU/KU/DFO partner]. With $1M, we scale across Bangladesh, India & Vietnam by 2030.'"),
]
