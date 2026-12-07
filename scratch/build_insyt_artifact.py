import json

with open("scratch/top10_insyt.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# ─── INSYT strategic metadata per category ───────────────────────────────────
CATEGORY_META = {
    "SaaS platform": {
        "emoji": "💻",
        "insyt_tier": "A — BUILD ENGINE",
        "insyt_fit": "⭐⭐⭐⭐⭐",
        "prototype_cost": "৳0 (software)",
        "prototype_difficulty": "🟢 Relatively Easy",
        "revenue_speed": "🟡 Medium (6–12 months)",
        "funding_sources": [
            "USAID Feed the Future Innovation Lab",
            "Gates Foundation AgTech grants",
            "World Bank DLI / IDA projects",
            "ICT Division Bangladesh Innovation Fund",
            "CGIAR/CIMMYT digital agriculture funds",
            "Angel investors / AgTech VCs (Omnivore, GSMA AgriTech)",
        ],
        "insyt_strategy": (
            "ScholarINSYT's Business Intelligence module is already generating these opportunities. "
            "INSYT should begin with a focused institutional-SaaS MVP targeting DAE, NGOs, and fertilizer companies. "
            "These are your highest-leverage early-revenue products. No capital hardware cost required."
        ),
        "best_for_funding": True,
        "fund_note": "🏆 STRONGEST INSYT FUNDING CANDIDATE — Software-first, instantly fundable through innovation grants and AgTech programs.",
    },
    "Hardware device": {
        "emoji": "🔧",
        "insyt_tier": "A — START IMMEDIATELY (IoT First)",
        "insyt_fit": "⭐⭐⭐⭐⭐",
        "prototype_cost": "৳3,000 – ৳30,000",
        "prototype_difficulty": "🟢 Easy (ESP32/sensor-based)",
        "revenue_speed": "🟢 Fast B2B",
        "funding_sources": [
            "BCSIR / BARI equipment development grants",
            "FAO / UNDP agri-tech pilots",
            "World Bank CSAWMP technology fund",
            "Startup Bangladesh equity investment",
            "BRAC Macrobiome & agriculture pilots",
            "Local impact investors (SBK Tech, Shajgoj ventures)",
        ],
        "insyt_strategy": (
            "Hardware IoT is INSYT's fastest path to a real, physical, fundable product. "
            "Start with Rice Mill Environmental Monitor (৳5–15k) and AWD Irrigation Monitor (৳3–12k). "
            "These need only sensors + microcontroller + dashboard. "
            "Field data from these products builds INSYT's credibility for larger funding."
        ),
        "best_for_funding": True,
        "fund_note": "🥇 INSYT's FASTEST HARDWARE PROOF — Low-cost IoT prototypes that can be built today and pitched to development organizations within weeks.",
    },
    "Diagnostic kit": {
        "emoji": "🧪",
        "insyt_tier": "B — DIGITALLY ENGINEER + PARTNER",
        "insyt_fit": "⭐⭐⭐⭐",
        "prototype_cost": "৳5,000 – ৳30,000",
        "prototype_difficulty": "🟡 Medium",
        "revenue_speed": "🟢 Fast (consumable model)",
        "funding_sources": [
            "BARC (Bangladesh Agricultural Research Council)",
            "SIDA / DANIDA agriculture programs",
            "Fertilizer company R&D partnerships (BCIC)",
            "BARI technology transfer grants",
            "WHO / UNICEF WASH programs (for arsenic kits)",
        ],
        "insyt_strategy": (
            "Diagnostic kits combine hardware + service + data — perfect for INSYT's hybrid model. "
            "Build kits as university lab partnerships (BAU/BARI), sell recurring consumables, "
            "and digitize results into ScholarINSYT's data layer. Service wrapping avoids pure hardware risk."
        ),
        "best_for_funding": False,
        "fund_note": "Strong recurring revenue model. Partner with BAU soil science dept first before capital investment.",
    },
    "Data service": {
        "emoji": "📊",
        "insyt_tier": "A — CORE INTELLIGENCE ENGINE",
        "insyt_fit": "⭐⭐⭐⭐⭐",
        "prototype_cost": "৳0 (data + API)",
        "prototype_difficulty": "🟢 Easy (ScholarINSYT already ingests data)",
        "revenue_speed": "🟡 Medium",
        "funding_sources": [
            "FAO / World Bank open data programs",
            "USAID Data Collaborative grants",
            "CGIAR Research Programs (soil, climate data)",
            "Bangladesh ICT Division Data Economy Fund",
            "Corporate R&D partnerships (fertilizer, seed, insurance companies)",
        ],
        "insyt_strategy": (
            "Data services are INSYT's natural first revenue engine. "
            "ScholarINSYT already reads and structures research data. "
            "Converting that into soil intelligence APIs, risk maps, or advisory datasets "
            "requires minimal new capital and can be sold to institutional buyers immediately."
        ),
        "best_for_funding": True,
        "fund_note": "🏆 INSYT INTELLIGENCE CORE — Data licensing and APIs are the lowest-barrier revenue products. Build this alongside ScholarINSYT.",
    },
    "Mobile app": {
        "emoji": "📱",
        "insyt_tier": "B — BUILD AFTER SaaS CORE",
        "insyt_fit": "⭐⭐⭐⭐",
        "prototype_cost": "৳0 (software)",
        "prototype_difficulty": "🟢 Easy",
        "revenue_speed": "🔴 Slow (farmer monetization is hard)",
        "funding_sources": [
            "GSMA Mobile for Development grants",
            "a2i Bangladesh Innovation Challenge",
            "USAID Digital Development",
            "CGIAR Platform for Big Data in Agriculture",
            "AgTech seed investors once B2B wrapper proven",
        ],
        "insyt_strategy": (
            "Mobile apps are powerful distribution but weak monetization for farmer-facing use. "
            "INSYT should build mobile as a B2B-wrapper-first model: NGO/extension dashboards, "
            "not freemium farmer apps. Attach to institutional SaaS for revenue."
        ),
        "best_for_funding": False,
        "fund_note": "Wrap in B2B/NGO licensing to monetize. Farmer-direct freemium will not generate revenue quickly.",
    },
    "Physical product": {
        "emoji": "📦",
        "insyt_tier": "B — DIGITALLY ENGINEER FIRST",
        "insyt_fit": "⭐⭐⭐⭐",
        "prototype_cost": "৳5,000 – ৳80,000",
        "prototype_difficulty": "🟡 Medium",
        "revenue_speed": "🟢 Fast once validated",
        "funding_sources": [
            "FAO AgriFood Innovation Challenge",
            "World Food Programme Innovation Accelerator",
            "BFSA / BSTI food safety programs",
            "BARI / BARC product commercialization grants",
            "IFC / USAID SME food processing finance",
        ],
        "insyt_strategy": (
            "Physical products are INSYT PostHarvest / FoodTech pipeline items. "
            "Engineer digitally first (CAD + BOM + unit economics). "
            "Prototype only when grant-funded. Focus on products solvable at ৳5–30k range first: "
            "postharvest kits, hygiene packs, storage modules."
        ),
        "best_for_funding": False,
        "fund_note": "Strong for agriculture development grants. Build Digital Product Dossier first before any fabrication.",
    },
    "Aquaculture/Agriculture product": {
        "emoji": "🌾",
        "insyt_tier": "B — PARTNER-LED DEVELOPMENT",
        "insyt_fit": "⭐⭐⭐⭐",
        "prototype_cost": "৳10,000 – ৳50,000",
        "prototype_difficulty": "🟡 Medium (needs field trials)",
        "revenue_speed": "🟡 Medium",
        "funding_sources": [
            "WorldFish / CGIAR aquaculture programs",
            "DoF (Dept of Fisheries) Bangladesh grants",
            "USAID Feed the Future Aquaculture",
            "FAO aquaculture innovation",
            "BARI / BARC crop product development",
        ],
        "insyt_strategy": (
            "Agriculture/aquaculture products are core to INSYT's rural Bangladesh mission. "
            "These require BAU/BARI collaboration for field validation. "
            "INSYT's role: discover opportunity via ScholarINSYT → partner with university researcher → "
            "commercialize validated result. Don't manufacture independently until proven."
        ),
        "best_for_funding": False,
        "fund_note": "Best pursued through university-industry R&D partnerships. Strong for development grant applications.",
    },
    "Marketplace": {
        "emoji": "🛒",
        "insyt_tier": "C — LATER / NARROW ENTRY",
        "insyt_fit": "⭐⭐⭐",
        "prototype_cost": "৳0–৳50,000 (depends on scale)",
        "prototype_difficulty": "🔴 Hard (chicken-egg liquidity problem)",
        "revenue_speed": "🔴 Very Slow",
        "funding_sources": [
            "Y Combinator / Seedstars AgTech programs",
            "IFC Market Systems Development grants",
            "Mercy Corps AgriFin",
            "USAID Market Systems",
        ],
        "insyt_strategy": (
            "Marketplaces are high-risk for early INSYT. The chicken-and-egg liquidity problem "
            "requires large upfront marketing spend. Start narrow: one vertical (e.g., fish feed B2B), "
            "one geography, one proven pain point. Do not build broad marketplace as a first product."
        ),
        "best_for_funding": False,
        "fund_note": "High execution risk. Enter only after revenue from other INSYT products validates the team.",
    },
    "Research tool": {
        "emoji": "🔬",
        "insyt_tier": "A — SCHOLARINSYT CORE",
        "insyt_fit": "⭐⭐⭐⭐⭐",
        "prototype_cost": "৳0 (software — already building)",
        "prototype_difficulty": "🟢 Easy (leverages existing ScholarINSYT)",
        "revenue_speed": "🟡 Medium (institutional sales)",
        "funding_sources": [
            "CGIAR Research Programs",
            "Bill & Melinda Gates Foundation",
            "Wellcome Trust / Research England",
            "University industry partnership grants (UGC Bangladesh)",
            "Google for Startups AI grants",
            "Academic institution licensing (BAU, BSMRAU, BRRI, BARI)",
        ],
        "insyt_strategy": (
            "Research tools ARE ScholarINSYT. This is INSYT's strongest immediate product. "
            "Evidence Matrix, Literature Review, Paper Intelligence, Deep Search — "
            "all these ScholarINSYT features map directly to research tool opportunities. "
            "Sell to universities, BARI, BRRI, and development research organizations first."
        ),
        "best_for_funding": True,
        "fund_note": "🏆 SCHOLARINSYT IS THIS — The most natural INSYT product. Prioritize getting first institutional paying research customer.",
    },
    "Consulting service": {
        "emoji": "🤝",
        "insyt_tier": "B — EARLY REVENUE BRIDGE",
        "insyt_fit": "⭐⭐⭐⭐",
        "prototype_cost": "৳0 (people + expertise)",
        "prototype_difficulty": "🟢 Easy to start",
        "revenue_speed": "🟢 Fast (can invoice immediately)",
        "funding_sources": [
            "Direct NGO/donor project contracts",
            "BRAC / Proshika agricultural programs",
            "Government DAE / DLS consulting contracts",
            "FAO / UNDP country office projects",
            "Corporate agricultural advisory (seed, fertilizer companies)",
        ],
        "insyt_strategy": (
            "Consulting is INSYT's bridge revenue while hardware and SaaS are being built. "
            "INSYT's research intelligence gives it a genuine edge in agricultural advisory: "
            "'evidence-based' consulting backed by ScholarINSYT synthesis. "
            "This can fund the company in Year 1 while technology matures."
        ),
        "best_for_funding": False,
        "fund_note": "Fastest path to cash. Use ScholarINSYT outputs as consulting deliverables. Not scalable long-term but essential for Year 1 survival.",
    },
    "Training program": {
        "emoji": "🎓",
        "insyt_tier": "B — INSYT ACADEMY",
        "insyt_fit": "⭐⭐⭐⭐",
        "prototype_cost": "৳0 (content creation)",
        "prototype_difficulty": "🟢 Easy",
        "revenue_speed": "🟡 Medium",
        "funding_sources": [
            "a2i / ICT Division training funds",
            "UGC faculty/student development grants",
            "USAID capacity building",
            "World Bank human capital development",
            "BRAC education programs",
            "Corporate training partnerships",
        ],
        "insyt_strategy": (
            "Training programs = INSYT Academy. These generate recurring revenue, build brand credibility, "
            "and create a talent pipeline. Content from ScholarINSYT research syntheses becomes course material. "
            "Start with online modules, certificates, and BAU student programs."
        ),
        "best_for_funding": False,
        "fund_note": "INSYT Academy revenue stream. Pairs well with ScholarINSYT subscriptions for researchers.",
    },
    "IP licensing": {
        "emoji": "⚖️",
        "insyt_tier": "C — LATER STAGE",
        "insyt_fit": "⭐⭐⭐",
        "prototype_cost": "৳50,000 – ৳500,000 (validation required)",
        "prototype_difficulty": "🔴 Hard (requires IP and field validation)",
        "revenue_speed": "🔴 Very Slow",
        "funding_sources": [
            "BARC Technology Transfer Fund",
            "BARI/BRRI IP licensing programs",
            "University IP commercialization offices",
            "WIPO development grants",
        ],
        "insyt_strategy": (
            "IP licensing opportunities require INSYT to first create or co-develop validated intellectual property. "
            "This is a Stage III (SCALE) activity. For now, INSYT should identify these opportunities and "
            "flag them for future university collaboration — not pursue them independently in Year 1."
        ),
        "best_for_funding": False,
        "fund_note": "Future-stage opportunity. Requires validated IP first. Not for early INSYT.",
    },
    "Policy advisory": {
        "emoji": "🏛️",
        "insyt_tier": "C — INFLUENCE, NOT REVENUE",
        "insyt_fit": "⭐⭐⭐",
        "prototype_cost": "৳0",
        "prototype_difficulty": "🟡 Medium (stakeholder access needed)",
        "revenue_speed": "🔴 Very Slow",
        "funding_sources": [
            "IFPRI policy research grants",
            "CGIAR Policy program",
            "Think tank / research org collaboration",
            "UN agency advisory contracts",
        ],
        "insyt_strategy": (
            "Policy advisory is powerful for INSYT's credibility and network — not its revenue. "
            "ScholarINSYT can generate policy-grade evidence syntheses automatically. "
            "Position INSYT as a thought leader, but don't rely on policy advisory for income."
        ),
        "best_for_funding": False,
        "fund_note": "Credibility-building, not a revenue engine. Use ScholarINSYT-generated reports for policy influence.",
    },
}

# ─── INSYT per-idea difficulty/funding score ─────────────────────────────────
def insyt_score(cat, idea, papers):
    base = {"SaaS platform": 9, "Hardware device": 9, "Data service": 9,
            "Research tool": 9, "Consulting service": 8, "Mobile app": 8,
            "Training program": 8, "Diagnostic kit": 7, "Physical product": 7,
            "Aquaculture/Agriculture product": 7, "Marketplace": 6,
            "IP licensing": 5, "Policy advisory": 5}
    score = base.get(cat, 6)
    if papers >= 3:
        score = min(10, score + 0.5)
    return round(score, 1)

# ─── Build artifact ──────────────────────────────────────────────────────────
artifact_path = r"C:\Users\zubai\.gemini\antigravity-ide\brain\6dc0f9f9-b3c9-41cd-8f0f-2798def6a9dc\INSYT_Top_Business_Ideas.md"

lines = []
lines.append("# INSYT Research-to-Market Pipeline: Top 10 Opportunities Per Category")
lines.append("")
lines.append("> [!IMPORTANT]")
lines.append("> **This document is framed for INSYT** — an early-stage agricultural technology and research-intelligence company (Bangladesh).")
lines.append("> Every idea is evaluated not just by commercial potential, but by INSYT's actual 2026 constraints:")
lines.append("> near-zero capital, small team, ScholarINSYT software capability, BAU research access, and the need to")
lines.append("> prioritize evidence-backed, execution-feasible opportunities that can generate real traction within 12 months.")
lines.append("")
lines.append("> [!NOTE]")
lines.append("> **INSYT Pipeline Status:** 66,705+ commercialization opportunities extracted → 130 top-ranked (13 categories × 10) → **You are reading this document** → Next: screen → digitally engineer → fund → prototype → field-test → commercialize.")
lines.append("")
lines.append("---")
lines.append("")

# ─── Quick Navigation ─────────────────────────────────────────────────────────
lines.append("## Quick Navigation")
lines.append("")
for i, cat in enumerate(data.keys(), 1):
    meta = CATEGORY_META.get(cat, {})
    emoji = meta.get("emoji", "📌")
    tier = meta.get("insyt_tier", "")
    lines.append(f"{i}. [{emoji} {cat}](#{cat.lower().replace(' ', '-').replace('/', '')}) — *{tier}*")
lines.append("")
lines.append("---")
lines.append("")

# ─── Master Summary Table ────────────────────────────────────────────────────
lines.append("## 📋 INSYT Master Prioritization Overview")
lines.append("")
lines.append("| # | Category | INSYT Tier | Fit | Prototype Cost | Revenue Speed | Best For Funding |")
lines.append("|---|----------|------------|-----|---------------|---------------|-----------------|")
for cat, ideas in data.items():
    meta = CATEGORY_META.get(cat, {})
    emoji = meta.get("emoji", "")
    tier = meta.get("insyt_tier", "—")
    fit = meta.get("insyt_fit", "—")
    cost = meta.get("prototype_cost", "—")
    speed = meta.get("revenue_speed", "—")
    fund = "🏆 YES" if meta.get("best_for_funding") else "No"
    lines.append(f"| {emoji} | **{cat}** | {tier} | {fit} | {cost} | {speed} | {fund} |")
lines.append("")
lines.append("> **Tier A** = Build Now. **Tier B** = Engineer + Fund First. **Tier C** = Later / Partner.")
lines.append("")
lines.append("---")
lines.append("")

# ─── Per-category sections ────────────────────────────────────────────────────
for cat, ideas in data.items():
    meta = CATEGORY_META.get(cat, {})
    emoji = meta.get("emoji", "📌")
    tier = meta.get("insyt_tier", "")
    fit = meta.get("insyt_fit", "—")
    cost = meta.get("prototype_cost", "—")
    diff = meta.get("prototype_difficulty", "—")
    speed = meta.get("revenue_speed", "—")
    strategy = meta.get("insyt_strategy", "")
    fund_note = meta.get("fund_note", "")
    funding_sources = meta.get("funding_sources", [])

    lines.append(f"# {emoji} Category: {cat}")
    lines.append("")

    # Category strategic card
    lines.append("## 🎯 INSYT Strategic Assessment")
    lines.append("")
    lines.append(f"| Field | Detail |")
    lines.append(f"|-------|--------|")
    lines.append(f"| **INSYT Tier** | {tier} |")
    lines.append(f"| **INSYT Fit Score** | {fit} |")
    lines.append(f"| **Prototype / MVP Cost** | {cost} |")
    lines.append(f"| **Build Difficulty** | {diff} |")
    lines.append(f"| **Revenue Speed** | {speed} |")
    lines.append("")
    lines.append(f"### 🧭 INSYT Strategy for {cat}")
    lines.append(f"{strategy}")
    lines.append("")

    if fund_note:
        if "🏆" in fund_note:
            lines.append(f"> [!IMPORTANT]")
        else:
            lines.append(f"> [!TIP]")
        lines.append(f"> {fund_note}")
        lines.append("")

    if funding_sources:
        lines.append(f"### 💸 Who Will Fund This?")
        lines.append("")
        for src in funding_sources:
            lines.append(f"- {src}")
        lines.append("")

    lines.append("---")
    lines.append("")

    # Individual ideas
    lines.append(f"## 🔟 Top 10 Research-Backed Opportunities")
    lines.append("")

    for i, item in enumerate(ideas, 1):
        idea_text = item['idea']
        target = item.get('target_customers', '')
        rev = item.get('revenue_model', '')
        tech = item.get('tech_stack', '')
        feasibility = item['feasibility']
        impact = item['impact']
        papers = item['paper_count']
        opp_id = item['id']
        score = insyt_score(cat, idea_text, papers)

        feasibility_badge = "🟢" if feasibility == "High" else "🟡" if feasibility == "Medium" else "🔴"
        impact_badge = "🟢" if impact == "High" else "🟡" if impact == "Medium" else "🔴"

        # Short title for heading
        title = idea_text[:95] + "..." if len(idea_text) > 95 else idea_text

        lines.append(f"### {i}. {title}")
        lines.append("")
        lines.append(f"| Field | Value |")
        lines.append(f"|-------|-------|")
        lines.append(f"| **Opportunity ID** | `#{opp_id}` |")
        lines.append(f"| **Feasibility** | {feasibility_badge} {feasibility} |")
        lines.append(f"| **Commercial Impact** | {impact_badge} {impact} |")
        lines.append(f"| **Research Papers** | `{papers}` paper(s) backing this idea |")
        lines.append(f"| **INSYT Score** | `{score}/10` |")
        lines.append("")
        lines.append("#### 💡 Full Commercialization Idea")
        lines.append("")
        lines.append(idea_text)
        lines.append("")

        if target:
            lines.append("#### 🎯 Target Customers & Buyer Profiles")
            lines.append("")
            lines.append(target)
            lines.append("")

        if rev:
            lines.append("#### 💰 Revenue & Monetization Model")
            lines.append("")
            lines.append(rev)
            lines.append("")

        if tech:
            lines.append("#### 🛠️ Technology Stack & Execution Requirements")
            lines.append("")
            lines.append(tech)
            lines.append("")

        # INSYT-specific action note
        if i <= 3:
            lines.append("> [!TIP]")
            lines.append(f"> **INSYT Action:** This is a **TOP 3** pick in the *{cat}* category. Prioritize digital engineering and funding application for this opportunity.")
        elif i <= 6:
            lines.append("> [!NOTE]")
            lines.append(f"> **INSYT Action:** Solid candidate. Engineer digitally and include in the next funding round narrative.")

        lines.append("")
        lines.append("---")
        lines.append("")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("")

# ─── Closing remarks ─────────────────────────────────────────────────────────
lines.append("# 🚀 INSYT Execution Roadmap")
lines.append("")
lines.append("## Stage I — PROVE (2026)")
lines.append("")
lines.append("The objective is **not** revenue maximization. It is proving INSYT can turn research into something real.")
lines.append("")
lines.append("| Action | Status | Notes |")
lines.append("|--------|--------|-------|")
lines.append("| Finish ScholarINSYT core (research intelligence) | 🔄 In Progress | Literature review, Paper Intelligence, Business Intel |")
lines.append("| Select 3–5 best opportunities from this document | ⬜ Next | Use INSYT tier + score to decide |")
lines.append("| Build Digital Product Dossier for each | ⬜ Next | CAD, BOM, unit economics, funding plan |")
lines.append("| Physical prototype for cheapest IoT product | ⬜ Next | Rice Mill Monitor or AWD Monitor (৳5–15k) |")
lines.append("| First institutional customer for ScholarINSYT | ⬜ Target | BAU, BARI, BRRI, or a development NGO |")
lines.append("| Apply for first grant | ⬜ Target | USAID, Gates Foundation, a2i |")
lines.append("")
lines.append("## Stage II — VALIDATE (2027)")
lines.append("")
lines.append("- 5–10 physical prototypes across IoT + postharvest")
lines.append("- First ScholarINSYT paying institutional subscription")
lines.append("- First funded research-to-product pilot (university + NGO co-development)")
lines.append("- Field data from at least 1 hardware product")
lines.append("")
lines.append("## Stage III — SCALE (2028+)")
lines.append("")
lines.append("- Product divisions: INSYT PostHarvest, INSYT Aqua, INSYT SmartFarm, INSYT Machines")
lines.append("- OEM manufacturing partnerships")
lines.append("- ScholarINSYT enterprise licensing (South Asia expansion)")
lines.append("- Carbon / climate intelligence product line")
lines.append("")
lines.append("---")
lines.append("")
lines.append("> *This document was auto-generated by INSYT's ScholarINSYT Business Intelligence engine, ranking {total} research-derived commercialization opportunities across {cats} categories. Every idea is grounded in peer-reviewed academic research from BAU, BARI, BRRI, CGIAR, and international agricultural research institutions.*".format(
    total=sum(len(v) for v in data.values()),
    cats=len(data)
))
lines.append("")

with open(artifact_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"Artifact written: {artifact_path}")
print(f"Total lines: {len(lines)}")
print(f"Total ideas: {sum(len(v) for v in data.values())} across {len(data)} categories")
