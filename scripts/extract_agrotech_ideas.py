"""
scripts/extract_agrotech_ideas.py
=================================
Extracts, deduplicates, cleans, classifies, and scores all AgroTech product
ideas from `database/bau_research.db` (both the 13 fused Research Tools
Product Suites and all unique AgroTech items across `commercialization_opps`).

Outputs:
  - data/exports/agrotech_product_ideas.json.gz
"""

import gzip
import json
import re
import sqlite3
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
OUT_PATH = ROOT / "data" / "exports" / "agrotech_product_ideas.json.gz"

NON_PRODUCT_TYPES = {
    "Consulting service",
    "Training program",
    "Policy advisory",
    "IP licensing",
    "Advisory service",
    "Engineering consulting service",
    "Environmental consulting service",
    "IPA / IP licensing",
}

STRONG_AGRO_GROUPS = {"aqua", "C", "D"}

AGRO_RE = re.compile(
    r"(agricult|agritech|agrotech|agtech|agribusiness|agroforest|agronom|agrometeor|"
    r"agroecolog|agro-industrial|agro-process|\bfarm(?:s|er|ers|ing|land|stead)?\b|"
    r"smallholder|\bcrop(?:s|ping)?\b|\brice\b|\bpaddy\b|\bboro\b|\baman\b|\baus\b|"
    r"\bwheat\b|\bmaize\b|\bcorn\b|\bbarley\b|\bsorghum\b|\bmillet\b|\blentil|"
    r"\bpulse|\bsoybean|\bmustard|\bjute\b|\bsugarcane|\bpotato|\btomato|\bmango|"
    r"\bbanana|\bpineapple|\bcucurbit|\bgourd|\bonion|\bgarlic|\bchili|\bbrinjal|"
    r"\beggplant|\btea\b(?:\s+plant|\s+estate|\s+garden|\s+soil|\s+crop|\s+leaf|\s+leaves)?|"
    r"\bsoil(?:s)?\b|\bfertiliz|\birrigat|\bseed(?:s|ling|lings)?\b|\bgerminat|"
    r"\bplant(?:s|ing|ation)?\b|\bvegetabl|\bfruit|\bhorticult|\bgreenhouse|"
    r"\bhydroponic|\baquaponic|\bvertical farm|\bpoultry|\bbroiler|\blayer|\bchick|"
    r"\bduck\b|\blivestock|\bcattle|\bdairy|\bcow(?:s)?\b|\bcalf|\bcalves|\bgoat|"
    r"\bsheep|\bbuffalo|\bruminant|\bswine|\bpig\b|\brabbit|\bveterinary|\bmastitis|"
    r"\bfmdv?\b|\bvp1\b|\bfoot-and-mouth|\bnewcastle disease|\bavian influenza|\bppr\b|"
    r"\blumpy skin|\banimal amr\b|\banimal health\b|\bfish(?:ery|eries|ing|erman|ermen)?\b|"
    r"\bshrimp|\bprawn|\btilapia|\bcarp\b|\brohu\b|\bcatla\b|\bpangas|\bcatfish|\bhilsa|"
    r"\bcrab\b|\bmollus|\bbivalve|\bseaweed|\balga(?:e|l)\b|\baquacult|\bhatchery|"
    r"\bhatcheries|\bpond(?:s)?\b|\bbiofloc|\bgha?er\b|\bhaor\b|\bbeel\b|\bchar\s+land|"
    r"\bseafood\b|\bfresh produce\b|\bpest(?:s)?\b|\bfungicid|\bpesticid|\bherbicid|"
    r"\binsecticid|\bbiocontrol|\bbiopesticid|\bbiofertiliz|\bbiochar|\bcompost|"
    r"\bvermicompost|\bsilage|\bfodder|\bforage|\banimal feed|\bfeed mill|\baquafeed|"
    r"\braw milk|\begg\b|\beggs\b|\bslaughterhouse|\babattoir|\bfood safety\b|"
    r"\bfood quality\b|\bfood processing\b|\bfood inspector|\bcold chain\b|\bcold-chain\b|"
    r"\bcold storage\b|\bharvest|\bpost-harvest|\bpostharvest|\bgrain|\btillage|"
    r"\btransplanter|\bseeder|\bplanter|\btractor|\bharvester|\bthresher|\bhuller|"
    r"\borchard|\bnursery|\bsapling|\bcanopy|\byield|\brhizo|\bmycorrhiz|\bmanure|"
    r"\bslurry|\bbiogas|\bbiodigester|\bapicult|\bbeekeep|\bsericult|\bmulberry|"
    r"\bforestry|\bmangrove|\bwatershed|কৃষি|ফসল|মৎস্য|মাছ|গবাদি|পশু|ধান|চাষ|সবজি|বীজ)",
    re.I,
)

VET_HOSPITAL_RE = re.compile(
    r"\b(veterinary|animal|wildlife|livestock|teaching)\s+hospital", re.I
)

HUMAN_MEDICAL_RE = re.compile(
    r"(\bhospital(?:s)?\b|\bclinician(?:s)?\b|\bpatient(?:s)?\b|\bward-level\b|"
    r"\buropathogenic\b|\buti\b|\bdiabetes\b|\bdiabetic\b|\bprediabetic\b|"
    r"\bdyslipidemic\b|\bcardiovascular\b|\bcvd risk\b|\bcancer\b|\btumor\b|"
    r"\bmental wellness\b|\bdepression and anxiety\b|\bstudent-facing\b|\bcyber-loafing\b|"
    r"\bworkplace\b|\bdengue\b|\bcovid-19\b|\bhepatitis\b|\btuberculosis\b|"
    r"\bleishmaniasis\b|\boral care\b|\btooth\b|\bdental\b|\bstreet-food\b|"
    r"\bstreet food\b|\bcommunity health worker|\bchws\b|\btannery\b|"
    r"\bpharmaceutical manufacturing\b|\bpharmaceutical pollution\b|"
    r"\binland waterway\b|\bacid mine drainage\b|\bethnomedicine\b|\bcat owners\b|"
    r"\bdog owners\b|\bpet health\b|\bpet vaccination\b)",
    re.I,
)

STRONG_FARM_ANCHOR_RE = re.compile(
    r"(\bfarm|\bcrop|\bagri|\bagro|\bpoultry|\blivestock|\bcattle|\bdairy|\bgoat|"
    r"\bsheep|\bbuffalo|\bruminant|\bbovine|\bcaprine|\bswine|\bavian|\bfmdv?\b|"
    r"\bvp1\b|\bfoot-and-mouth|\bmastitis|\baquacult|\bfish|\bshrimp|\bprawn|"
    r"\bseafood|\bfresh produce|\bhatchery|\bpond|\bsoil|\birrigat|\brice\b|\bpaddy|"
    r"\bwheat|\bmaize|\bseed|\bveterinary|\bgreenhouse|\bhydroponic|\baquaponic|"
    r"\bpost-harvest|\bgrain\b|\bfertiliz|\bcompost|\bbiofertiliz|\bbiocontrol|"
    r"\bbiopesticid|\bsilage|\bfodder|\bbee|\bhoney|\btea estate|\bfood safety|"
    r"\bfood processing|\bslaughterhouse)",
    re.I,
)

TECH_PRODUCT_RE = re.compile(
    r"(iot|sensor|drone|uav|smart|robot|automat|machine learning|deep learning|"
    r"computer vision|artificial intelligence|\bai\b|precision|satellite|"
    r"remote sensing|\bgis\b|\bgps\b|telemetry|spectr|nirs|\bnir\b|\bpcr\b|qpcr|"
    r"lamp|elisa|lateral flow|biosensor|microcontroller|arduino|esp32|raspberry|"
    r"solar|cloud|saas|mobile app|\bapp\b|software|dashboard|analytics|blockchain|"
    r"device|scanner|probe|buoy|bioreactor|incubator|dryer|harvester|planter|"
    r"seeder|weeder|sprayer|transplanter|machinery|instrument|mechaniz|diagnostic|"
    r"digital|forecasting|decision-support|decision support|nano|nanoparticle|"
    r"nanoemulsion|nanocomposite|encapsulat|crispr|biotech|molecular|genomic|"
    r"marker-assisted|in vitro|probiotic|biocontrol|biopesticide|biofertilizer|"
    r"biochar|biofloc|recirculating|\bras\b|hydroponic|aquaponic|aeroponic|"
    r"controlled-environment|fertigation|drip|modular|automated|enzyme|vaccine|"
    r"antimicrobial|bioactive|starter culture|edible film|active packaging|"
    r"biodegradable packaging|smart packaging|cold storage|cold-chain|"
    r"প্রযুক্তি|জিনোমিক্স|আণবিক|ডিজিটাল|সৌরশক্তি)",
    re.I,
)


def clean_text(text: str) -> str:
    if not text:
        return ""
    s = text.strip()
    # Fix isolated CJK typos from LLM output
    s = s.replace("Flood预警", "Flood early warning")
    s = s.replace("预警", "early warning")
    s = s.replace("甘蔗", "sugarcane")
    s = s.replace("SaaS平台", "SaaS platform")
    # Fix isolated inline Bengali transliteration typos inside English strings
    if not re.search(r"[\u0980-\u09ff]{12,}", s):
        s = (
            s.replace("Pটুakhali", "Patuakhali")
            .replace("উপজেলা", "Upazila")
            .replace("গঞ্জ", "ganj")
            .replace("বরগুনা", "Barguna")
            .replace("চট্টগ্রাম", "Chattogram")
            .replace("ঢাকা", "Dhaka")
        )
    s = s.replace("─", "-").replace("♀", " (female)").replace("♂", " (male)")
    # Repair UTF-8-as-Latin1/cp1252 mojibake sequences safely
    if any(ch in s for ch in ("â", "Ã", "Â", "\x80", "\x93", "\x94", "\x97", "\x99")):
        try:
            repaired = s.encode("latin1").decode("utf-8")
            s = repaired
        except (UnicodeEncodeError, UnicodeDecodeError):
            # Fallback word-by-word repair
            tokens = s.split(" ")
            fixed = []
            for tok in tokens:
                try:
                    fixed.append(tok.encode("latin1").decode("utf-8"))
                except (UnicodeEncodeError, UnicodeDecodeError):
                    fixed.append(tok)
            s = " ".join(fixed)
    # Strip any lingering C1 control characters
    s = re.sub(r"[\x80-\x9f]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def normalize_rating(val: str) -> str:
    v = (val or "").strip()
    if v == "উচ্চ":
        return "High"
    return v or "Medium"


def bucket_category(raw_type: str) -> str:
    tl = (raw_type or "").lower()
    if "hardware" in tl:
        return "Hardware, IoT & Smart Machinery"
    if "diagnostic" in tl:
        return "Diagnostic Kits & Biosensors"
    if "saas" in tl or "software" in tl:
        return "AgTech SaaS & AI Platforms"
    if "mobile app" in tl:
        return "Mobile Apps & Digital Extension"
    if "data service" in tl or "fintech" in tl or "soil testing" in tl:
        return "Agri Data, GIS & FinTech Platforms"
    if "research tool" in tl:
        return "Breeding, Genomics & Research Tools"
    if "marketplace" in tl:
        return "Agri-Marketplaces & Supply Chain"
    if any(k in tl for k in ("physical", "agricult", "aquacult", "veterinary", "feed", "agrochem", "soil amendment", "irrigation")):
        return "Biotech, Smart Inputs & Engineered Products"
    return "Other Products"


def classify_sector(blob: str, groups: set[str]) -> str:
    if "aqua" in groups or re.search(r"\b(fish|shrimp|prawn|tilapia|carp|pangas|aquacult|hatchery|pond|biofloc|seafood|marine|hilsa)\b", blob, re.I):
        return "Aquaculture & Fisheries"
    if groups & {"C", "D"} or re.search(r"\b(livestock|cattle|dairy|poultry|broiler|layer|goat|sheep|buffalo|ruminant|veterinary|mastitis|fmdv?|silage|fodder|swine)\b", blob, re.I):
        return "Livestock, Poultry & Veterinary"
    if re.search(r"\b(soil|fertiliz|biofertiliz|biochar|compost|vermicompost|irrigat|watershed|hydrolog|salinity|arsenic|heavy metal|microplastic|biogas)\b", blob, re.I):
        return "Soil, Water & Climate Resilience"
    if re.search(r"\b(post-harvest|postharvest|food safety|food processing|cold storage|cold-chain|packaging|dryer|drying|probiotic|nutraceutical|bioactive|dairy processing|milk|meat|slaughterhouse|grain storage)\b", blob, re.I):
        return "Post-Harvest, Food Tech & Cold Chain"
    if re.search(r"\b(crop|rice|paddy|wheat|maize|corn|seed|breeding|genomic|qtl|crispr|tissue culture|micropropagation|plant|vegetable|fruit|horticult|greenhouse|hydroponic|pest|fungicid|biocontrol|biopesticid|herbicide)\b", blob, re.I):
        return "Crops, Breeding & Smart Farming"
    return "Cross-Sector Agribusiness & Tech"


def rating_points(feas: str, imp: str) -> int:
    score_map = {"High": 3, "Medium-High": 2.5, "Medium": 2, "Low-Medium": 1.5, "Low": 1}
    return int(round((score_map.get(feas, 2) * 10) + (score_map.get(imp, 2) * 12)))


def main():
    t0 = time.time()
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    print("1. Loading 13 Flagship Research Tools Products...")
    domains_by_id = {
        r["id"]: dict(r)
        for r in cur.execute("SELECT * FROM research_domains ORDER BY display_order")
    }
    features_by_mod = defaultdict(list)
    for r in cur.execute("SELECT * FROM research_features ORDER BY display_order"):
        features_by_mod[r["module_id"]].append(dict(r))

    modules_by_prod = defaultdict(list)
    for r in cur.execute("SELECT * FROM research_modules ORDER BY display_order"):
        m = dict(r)
        m["features"] = features_by_mod[m["id"]]
        modules_by_prod[m["product_id"]].append(m)

    mapped_counts = {
        r["product_id"]: r["cnt"]
        for r in cur.execute("SELECT product_id, COUNT(*) as cnt FROM research_idea_mappings GROUP BY product_id")
    }
    flagship_products = []
    for r in cur.execute("SELECT * FROM research_products ORDER BY display_order"):
        p = dict(r)
        p["domain_name"] = domains_by_id.get(p["domain_id"], {}).get("name", "")
        p["modules"] = modules_by_prod[p["id"]]
        p["absorbed_ideas_count"] = mapped_counts.get(p["id"], 0)
        flagship_products.append(p)

    print("2. Loading papers, topics, and mappings...")
    topics_map = {
        r["slug"]: (r["name"], r["group_code"])
        for r in cur.execute("SELECT slug, name, group_code FROM topics")
    }
    paper_meta = {
        r["id"]: (r["topic_slug"], r["citations"] or 0, r["year"], clean_text(r["title"] or ""))
        for r in cur.execute("SELECT id, topic_slug, citations, year, title FROM papers")
    }
    opp_papers = defaultdict(list)
    for opp_id, pid in cur.execute("SELECT opp_id, paper_id FROM commercialization_opp_papers"):
        opp_papers[opp_id].append(pid)

    mapped_to_suite = {
        r["opp_id"]: (r["product_id"], r["mapping_status"], r["feature_name"])
        for r in cur.execute("SELECT opp_id, product_id, mapping_status, feature_name FROM research_idea_mappings")
    }
    suite_short_names = {p["id"]: p["short_name"] for p in flagship_products}

    print("3. Deduplicating commercialization_opps...")
    rows = cur.execute(
        "SELECT id, type, idea, target_customers, revenue_model, tech_stack, feasibility, impact "
        "FROM commercialization_opps WHERE idea IS NOT NULL AND trim(idea) != ''"
    ).fetchall()

    dedup = {}
    for r in rows:
        idea_clean = clean_text(r["idea"])
        key = idea_clean.lower()
        pids = opp_papers.get(r["id"], [])
        tech_clean = clean_text(r["tech_stack"] or "")
        cust_clean = clean_text(r["target_customers"] or "")
        rev_clean = clean_text(r["revenue_model"] or "")
        score = (len(tech_clean) > 0, len(cust_clean), len(pids), -r["id"])
        if key not in dedup:
            dedup[key] = {
                "id": r["id"],
                "raw_type": clean_text(r["type"] or "Unknown"),
                "idea": idea_clean,
                "target_customers": cust_clean,
                "revenue_model": rev_clean,
                "tech_stack": tech_clean,
                "feasibility": normalize_rating(r["feasibility"]),
                "impact": normalize_rating(r["impact"]),
                "pids": set(pids),
                "all_ids": [r["id"]],
                "_score": score,
            }
        else:
            old = dedup[key]
            old["pids"].update(pids)
            old["all_ids"].append(r["id"])
            if score > old["_score"]:
                merged_pids = old["pids"]
                merged_ids = old["all_ids"]
                dedup[key] = {
                    "id": r["id"],
                    "raw_type": clean_text(r["type"] or "Unknown"),
                    "idea": idea_clean,
                    "target_customers": cust_clean or old["target_customers"],
                    "revenue_model": rev_clean or old["revenue_model"],
                    "tech_stack": tech_clean or old["tech_stack"],
                    "feasibility": normalize_rating(r["feasibility"]),
                    "impact": normalize_rating(r["impact"]),
                    "pids": merged_pids,
                    "all_ids": merged_ids,
                    "_score": score,
                }

    print(f"   Unique raw ideas: {len(dedup):,} (from {len(rows):,} rows)")

    print("4. Filtering & classifying AgroTech product ideas...")
    agrotech_ideas = []
    exclusion_stats = Counter()
    category_counts = Counter()
    sector_counts = Counter()
    feas_impact_counts = Counter()

    for v in dedup.values():
        t = v["raw_type"]
        if t in NON_PRODUCT_TYPES:
            exclusion_stats["non_product_services_policy_ip"] += 1
            continue

        t_names = []
        groups = set()
        max_cit = 0
        latest_yr = None
        top_paper_title = ""
        for pid in v["pids"]:
            pm = paper_meta.get(pid)
            if not pm:
                continue
            tslug, cit, yr, ptitle = pm
            if cit >= max_cit:
                max_cit = cit
                top_paper_title = ptitle
            if yr and (latest_yr is None or yr > latest_yr):
                latest_yr = yr
            if tslug and tslug in topics_map:
                tname, grp = topics_map[tslug]
                t_names.append(tname)
                if grp:
                    groups.add(grp)

        blob = f"{v['idea']} {v['target_customers']} {v['tech_stack']}"
        blob_clean = VET_HOSPITAL_RE.sub("vet_clinic", blob)

        if re.search(r"\bcaptive-primate\b|\bzoos?\b", blob, re.I):
            exclusion_stats["human_medical_or_urban"] += 1
            continue
        if HUMAN_MEDICAL_RE.search(blob_clean) and not STRONG_FARM_ANCHOR_RE.search(blob):
            exclusion_stats["human_medical_or_urban"] += 1
            continue

        has_agro = bool(AGRO_RE.search(blob + " " + " ".join(t_names))) or bool(groups & STRONG_AGRO_GROUPS)
        if not has_agro:
            exclusion_stats["non_agricultural"] += 1
            continue

        category = bucket_category(t)
        if category == "Other Products":
            exclusion_stats["other_non_agro_consumer"] += 1
            continue

        if category == "Biotech, Smart Inputs & Engineered Products" and not TECH_PRODUCT_RE.search(blob):
            exclusion_stats["traditional_non_tech_agro_product"] += 1
            continue

        sector = classify_sector(blob + " " + " ".join(t_names), groups)
        is_bengali = bool(re.search(r"[\u0980-\u09ff]", v["idea"]))

        # Check flagship suite mapping across any merged opp_ids
        suite_tag = None
        for oid in v["all_ids"]:
            if oid in mapped_to_suite:
                pid_suite, mstat, fname = mapped_to_suite[oid]
                suite_tag = suite_short_names.get(pid_suite)
                break

        score = rating_points(v["feasibility"], v["impact"]) + min(max_cit, 100) // 10 + (4 if v["tech_stack"] else 0) + (3 if suite_tag else 0)

        unique_topics = sorted(set(t_names))
        item = {
            "id": v["id"],
            "category": category,
            "raw_type": t,
            "sector": sector,
            "idea": v["idea"],
            "target_customers": v["target_customers"],
            "revenue_model": v["revenue_model"],
            "tech_stack": v["tech_stack"],
            "feasibility": v["feasibility"],
            "impact": v["impact"],
            "paper_count": len(v["pids"]),
            "max_citations": max_cit,
            "latest_year": latest_yr,
            "topics": unique_topics[:3],
            "top_paper_title": top_paper_title[:160] if top_paper_title else "",
            "flagship_suite": suite_tag,
            "is_bengali": is_bengali,
            "score": score,
        }
        agrotech_ideas.append(item)
        category_counts[category] += 1
        sector_counts[sector] += 1
        feas_impact_counts[f"{v['feasibility']} / {v['impact']}"] += 1

    # Sort deterministically by category order, then score desc, then id asc
    cat_order = [
        "Hardware, IoT & Smart Machinery",
        "Diagnostic Kits & Biosensors",
        "AgTech SaaS & AI Platforms",
        "Mobile Apps & Digital Extension",
        "Agri Data, GIS & FinTech Platforms",
        "Breeding, Genomics & Research Tools",
        "Biotech, Smart Inputs & Engineered Products",
        "Agri-Marketplaces & Supply Chain",
    ]
    cat_rank = {c: i for i, c in enumerate(cat_order)}
    agrotech_ideas.sort(key=lambda x: (cat_rank.get(x["category"], 99), -x["score"], -x["max_citations"], x["id"]))

    total_db_papers = cur.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    total_db_opps = len(rows)
    conn.close()

    payload = {
        "metadata": {
            "source_db": "database/bau_research.db",
            "total_db_papers": total_db_papers,
            "total_db_commercialization_rows": total_db_opps,
            "total_deduplicated_ideas": len(dedup),
            "total_agrotech_product_ideas": len(agrotech_ideas),
            "total_flagship_suites": len(flagship_products),
            "category_counts": {c: category_counts[c] for c in cat_order},
            "sector_counts": dict(sector_counts.most_common()),
            "feasibility_impact_counts": dict(feas_impact_counts.most_common()),
            "exclusion_counts": dict(exclusion_stats),
            "elapsed_seconds": round(time.time() - t0, 2),
        },
        "flagship_suites": flagship_products,
        "ideas": agrotech_ideas,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT_PATH, "wt", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)

    size_mb = OUT_PATH.stat().st_size / (1024 * 1024)
    print(f"\n[DONE] Saved {len(agrotech_ideas):,} AgroTech product ideas + {len(flagship_products)} Flagship Suites")
    print(f"       Output: {OUT_PATH} ({size_mb:.2f} MB) in {time.time() - t0:.2f}s")
    print("\nCategory Breakdown:")
    for c in cat_order:
        print(f"  - {c}: {category_counts[c]:,}")
    print("\nSector Breakdown:")
    for s, cnt in sector_counts.most_common():
        print(f"  - {s}: {cnt:,}")


if __name__ == "__main__":
    main()

