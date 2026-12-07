"""
engine/agrotech_taxonomy.py
===========================
Taxonomy + classifier for the AgroTech / AgroMecha / Robotics venture section.

Every idea in ``data/exports/agrotech_product_ideas.json.gz`` is assigned:

* ``tracks``  – one or more fine-grained technology tracks (multi-label)
* ``pillar``  – the single primary pillar the idea is shown under
* ``is_hardware`` – whether the idea is a physical / machine / device product

Hardware-heavy tracks (robotics, mechanization, sensing) are detected with
curated keyword patterns against the idea text (and, for hardware products,
the tech stack).  Ideas that match none of them fall back to a track derived
from the catalogue category so that the whole 37k-idea catalogue is browsable.

The module is pure-Python and dependency-free so it can be shared by the API
(``api/agrotech.py``) and offline scripts.
"""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

TAXONOMY_VERSION = "2026.12.7"

# ─── Pillars ────────────────────────────────────────────────────────────────
# Order matters: an idea's primary pillar is the first pillar (in this order)
# that owns one of its tracks.
PILLARS: List[Dict[str, str]] = [
    {
        "id": "robotics",
        "label": "Robotics & Autonomy",
        "short": "Robotics",
        "icon": "bot",
        "color": "#7c3aed",
        "tagline": "Field robots, drones, autonomous vehicles, robotic harvesters and end-effectors.",
    },
    {
        "id": "agromecha",
        "label": "AgroMecha & Machinery",
        "short": "AgroMecha",
        "icon": "cog",
        "color": "#ea580c",
        "tagline": "Farm machinery, post-harvest equipment, irrigation, aqua & livestock automation.",
    },
    {
        "id": "sensing",
        "label": "Smart Sensing & IoT",
        "short": "Sensing & IoT",
        "icon": "radio",
        "color": "#0284c7",
        "tagline": "IoT nodes, machine vision, field sensors, handheld meters and rapid diagnostics.",
    },
    {
        "id": "digital",
        "label": "Digital AgroTech",
        "short": "Digital",
        "icon": "cpu",
        "color": "#16a34a",
        "tagline": "AI/SaaS platforms, farmer apps, agri-data, fintech and digital marketplaces.",
    },
    {
        "id": "bio",
        "label": "Bio-AgroTech",
        "short": "Bio-Tech",
        "icon": "dna",
        "color": "#db2777",
        "tagline": "Breeding & genomics tools, bio-inputs and engineered agro products.",
    },
]
PILLAR_IDS = [p["id"] for p in PILLARS]

# ─── Tracks ─────────────────────────────────────────────────────────────────
# ``pattern`` – matched against the lower-cased idea text (and tech stack for
#               hardware products).  ``None`` means the track is category-derived.
TRACKS: List[Dict[str, object]] = [
    # Robotics & Autonomy
    {
        "id": "robotics", "pillar": "robotics", "label": "Agri-Robots & Autonomous Machines",
        "pattern": r"\brobot(?:s|ic|ics)?\b|\bautonomous (?!irrigation|water|acoustic|monitoring|alert|decision|control\b)|\bself-driving\b|\bunmanned ground\b|\bugv\b|"
                   r"\bgripper|\bmanipulator|\bcobot|\bagribot|\bend-effector|\bswarm robot",
    },
    {
        "id": "drones", "pillar": "robotics", "label": "Drones & Aerial Systems",
        "pattern": r"\bdrones?\b|\buavs?\b|\bunmanned aerial|\bquadcopter|\bmulti-?rotor|\baerial spray",
    },
    {
        "id": "vision", "pillar": "sensing", "label": "Machine Vision & Edge AI",
        "pattern": r"computer vision|machine vision|image (?:analysis|recognition|processing|classification)|"
                   r"\bhyperspectral|\bmultispectral|thermal (?:imag|camera)|object detection|\byolo|"
                   r"\bcnn\b|convolutional|camera-based|image-based|photo-based|lidar",
    },
    # AgroMecha
    {
        "id": "field_machinery", "pillar": "agromecha", "label": "Field Machinery & Implements",
        "pattern": r"\btractors?\b|power tiller|(?<!sap )(?<!honey )(?<!energy )(?<!rainwater )(?<!water )\bharvesters?\b(?!-facing)|combine harvest|\breapers?\b|\bseeders?\b|"
                   r"seed drill|\btransplanters?\b|\bweeders?\b|\bsprayers?\b|\bplough|\bplow\b|\bridger|"
                   r"\bmowers?\b|\bbalers?\b|zero[- ]till(?:age)? drill|\bpuddler|\bapplicators?\b|\bdibbler|"
                   r"farm machinery|agricultural machinery|\bmechani[sz](?:ation|ed)\b|custom[- ]hiring|"
                   r"machine[- ]transplant|transplanting (?:machine|equipment)|drum seeder|"
                   r"direct[- ]seed(?:ing|er)s? (?:machine|equipment|drum)|tire (?:inflation|pressure)|"
                   r"(?:sugar)?cane (?:cutter|cutting|harvesting|planting|planter)|fertili[sz]er (?:deep[- ]placement|applicator|spreader)",
    },
    {
        "id": "postharvest_machinery", "pillar": "agromecha", "label": "Post-Harvest & Processing Machinery",
        "pattern": r"\bdryers?\b|drying (?:unit|machine|system|chamber|tunnel)|\bthreshers?\b|threshing machine|"
                   r"\bhullers?\b|\bmill(?:s|ing)? (?:machine|unit|plant)|\bsorters?\b|sorting machine|"
                   r"\bgraders?\b|grading machine|\bparboil|\bextruders?\b|\bpelleti[sz]er|pellet mill|"
                   r"\bdecorticat|retting (?:machine|unit|tank)|\bpeelers?\b|\bslicers?\b|\bshredders?\b|"
                   r"\bgrinders?\b|\bchoppers?\b|oil expeller|packaging machine|\bwinnow|\bdehuller|\bdehusk|"
                   r"\bdepulp|processing machine|processing unit|cold storage unit|evaporative cool|"
                   r"zero[- ]energy cool|cool chamber|"
                   r"\bcrushers?\b|crushing (?:machine|unit)|sealing (?:machine|system)|vacuum seal|"
                   r"seed (?:treatment|treating|processing|cleaning) (?:machine|unit|plant)|"
                   r"(?:semi-)?automatic (?:[a-z-]+ )?machine|"
                   r"\b(?:cutting|peeling|washing|filling|mixing|grinding|packing|roasting|puffing|cleaning|deboning|"
                   r"filleting|scaling|husking|shelling|pressing|kneading|juicing|pasteuri[sz]ing|smoking|frying) machine",
    },
    {
        "id": "irrigation", "pillar": "agromecha", "label": "Smart Irrigation & Water Machinery",
        "pattern": r"(?<!heat )(?<!dosing )(?<!peristaltic )(?<!syringe )(?<!vacuum )\bpumps?\b|irrigation controller|smart irrigation|automated irrigation|automatic irrigation|"
                   r"\bdrip\b(?![- ]loss)|\bsprinkler|fertigation (?:system|unit|kit|controller|equipment|injector|tank)|awd (?:sensor|pipe|tube)|alternate wetting|"
                   r"water level (?:sensor|indicator)|solar irrigation|drainage gate|\bsluice|water[- ]level (?:controller|control (?:gate|unit|device))",
    },
    {
        "id": "aqua_automation", "pillar": "agromecha", "label": "Aquaculture Automation",
        "pattern": r"\baerators?\b|auto-?feeders?\b|automatic feeder|automated feed(?:er|ing)|\bras\b|"
                   r"recirculating aquaculture|\bbuoys?\b|dissolved oxygen (?:sensor|monitor|probe)|"
                   r"pond monitoring|smart pond|biofloc system|cage culture system|"
                   r"feed spreader|aerat(?:ion|or) controller|photoperiod controller|carbon-dosing|"
                   r"hatchery (?:incubation|temperature|salinity|water)[a-z -]{0,20}(?:controller|control (?:kit|system|device|unit))",
    },
    {
        "id": "livestock_automation", "pillar": "agromecha", "label": "Livestock & Poultry Automation",
        "pattern": r"milking machine|automatic milking|\bincubators?\b|\bhatchers?\b|\bbrooders?\b|poultry house|"
                   r"climate[- ]control(?:led)? (?:shed|house|barn)|fodder chopper|\btmr\b|feed mixer|"
                   r"smart collar|sensor collar|gps collar|neck collar|rumen bolus|estrus detection device|"
                   r"automated (?:cattle|poultry|livestock|dairy)|smart (?:barn|shed|coop|poultry house|dairy farm)|"
                   r"animal tracking|livestock wearable|wearable sensor|"
                   r"automated (?:supplementary |sheep |cattle |poultry )?feeders?|shed (?:cooling|ventilation|climate)|"
                   r"bull cooling|heat-stress (?:monitoring and )?control (?:kit|system)|milk(?:ing)? (?:chiller|cooling unit)",
    },
    {
        "id": "cea", "pillar": "agromecha", "label": "Greenhouse, Vertical & Controlled-Env Farming",
        "pattern": r"\bgreenhouses?\b(?! gas)|\bpolyhouses?\b|\bpoly-house|\bnet ?houses?\b|\bhydroponic|\baquaponic|"
                   r"\baeroponic|vertical farm|grow lights?|controlled[- ]environment agri|"
                   r"indoor farm|plant factory",
    },
    {
        "id": "energy", "pillar": "agromecha", "label": "Solar & Agri-Energy Systems",
        "pattern": r"\bsolar[- ](?:pump|dryer|tunnel|panel|pv|irrigation|cold|energy|thermal|"
                   r"greenhouse|lighting|light|charging)|\bbiogas|\bbiodigester|biomass (?:gasif|stove|boiler|fired)|"
                   r"\bphotovoltaic|agrivoltaic|renewable energy",
    },
    # Smart Sensing & IoT
    {
        "id": "iot_sensors", "pillar": "sensing", "label": "IoT Nodes & Field Sensors",
        "pattern": r"\biot\b|internet of things|\bsensors?\b|\btelemetry|\blora(?:wan)?\b|microcontroller|"
                   r"\barduino|\besp32|raspberry pi|data logger|weather station|gps tracker|"
                   r"npk (?:sensor|meter)|soil moisture (?:sensor|probe|meter)|handheld (?:meter|device|reader|scanner)|"
                   r"portable (?:device|meter|analy[sz]er|reader|scanner)",
    },
    {"id": "diagnostics", "pillar": "sensing", "label": "Rapid Diagnostics & Biosensors", "pattern": None},
    # Digital AgroTech
    {"id": "ai_saas", "pillar": "digital", "label": "AI & SaaS Platforms", "pattern": None},
    {"id": "mobile_extension", "pillar": "digital", "label": "Farmer Apps & Digital Extension", "pattern": None},
    {"id": "data_fintech", "pillar": "digital", "label": "Agri-Data, GIS & FinTech", "pattern": None},
    {"id": "marketplaces", "pillar": "digital", "label": "Marketplaces & Supply Chain", "pattern": None},
    # Bio-AgroTech
    {"id": "genomics_tools", "pillar": "bio", "label": "Breeding, Genomics & Research Tools", "pattern": None},
    {"id": "bio_inputs", "pillar": "bio", "label": "Bio-Inputs & Engineered Products", "pattern": None},
]
TRACK_BY_ID = {t["id"]: t for t in TRACKS}

# Catalogue category -> fallback track when no keyword track matched.
CATEGORY_TRACK = {
    "Diagnostic Kits & Biosensors": "diagnostics",
    "AgTech SaaS & AI Platforms": "ai_saas",
    "Mobile Apps & Digital Extension": "mobile_extension",
    "Agri Data, GIS & FinTech Platforms": "data_fintech",
    "Agri-Marketplaces & Supply Chain": "marketplaces",
    "Breeding, Genomics & Research Tools": "genomics_tools",
    "Biotech, Smart Inputs & Engineered Products": "bio_inputs",
    "Hardware, IoT & Smart Machinery": "iot_sensors",
}

HARDWARE_TYPES = {
    "hardware device", "point-of-care hardware device",
    "hardware device / diagnostic kit", "hardware device + data service",
}
# "Physical product" is mostly fertilisers, feeds and packaging; it only counts
# as hardware when the product named in the idea's head is equipment.
PHYSICAL_PRODUCT = "physical product"

# Tracks whose keywords are trusted inside the tech-stack text even when the
# idea itself is software (e.g. "drone imagery" in a SaaS tech stack).
_TECH_STACK_TRUSTED = {"robotics", "drones"}

_COMPILED: List[Tuple[str, "re.Pattern[str]"]] = [
    (str(t["id"]), re.compile(str(t["pattern"])))  # text is lower-cased before matching
    for t in TRACKS
    if t["pattern"]
]

_PILLAR_RANK = {pid: i for i, pid in enumerate(PILLAR_IDS)}


MACHINE_PILLARS = {"robotics", "agromecha"}
# Tracks that name an actual machine (vs. a domain such as irrigation or greenhouses).
SOFTWARE_MACHINE_TRACKS = {"robotics", "drones", "field_machinery", "postharvest_machinery"}
_RX_BY_ID = dict(_COMPILED)
_EQUIPMENT_TRACKS = [str(t["id"]) for t in TRACKS
                     if t["pattern"] and (t["pillar"] in MACHINE_PILLARS or t["id"] in ("iot_sensors", "vision"))]

_LEAD_VERB = re.compile(
    r"^(?:(?:design|develop|build|manufacture|produce) and (?:sell|market|license|distribute)|"
    r"commerciali[sz]e|build|develop|launch|create|manufacture|produce|offer|sell|establish|design|"
    r"introduce|deploy|provide|set up|license|market|formulate)\s+"
)
_HEAD_CUT = re.compile(
    r"\s(?:that|which|for|to|with|using|by|where|as|enabling|providing|offering|combining|integrating|"
    r"designed|built|based|powered|targeting|aimed|allowing|so|bundled|licensed|formulated|sized|"
    r"retrofitted|tailored|optimi[sz]ed|sold|delivered|deployed|equipped|paired|linked|marketed|"
    r"adapted|trained|calibrated|validated)\s|[,;:(]|\s[—–-]\s"
)


def idea_head(idea_l: str) -> str:
    """The product noun phrase at the start of an idea pitch (lower-cased input)."""
    head = _LEAD_VERB.sub("", idea_l.strip())
    head = re.sub(r"^(?:an?|the)\s+", "", head)
    m = _HEAD_CUT.search(head)
    if m and m.start() > 14:
        head = head[: m.start()]
    return head


def is_hardware_idea(raw_type: str, category: str, idea: str = "") -> bool:
    rt = (raw_type or "").strip().lower()
    if rt in HARDWARE_TYPES or category == "Hardware, IoT & Smart Machinery":
        return True
    if rt == PHYSICAL_PRODUCT and idea:
        head = idea_head(idea.lower())
        return any(_RX_BY_ID[t].search(head) for t in _EQUIPMENT_TRACKS)
    return False


def classify(idea: str, tech_stack: str, raw_type: str, category: str) -> Tuple[List[str], str, bool]:
    """Return ``(tracks, primary_pillar, is_hardware)`` for one idea."""
    idea_l = (idea or "").lower()
    tech_l = (tech_stack or "").lower()
    hardware = is_hardware_idea(raw_type, category, idea_l)

    tracks: List[str] = []
    for tid, rx in _COMPILED:
        if rx.search(idea_l) or ((hardware or tid in _TECH_STACK_TRUSTED) and rx.search(tech_l)):
            tracks.append(tid)

    fallback = CATEGORY_TRACK.get(category)
    if fallback and fallback not in tracks:
        # Category-derived tracks are always attached so that e.g. a diagnostic
        # kit that mentions a "sensor" still appears under Diagnostics.
        tracks.append(fallback)
    if not tracks:
        tracks.append("ai_saas")

    # Robotics / AgroMecha are *machine* pillars.  A physical product earns
    # them from any matching track; software, inputs and services only when
    # the machine is the product itself (it appears in the idea's head,
    # e.g. "Drone spraying service…", "Tractor rental marketplace…") rather
    # than an incidental mention ("…fertigation additive", "…YOLO model").
    # The same goes for sensing tracks: an app that *uses* a YOLO model is a
    # digital product, a hyperspectral analytics platform is a vision product.
    pillar_tracks = tracks
    if not hardware:
        head = idea_head(idea_l)

        def sets_pillar(t: str) -> bool:
            rx = _RX_BY_ID.get(t)
            if rx is None or t == fallback:  # category-derived tracks always count
                return True
            if TRACK_BY_ID[t]["pillar"] in MACHINE_PILLARS and t not in SOFTWARE_MACHINE_TRACKS:
                return False
            return bool(rx.search(head))

        pillar_tracks = [t for t in tracks if sets_pillar(t)] or tracks
    pillar = min((str(TRACK_BY_ID[t]["pillar"]) for t in pillar_tracks), key=lambda p: _PILLAR_RANK[p])
    return tracks, pillar, hardware


RATING_POINTS = {"High": 3, "Medium-High": 2.5, "Medium": 2, "Low-Medium": 1.5, "Low": 1}
MAX_SCORE = 83  # 3*10 + 3*12 + 10 + 4 + 3 (see scripts/extract_agrotech_ideas.py)


def score_breakdown(feasibility: str, impact: str, max_citations: int, has_tech: bool, in_suite: bool) -> Dict[str, int]:
    """Transparent decomposition of the catalogue's opportunity score."""
    feas = int(round(RATING_POINTS.get(feasibility, 2) * 10))
    imp = int(round(RATING_POINTS.get(impact, 2) * 12))
    cit = min(max(int(max_citations or 0), 0), 100) // 10
    tech = 4 if has_tech else 0
    suite = 3 if in_suite else 0
    total = feas + imp + cit + tech + suite
    return {
        "feasibility": feas,
        "impact": imp,
        "evidence": cit,
        "tech_readiness": tech,
        "flagship_fit": suite,
        "total": total,
        "max": MAX_SCORE,
        "percent": int(round(total / MAX_SCORE * 100)),
    }
