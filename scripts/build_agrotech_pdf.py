"""
scripts/build_agrotech_pdf.py
=============================
Builds the publication-grade PDF catalog of all extracted AgroTech product ideas
from `data/exports/agrotech_product_ideas.json.gz`.

Architecture:
  - Part I (Pages 1-16): Executive Cover, Deduplication Funnel, SVG Analytics,
    13 Flagship Industrial AgroTech Product Suites (34 Modules, 99 Features),
    and 6 Multilingual (Bengali) Merged Ventures — rendered via Playwright Chromium.
  - Part II (Master Catalog): All 37,243 deduplicated English AgroTech product
    ideas grouped by 8 Categories & 6 Sectors in a dynamic 2-column vector card
    layout with clickable PDF Bookmarks/Outline — rendered via PyMuPDF (fitz).

Output:
  - AgroTech_Product_Ideas_Master_Catalog_2026.pdf
"""

import argparse
import gzip
import html
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import fitz
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "exports" / "agrotech_product_ideas.json.gz"
PDF_OUT = ROOT / "AgroTech_Product_Ideas_Master_Catalog_2026.pdf"

FONT_REG_PATH = r"C:\Windows\Fonts\segoeui.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\segoeuib.ttf"

CATEGORY_ORDER = [
    "Hardware, IoT & Smart Machinery",
    "Diagnostic Kits & Biosensors",
    "AgTech SaaS & AI Platforms",
    "Mobile Apps & Digital Extension",
    "Agri Data, GIS & FinTech Platforms",
    "Breeding, Genomics & Research Tools",
    "Biotech, Smart Inputs & Engineered Products",
    "Agri-Marketplaces & Supply Chain",
]

CATEGORY_META = {
    "Hardware, IoT & Smart Machinery": {
        "color": (0.02, 0.59, 0.41),       # Emerald 600
        "hex": "#059669",
        "desc": "Sensors, IoT buoys/probes, drones/UAVs, smart irrigation controllers, precision planters, solar dryers, cold-chain telemetry, and automated farm/aquaculture equipment.",
        "short_desc": "Sensors, IoT probes, drones/UAVs, smart irrigation, precision planters, solar dryers, and cold-chain hardware.",
    },
    "Diagnostic Kits & Biosensors": {
        "color": (0.01, 0.52, 0.78),       # Sky 600
        "hex": "#0284C7",
        "desc": "Rapid PCR/LAMP/CRISPR assays, ELISA sero-diagnostics, lateral-flow pen-side test strips, pathogen panels, residue/heavy-metal field kits, and soil/milk QC kits.",
        "short_desc": "Rapid PCR/LAMP/CRISPR assays, ELISA kits, lateral-flow pen-side strips, pathogen panels, and soil/milk QC kits.",
    },
    "AgTech SaaS & AI Platforms": {
        "color": (0.49, 0.23, 0.93),       # Violet 600
        "hex": "#7C3AED",
        "desc": "Cloud decision-support platforms, AI/ML yield & outbreak predictors, farm/hatchery management ERP, biosecurity scoring engines, and precision ration/input optimizers.",
        "short_desc": "Cloud decision-support platforms, AI/ML yield & disease predictors, farm/hatchery ERP, and biosecurity engines.",
    },
    "Mobile Apps & Digital Extension": {
        "color": (0.85, 0.47, 0.02),       # Amber 600
        "hex": "#D97706",
        "desc": "Multilingual/Bengali farmer advisory apps, AI/vision crop & disease scanners, irrigation/fertilizer calculators, herd calendars, and flood/climate alert companions.",
        "short_desc": "Multilingual/Bengali farmer advisory apps, vision disease scanners, herd calendars, and climate alert apps.",
    },
    "Agri Data, GIS & FinTech Platforms": {
        "color": (0.15, 0.39, 0.92),       # Blue 600
        "hex": "#2563EB",
        "desc": "Satellite/remote-sensing intelligence feeds, agro-ecological zoning GIS layers, agri-credit/microinsurance risk engines, and commodity market forecasting services.",
        "short_desc": "Satellite/RS intelligence feeds, AEZ GIS layers, agri-credit & microinsurance risk engines, and market feeds.",
    },
    "Breeding, Genomics & Research Tools": {
        "color": (0.05, 0.58, 0.53),       # Teal 600
        "hex": "#0D9488",
        "desc": "Marker-assisted selection panels, genomic breeding toolkits, germplasm fingerprinting libraries, bioinformatics pipelines, and in-vitro/experimental modeling tools.",
        "short_desc": "MAS SNP/SSR marker panels, genomic selection toolkits, germplasm libraries, and bioinformatics pipelines.",
    },
    "Biotech, Smart Inputs & Engineered Products": {
        "color": (0.40, 0.64, 0.05),       # Lime 600
        "hex": "#65A30D",
        "desc": "Nano-fertilizers, encapsulated bioactives, Trichoderma/PGPR biocontrol formulations, CRISPR/climate-resilient cultivars, livestock vaccines, biofloc/probiotics, and active packaging.",
        "short_desc": "Nano-fertilizers, Trichoderma/PGPR biocontrols, vaccines, probiotics, CRISPR lines, and active packaging.",
    },
    "Agri-Marketplaces & Supply Chain": {
        "color": (0.88, 0.11, 0.28),       # Rose 600
        "hex": "#E11D48",
        "desc": "Digital B2B/farmer input-output marketplaces, machinery rental & cold-storage hubs, traceability-linked export aggregation platforms, and cooperative procurement networks.",
        "short_desc": "B2B/farmer input-output marketplaces, machinery rental & cold-storage hubs, and export traceability networks.",
    },
}

SECTOR_ORDER = [
    "Crops, Breeding & Smart Farming",
    "Livestock, Poultry & Veterinary",
    "Aquaculture & Fisheries",
    "Soil, Water & Climate Resilience",
    "Post-Harvest, Food Tech & Cold Chain",
    "Cross-Sector Agribusiness & Tech",
]


def hex_badge_styles(feas: str, imp: str):
    if feas == "High" and imp == "High":
        return ((0.92, 0.99, 0.96), (0.02, 0.47, 0.34))  # Emerald
    if imp == "High":
        return ((0.94, 0.96, 1.0), (0.11, 0.31, 0.85))   # Blue
    if feas == "High":
        return ((0.94, 0.99, 0.98), (0.06, 0.46, 0.43))  # Teal
    return ((0.95, 0.96, 0.97), (0.28, 0.33, 0.41))      # Slate


def build_front_matter_html(data: dict) -> str:
    meta = data["metadata"]
    suites = data["flagship_suites"]
    bengali_ideas = [x for x in data["ideas"] if x["is_bengali"]]

    cat_counts = meta["category_counts"]
    max_cat = max(cat_counts.values()) if cat_counts else 1
    cat_bars_html = []
    for cname in CATEGORY_ORDER:
        cnt = cat_counts.get(cname, 0)
        pct = round((cnt / meta["total_agrotech_product_ideas"]) * 100, 1)
        w = round((cnt / max_cat) * 100, 1)
        col = CATEGORY_META[cname]["hex"]
        cat_bars_html.append(f"""
        <div class="bar-row">
          <div class="bar-label">{html.escape(cname)}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{w}%;background:{col};"></div></div>
          <div class="bar-val">{cnt:,} <span>({pct}%)</span></div>
        </div>""")

    sec_counts = meta["sector_counts"]
    max_sec = max(sec_counts.values()) if sec_counts else 1
    sec_bars_html = []
    for sname in SECTOR_ORDER:
        cnt = sec_counts.get(sname, 0)
        pct = round((cnt / meta["total_agrotech_product_ideas"]) * 100, 1)
        w = round((cnt / max_sec) * 100, 1)
        sec_bars_html.append(f"""
        <div class="bar-row">
          <div class="bar-label">{html.escape(sname)}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{w}%;background:#0F766E;"></div></div>
          <div class="bar-val">{cnt:,} <span>({pct}%)</span></div>
        </div>""")

    fi = meta["feasibility_impact_counts"]
    fi_rows = []
    for k in ["High / High", "Medium / High", "High / Medium", "Medium / Medium"]:
        cnt = fi.get(k, 0)
        pct = round((cnt / meta["total_agrotech_product_ideas"]) * 100, 1)
        fi_rows.append(f"<tr><td><strong>{k}</strong></td><td class='num'>{cnt:,}</td><td class='num'>{pct}%</td></tr>")
    other_fi = sum(v for k, v in fi.items() if k not in {"High / High", "Medium / High", "High / Medium", "Medium / Medium"})
    other_pct = round((other_fi / meta["total_agrotech_product_ideas"]) * 100, 1)
    fi_rows.append(f"<tr><td>Other (Low / Mixed)</td><td class='num'>{other_fi:,}</td><td class='num'>{other_pct}%</td></tr>")

    excl = meta["exclusion_counts"]

    # Suite pages
    suite_pages_html = []
    for idx, s in enumerate(suites, 1):
        tier = s["tier"]
        tier_cls = "tier-s" if tier == "S" else ("tier-a" if tier == "A" else "tier-b")
        mods_html = []
        for m in s["modules"]:
            feats_li = "".join(f"<li>{html.escape(ft['name'])}</li>" for ft in m["features"])
            mods_html.append(f"""
            <div class="mod-card">
              <div class="mod-title">{html.escape(m['name'])}</div>
              <div class="mod-desc">{html.escape(m.get('description') or '')}</div>
              <ul class="feat-list">{feats_li}</ul>
            </div>""")

        suite_pages_html.append(f"""
        <section class="page suite-page">
          <div class="running-top">
            <span>SCHOLARINSYT FLAGSHIP PRODUCT BLUEPRINT • SUITE {idx:02d} OF {len(suites):02d}</span>
            <span>{html.escape(s['domain_name'])}</span>
          </div>
          <div class="suite-hero">
            <div class="suite-badges">
              <span class="tier-pill {tier_cls}">{html.escape(tier)}-TIER FLAGSHIP</span>
              <span class="meta-pill">Absorbed Research Ideas: <strong>{s['absorbed_ideas_count']:,}</strong></span>
              <span class="meta-pill">Commercial Potential: <strong>{html.escape(s['commercial_potential'])}</strong></span>
              <span class="meta-pill">Feasibility: <strong>{html.escape(s['feasibility'])}</strong></span>
              <span class="meta-pill">Complexity: <strong>{html.escape(s['complexity'])}</strong></span>
            </div>
            <h1>{html.escape(s['name'])}</h1>
            <p class="suite-headline">{html.escape(s['headline'])}</p>
          </div>

          <div class="grid-2">
            <div class="info-box">
              <div class="box-label">Problem Statement</div>
              <p>{html.escape(s['problem_statement'])}</p>
            </div>
            <div class="info-box">
              <div class="box-label">Core Purpose & Value Proposition</div>
              <p>{html.escape(s['purpose'])}</p>
            </div>
            <div class="info-box">
              <div class="box-label">Target Customers & Market</div>
              <p>{html.escape(s['target_users'])}</p>
            </div>
            <div class="info-box">
              <div class="box-label">Technical Differentiator</div>
              <p>{html.escape(s['differentiator'])}</p>
            </div>
            <div class="info-box">
              <div class="box-label">Data, AI & Hardware Integrations</div>
              <p><strong>AI/Data:</strong> {html.escape(s['data_ai_requirements'])}</p>
              <p style="margin-top:4px;"><strong>Integrations:</strong> {html.escape(s['integrations'])}</p>
            </div>
            <div class="info-box">
              <div class="box-label">Revenue Model, MVP & Expansion</div>
              <p><strong>Revenue:</strong> {html.escape(s['revenue_model'])}</p>
              <p style="margin-top:4px;"><strong>MVP:</strong> {html.escape(s['mvp_scope'])}</p>
              <p style="margin-top:4px;"><strong>Expansion:</strong> {html.escape(s['expansion_path'])}</p>
            </div>
          </div>

          <div class="mods-section-title">Architectural Modules & Concrete Engineering Features ({len(s['modules'])} Modules)</div>
          <div class="mods-grid" style="grid-template-columns: repeat({min(len(s['modules']), 3)}, 1fr);">
            {''.join(mods_html)}
          </div>

          <div class="running-foot">
            <span>ScholarInsyt / BAU Agro-Research Intelligence • Flagship Product Suite #{idx}</span>
            <span>Slug: {html.escape(s['slug'])}</span>
          </div>
        </section>""")

    # Bengali section pages (3 cards per page for zero clipping)
    bn_pages_html = []
    for chunk_idx in range(0, len(bengali_ideas), 3):
        chunk = bengali_ideas[chunk_idx:chunk_idx + 3]
        bn_cards_html = []
        for b in chunk:
            bn_cards_html.append(f"""
            <div class="bn-card">
              <div class="bn-card-head">
                <span class="bn-id">#{b['id']} • {html.escape(b['category'])} ({html.escape(b['raw_type'])})</span>
                <span class="bn-fi">Feasibility: {html.escape(b['feasibility'])} | Impact: {html.escape(b['impact'])}</span>
              </div>
              <p class="bn-idea">{html.escape(b['idea'])}</p>
              <div class="bn-meta">
                <div><strong>Target Customers:</strong> {html.escape(b['target_customers'])}</div>
                <div><strong>Revenue Model:</strong> {html.escape(b['revenue_model'])}</div>
                {f"<div><strong>Tech Stack:</strong> {html.escape(b['tech_stack'])}</div>" if b.get('tech_stack') else ""}
              </div>
            </div>""")
        pg_part = f"({chunk_idx + 1}–{chunk_idx + len(chunk)} of {len(bengali_ideas)})"
        bn_pages_html.append(f"""
        <section class="page">
          <div class="running-top">
            <span>MULTILINGUAL AGROTECH VENTURES (BENGALI)</span>
            <span>CURATED MERGED ENTERPRISE BLUEPRINTS {pg_part}</span>
          </div>
          <div class="section-heading">Multilingual (Bengali) Merged AgroTech Blueprints {pg_part}</div>
          <p style="font-size:8pt;color:#475569;margin-bottom:10px;">
            Multi-paper merged AgroTech enterprise concepts authored in Bengali script (<code>IDs 66731–66736</code>), rendered with native Bengali typography before the {meta['total_agrotech_product_ideas'] - len(bengali_ideas):,}-idea English Master Catalog.
          </p>
          {''.join(bn_cards_html)}
          <div class="running-foot">
            <span>ScholarInsyt / BAU Agro-Research Intelligence</span>
            <span>Part I • Bengali AgroTech Blueprints</span>
          </div>
        </section>""")

    toc_cat_rows = []
    for idx, cname in enumerate(CATEGORY_ORDER, 1):
        cnt = cat_counts.get(cname, 0)
        col = CATEGORY_META[cname]["hex"]
        toc_cat_rows.append(f"""
        <tr>
          <td><span class="dot" style="background:{col};"></span> <strong>Part II.{idx}:</strong> {html.escape(cname)}</td>
          <td class="num"><strong>{cnt:,}</strong></td>
          <td style="color:#475569;font-size:7.6pt;">{html.escape(CATEGORY_META[cname]['short_desc'])}</td>
        </tr>""")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>AgroTech Product Ideas Master Catalog 2026</title>
<style>
  @page {{ size: A4 portrait; margin: 0; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', 'Nirmala UI', Arial, sans-serif;
    color: #0F172A;
    background: #FFFFFF;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  code {{
    font-family: Consolas, monospace;
    font-size: 0.92em;
    background: #F1F5F9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #047857;
  }}
  .page {{
    width: 210mm;
    height: 297mm;
    padding: 13mm 14mm 12mm 14mm;
    page-break-after: always;
    position: relative;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }}
  /* COVER PAGE */
  .cover {{
    padding: 0;
    background: #FFFFFF;
  }}
  .cover-hero {{
    background: linear-gradient(135deg, #064E3B 0%, #047857 52%, #0F172A 100%);
    color: #FFFFFF;
    padding: 22mm 16mm 16mm 16mm;
    position: relative;
  }}
  .cover-kicker {{
    display: inline-block;
    background: rgba(16, 185, 129, 0.2);
    border: 1px solid rgba(52, 211, 153, 0.5);
    color: #6EE7B7;
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    padding: 4px 11px;
    border-radius: 99px;
    margin-bottom: 12px;
  }}
  .cover-title {{
    font-size: 29pt;
    font-weight: 800;
    line-height: 1.12;
    letter-spacing: -0.6px;
    margin-bottom: 10px;
  }}
  .cover-sub {{
    font-size: 11pt;
    line-height: 1.48;
    color: #D1FAE5;
    max-width: 175mm;
    font-weight: 400;
  }}
  .cover-body {{
    padding: 12mm 16mm;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 14px;
  }}
  .kpi-card {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-top: 3px solid #10B981;
    border-radius: 8px;
    padding: 10px 11px;
  }}
  .kpi-num {{
    font-size: 18pt;
    font-weight: 800;
    color: #047857;
    line-height: 1.1;
  }}
  .kpi-lbl {{
    font-size: 7.5pt;
    color: #475569;
    margin-top: 3px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }}
  .section-heading {{
    font-size: 11pt;
    font-weight: 800;
    color: #0F172A;
    border-left: 4px solid #10B981;
    padding-left: 9px;
    margin-bottom: 8px;
  }}
  table.clean {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.2pt;
  }}
  table.clean th {{
    background: #F1F5F9;
    color: #334155;
    text-align: left;
    padding: 6px 8px;
    font-weight: 700;
    border-bottom: 1.5px solid #CBD5E1;
  }}
  table.clean td {{
    padding: 5.5px 8px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: top;
  }}
  table.clean .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .dot {{
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 2px;
    margin-right: 4px;
  }}
  .cover-footer {{
    border-top: 1px solid #E2E8F0;
    padding-top: 9px;
    display: flex;
    justify-content: space-between;
    font-size: 7.8pt;
    color: #64748B;
  }}
  /* ANALYTICS PAGE */
  .running-top {{
    display: flex;
    justify-content: space-between;
    font-size: 7pt;
    font-weight: 700;
    color: #059669;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    border-bottom: 1px solid #E2E8F0;
    padding-bottom: 5px;
    margin-bottom: 10px;
  }}
  .running-foot {{
    margin-top: auto;
    border-top: 1px solid #E2E8F0;
    padding-top: 5px;
    display: flex;
    justify-content: space-between;
    font-size: 7pt;
    color: #64748B;
  }}
  .funnel-grid {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 7px;
    margin-bottom: 13px;
  }}
  .funnel-step {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 7px;
    padding: 8px 9px;
  }}
  .funnel-step.accent {{
    background: #ECFDF5;
    border-color: #10B981;
  }}
  .funnel-val {{ font-size: 13pt; font-weight: 800; color: #0F172A; }}
  .funnel-step.accent .funnel-val {{ color: #047857; }}
  .funnel-lbl {{ font-size: 7.2pt; color: #475569; margin-top: 2px; line-height: 1.25; }}
  .analytics-cols {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin-bottom: 12px;
  }}
  .panel {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 10px 12px;
  }}
  .panel-title {{
    font-size: 9pt;
    font-weight: 800;
    color: #0F172A;
    margin-bottom: 8px;
  }}
  .bar-row {{
    display: grid;
    grid-template-columns: 112px 1fr 64px;
    align-items: center;
    gap: 6px;
    margin-bottom: 6px;
    font-size: 7.2pt;
  }}
  .bar-label {{ color: #334155; font-weight: 600; line-height: 1.15; }}
  .bar-track {{ background: #E2E8F0; height: 8px; border-radius: 4px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 4px; }}
  .bar-val {{ text-align: right; font-weight: 700; color: #0F172A; font-variant-numeric: tabular-nums; }}
  .bar-val span {{ color: #64748B; font-weight: 500; font-size: 6.6pt; }}

  /* SUITE PAGES */
  .suite-hero {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 5px solid #059669;
    border-radius: 8px;
    padding: 10px 13px;
    margin-bottom: 10px;
  }}
  .suite-badges {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 6px; align-items: center; }}
  .tier-pill {{
    font-size: 7pt;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 99px;
    letter-spacing: 0.5px;
  }}
  .tier-s {{ background: #FEF3C7; color: #92400E; border: 1px solid #F59E0B; }}
  .tier-a {{ background: #ECFDF5; color: #065F46; border: 1px solid #10B981; }}
  .tier-b {{ background: #E0F2FE; color: #075985; border: 1px solid #0284C7; }}
  .meta-pill {{
    font-size: 7pt;
    color: #334155;
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    padding: 2px 7px;
    border-radius: 5px;
  }}
  .suite-hero h1 {{ font-size: 14.5pt; font-weight: 800; color: #0F172A; line-height: 1.2; margin-bottom: 4px; }}
  .suite-headline {{ font-size: 8.6pt; color: #334155; line-height: 1.38; }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 10px;
  }}
  .info-box {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 7px;
    padding: 8px 10px;
  }}
  .box-label {{
    font-size: 7.2pt;
    font-weight: 800;
    color: #059669;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 4px;
  }}
  .info-box p {{ font-size: 7.6pt; line-height: 1.38; color: #1E293B; }}
  .mods-section-title {{
    font-size: 9.2pt;
    font-weight: 800;
    color: #0F172A;
    margin-bottom: 7px;
    border-left: 3.5px solid #0284C7;
    padding-left: 8px;
  }}
  .mods-grid {{
    display: grid;
    gap: 8px;
  }}
  .mod-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: 3px solid #0284C7;
    border-radius: 7px;
    padding: 8px 9px;
  }}
  .mod-title {{ font-size: 8pt; font-weight: 800; color: #0F172A; margin-bottom: 3px; }}
  .mod-desc {{ font-size: 7pt; color: #475569; line-height: 1.3; margin-bottom: 5px; }}
  .feat-list {{ padding-left: 13px; font-size: 7.1pt; color: #1E293B; line-height: 1.35; }}
  .feat-list li {{ margin-bottom: 2.5px; }}

  /* BENGALI MERGED SECTION */
  .bn-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 4px solid #059669;
    border-radius: 7px;
    padding: 8px 10px;
    margin-bottom: 8px;
  }}
  .bn-card-head {{
    display: flex;
    justify-content: space-between;
    font-size: 7.2pt;
    font-weight: 700;
    color: #047857;
    margin-bottom: 4px;
  }}
  .bn-fi {{ color: #334155; }}
  .bn-idea {{
    font-family: 'Nirmala UI', 'Segoe UI', sans-serif;
    font-size: 7.9pt;
    line-height: 1.42;
    color: #0F172A;
    margin-bottom: 4px;
  }}
  .bn-meta {{
    font-family: 'Nirmala UI', 'Segoe UI', sans-serif;
    font-size: 6.9pt;
    line-height: 1.35;
    color: #475569;
  }}
</style>
</head>
<body>

  <!-- PAGE 1: COVER -->
  <section class="page cover">
    <div class="cover-hero">
      <div class="cover-kicker">ScholarInsyt • National Agro-Research Intelligence Engine</div>
      <div class="cover-title">AgroTech Product Ideas<br/>Master Catalog (2026)</div>
      <div class="cover-sub">
        Complete deduplicated compendium of <strong>{meta['total_agrotech_product_ideas']:,} technology-enabled AgroTech product concepts</strong>
        and <strong>{meta['total_flagship_suites']} industrial flagship product suites</strong> extracted from <strong>{meta['total_db_papers']:,}</strong>
        agricultural, aquaculture, livestock, veterinary, soil, and food-science research publications.
      </div>
    </div>

    <div class="cover-body">
      <div>
        <div class="kpi-grid">
          <div class="kpi-card">
            <div class="kpi-num">{meta['total_agrotech_product_ideas']:,}</div>
            <div class="kpi-lbl">Unique AgroTech Products</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-num">{meta['total_flagship_suites']}</div>
            <div class="kpi-lbl">Flagship Suites (99 Features)</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-num">{meta['total_deduplicated_ideas']:,}</div>
            <div class="kpi-lbl">Unique Ideas Screened</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-num">{meta['total_db_papers']:,}</div>
            <div class="kpi-lbl">Source Research Papers</div>
          </div>
        </div>

        <div class="section-heading">Catalog Architecture & Master Index</div>
        <table class="clean">
          <thead>
            <tr>
              <th>Catalog Section</th>
              <th class="num">Ideas</th>
              <th>Technology & Commercialization Scope</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Part I:</strong> Executive Analytics & 13 Flagship Suites</td>
              <td class="num"><strong>13 + 6 BN</strong></td>
              <td style="color:#475569;font-size:7.6pt;">Deduplication funnel, sector analytics, 13 S/A/B-Tier software & hardware suites (34 modules, 99 features), and 6 Bengali merged ventures.</td>
            </tr>
            {''.join(toc_cat_rows)}
          </tbody>
        </table>
      </div>

      <div>
        <div class="section-heading">Methodology Summary</div>
        <p style="font-size:8.2pt;line-height:1.48;color:#334155;">
          The raw database (<code>database/bau_research.db</code>) contained <strong>{meta['total_db_commercialization_rows']:,}</strong> commercialization rows across 199 topics and 23 partner institutions. Exact and normalized deduplication collapsed overlapping ingestion records into <strong>{meta['total_deduplicated_ideas']:,}</strong> unique concepts while merging linked paper citations and metadata. Domain and technology classification then removed {excl.get('non_product_services_policy_ip', 0):,} pure consulting/training/policy/IP services, {excl.get('traditional_non_tech_agro_product', 0):,} non-technical traditional food/seed retail items, and {excl.get('human_medical_or_urban', 0) + excl.get('non_agricultural', 0) + excl.get('other_non_agro_consumer', 0):,} non-agricultural clinical or urban concepts—yielding <strong>{meta['total_agrotech_product_ideas']:,}</strong> distinct, actionable AgroTech product ideas.
        </p>
        <div class="cover-footer" style="margin-top:10px;">
          <span>Source: ScholarInsyt (<code>database/bau_research.db</code>)</span>
          <span>Use the PDF Bookmarks / Outline sidebar to jump directly to any Category or Agricultural Sector</span>
        </div>
      </div>
    </div>
  </section>

  <!-- PAGE 2: EXECUTIVE ANALYTICS -->
  <section class="page">
    <div class="running-top">
      <span>AGROTECH PRODUCT IDEAS MASTER CATALOG 2026</span>
      <span>EXECUTIVE ANALYTICS & FILTERING AUDIT</span>
    </div>

    <div class="section-heading">1. Ideabase Screening & Deduplication Funnel</div>
    <div class="funnel-grid">
      <div class="funnel-step">
        <div class="funnel-val">{meta['total_db_commercialization_rows']:,}</div>
        <div class="funnel-lbl">Raw DB Rows in <code>commercialization_opps</code></div>
      </div>
      <div class="funnel-step">
        <div class="funnel-val">{meta['total_deduplicated_ideas']:,}</div>
        <div class="funnel-lbl">Deduplicated Unique Ideas</div>
      </div>
      <div class="funnel-step">
        <div class="funnel-val">-{excl.get('non_product_services_policy_ip', 0):,}</div>
        <div class="funnel-lbl">Pure Consulting, Training & Policy</div>
      </div>
      <div class="funnel-step">
        <div class="funnel-val">-{excl.get('traditional_non_tech_agro_product', 0) + excl.get('human_medical_or_urban', 0) + excl.get('non_agricultural', 0) + excl.get('other_non_agro_consumer', 0):,}</div>
        <div class="funnel-lbl">Non-Agro & Non-Tech Traditional</div>
      </div>
      <div class="funnel-step accent">
        <div class="funnel-val">{meta['total_agrotech_product_ideas']:,}</div>
        <div class="funnel-lbl">Verified AgroTech Product Ideas</div>
      </div>
    </div>

    <div class="analytics-cols">
      <div class="panel">
        <div class="panel-title">2. Distribution by Product Category (8 Buckets)</div>
        {''.join(cat_bars_html)}
      </div>
      <div class="panel">
        <div class="panel-title">3. Distribution by Agricultural Sector (6 Sectors)</div>
        {''.join(sec_bars_html)}
      </div>
    </div>

    <div class="analytics-cols" style="margin-bottom:0;">
      <div class="panel">
        <div class="panel-title">4. Feasibility × Commercial Impact Matrix</div>
        <table class="clean">
          <thead>
            <tr><th>Feasibility / Impact Rating</th><th class="num">Count</th><th class="num">Share</th></tr>
          </thead>
          <tbody>
            {''.join(fi_rows)}
          </tbody>
        </table>
      </div>
      <div class="panel">
        <div class="panel-title">5. How Each Catalog Entry Is Structured</div>
        <p style="font-size:7.8pt;line-height:1.48;color:#334155;">
          Every entry in Part II preserves full provenance from the underlying research corpus:
        </p>
        <ul style="padding-left:15px;margin-top:6px;font-size:7.6pt;line-height:1.45;color:#1E293B;">
          <li><strong>Card Header:</strong> Canonical DB ID, original product classification, linked source paper count &amp; top citation count, Flagship Suite mapping (if fused), and Feasibility/Impact badge.</li>
          <li><strong>Product Blueprint:</strong> Complete untruncated commercial concept description.</li>
          <li><strong>Target Market:</strong> Specific buyer segments, agro-ecological regions, and enterprise tiers.</li>
          <li><strong>Revenue &amp; Tech Stack:</strong> Monetization mechanics and hardware/AI/molecular tech stack (where specified).</li>
          <li><strong>Priority Sorting:</strong> Within each Category and Sector, ideas are ranked highest-feasibility, highest-impact, and highest-citation first.</li>
        </ul>
      </div>
    </div>

    <div class="running-foot">
      <span>ScholarInsyt / BAU Agro-Research Intelligence</span>
      <span>Part I • Executive Analytics</span>
    </div>
  </section>

  <!-- PAGES 3-15: 13 FLAGSHIP SUITES -->
  {''.join(suite_pages_html)}

  <!-- PAGES 16-17: BENGALI MERGED VENTURES -->
  {''.join(bn_pages_html)}

</body>
</html>"""


def render_front_matter_pdf(html_str: str, temp_pdf: Path):
    temp_html = temp_pdf.with_suffix(".html")
    temp_html.write_text(html_str, encoding="utf-8")
    with sync_playwright() as p:
        browser = None
        for ch in ("chrome", "msedge", None):
            try:
                kwargs = {"headless": True}
                if ch:
                    kwargs["channel"] = ch
                browser = p.chromium.launch(**kwargs)
                break
            except Exception:
                continue
        if browser is None:
            raise RuntimeError("No Chromium/Chrome/Edge browser executable available for Playwright.")
        page = browser.new_page()
        page.goto(temp_html.as_uri(), wait_until="load")
        page.pdf(
            path=str(temp_pdf),
            format="A4",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        browser.close()
    temp_html.unlink(missing_ok=True)


def make_width_fn(font: fitz.Font, fontsize: float):
    cache: dict[str, float] = {}
    def width(s: str) -> float:
        w = cache.get(s)
        if w is None:
            w = font.text_length(s, fontsize=fontsize)
            if len(cache) < 60000:
                cache[s] = w
        return w
    return width


def wrap_text_fast(font: fitz.Font, text: str, fontsize: float, max_width: float, width_fn=None) -> list[str]:
    if not text:
        return []
    if width_fn is None:
        width_fn = lambda s: font.text_length(s, fontsize=fontsize)
    space_w = width_fn(" ")
    words = text.split(" ")
    lines = []
    cur_words = []
    cur_w = 0.0
    for w in words:
        ww = width_fn(w)
        if not cur_words:
            if ww <= max_width:
                cur_words = [w]
                cur_w = ww
            else:
                # Hard break ultra-long unbroken token
                buf = ""
                for ch in w:
                    if font.text_length(buf + ch, fontsize=fontsize) <= max_width:
                        buf += ch
                    else:
                        if buf:
                            lines.append(buf)
                        buf = ch
                if buf:
                    cur_words = [buf]
                    cur_w = font.text_length(buf, fontsize=fontsize)
        elif cur_w + space_w + ww <= max_width:
            cur_words.append(w)
            cur_w += space_w + ww
        else:
            lines.append(" ".join(cur_words))
            if ww <= max_width:
                cur_words = [w]
                cur_w = ww
            else:
                buf = ""
                for ch in w:
                    if font.text_length(buf + ch, fontsize=fontsize) <= max_width:
                        buf += ch
                    else:
                        if buf:
                            lines.append(buf)
                        buf = ch
                cur_words = [buf] if buf else []
                cur_w = font.text_length(buf, fontsize=fontsize) if buf else 0.0
    if cur_words:
        lines.append(" ".join(cur_words))
    return lines


def prepare_card(item: dict, font_reg: fitz.Font, font_bold: fitz.Font, col_w: float, w74, w62):
    pad_x = 8.0
    pad_y = 6.0
    inner_w = col_w - 2 * pad_x - 2.0  # room for left accent bar

    # Header line info
    feas = item["feasibility"]
    imp = item["impact"]
    fi_label = f"{feas} / {imp}"
    suite_str = f"  |  Suite: {item['flagship_suite']}" if item.get("flagship_suite") else ""
    cite_str = f"  |  {item['paper_count']}p" + (f" ({item['max_citations']} cit)" if item["max_citations"] else "")
    head_left = f"#{item['id']}  {item['raw_type']}{cite_str}{suite_str}"
    fi_pill_w = font_bold.text_length(fi_label, fontsize=6.1) + 10
    max_hl_w = inner_w - fi_pill_w - 6
    if font_bold.text_length(head_left, fontsize=6.4) > max_hl_w:
        while font_bold.text_length(head_left, fontsize=6.4) > max_hl_w and len(head_left) > 10:
            head_left = head_left[:-4] + "..."

    idea_lines = wrap_text_fast(font_reg, item["idea"], 7.4, inner_w, w74)

    meta_blocks = []
    if item.get("target_customers"):
        meta_blocks.append(("Target: ", item["target_customers"]))
    if item.get("revenue_model"):
        meta_blocks.append(("Revenue: ", item["revenue_model"]))
    if item.get("tech_stack"):
        meta_blocks.append(("Tech: ", item["tech_stack"]))
    if item.get("topics"):
        meta_blocks.append(("Topics: ", ", ".join(item["topics"])))

    wrapped_meta = []
    for lbl, val in meta_blocks:
        lines = wrap_text_fast(font_reg, f"{lbl}{val}", 6.2, inner_w, w62)
        wrapped_meta.append((lbl, lines))

    header_h = 11.5
    idea_h = len(idea_lines) * 9.3
    divider_h = 5.0
    meta_lines_total = sum(len(lines) for _, lines in wrapped_meta)
    meta_h = meta_lines_total * 8.1

    card_h = pad_y + header_h + idea_h + (divider_h + meta_h if meta_lines_total else 0) + pad_y
    return {
        "item": item,
        "head_left": head_left,
        "fi_label": fi_label,
        "fi_pill_w": fi_pill_w,
        "idea_lines": idea_lines,
        "wrapped_meta": wrapped_meta,
        "height": card_h,
        "pad_x": pad_x,
        "pad_y": pad_y,
    }


class PageCanvas:
    """Batches vector shapes and text runs per page for ultra-compact, fast PDF generation."""

    def __init__(self, page: fitz.Page, font_reg: fitz.Font, font_bold: fitz.Font):
        self.page = page
        self.shape = page.new_shape()
        self.font_reg = font_reg
        self.font_bold = font_bold
        self.tw_map: dict[tuple, fitz.TextWriter] = {}

    def rect(self, rect: fitz.Rect, color=None, fill=None, width: float = 0.5):
        self.shape.draw_rect(rect)
        self.shape.finish(color=color, fill=fill, width=width)

    def line(self, p1: tuple[float, float], p2: tuple[float, float], color=(0.9, 0.93, 0.95), width: float = 0.4):
        self.shape.draw_line(p1, p2)
        self.shape.finish(color=color, width=width)

    def text(self, pos: tuple[float, float], txt: str, bold: bool, fontsize: float, color: tuple):
        if not txt:
            return
        tw = self.tw_map.get(color)
        if tw is None:
            tw = fitz.TextWriter(self.page.rect)
            self.tw_map[color] = tw
        tw.append(pos, txt, font=self.font_bold if bold else self.font_reg, fontsize=fontsize)

    def commit(self):
        self.shape.commit()
        for color, tw in self.tw_map.items():
            tw.write_text(self.page, color=color)


def draw_card(canvas: PageCanvas, card: dict, x: float, y: float, col_w: float, accent_rgb: tuple, label_widths: dict[str, float]):
    h = card["height"]
    pad_x = card["pad_x"]
    pad_y = card["pad_y"]
    rect = fitz.Rect(x, y, x + col_w, y + h)

    # Card background & subtle border
    canvas.rect(rect, color=(0.88, 0.91, 0.94), fill=(0.985, 0.99, 0.995), width=0.5)
    # Left accent stripe
    canvas.rect(fitz.Rect(x, y, x + 2.6, y + h), color=None, fill=accent_rgb, width=0)

    ix = x + pad_x + 2.0
    iy = y + pad_y

    # Header left text
    canvas.text((ix, iy + 6.5), card["head_left"], bold=True, fontsize=6.4, color=(0.20, 0.25, 0.33))

    # Right feasibility/impact pill
    pill_bg, pill_fg = hex_badge_styles(card["item"]["feasibility"], card["item"]["impact"])
    px1 = x + col_w - pad_x
    px0 = px1 - card["fi_pill_w"]
    pill_rect = fitz.Rect(px0, iy - 0.5, px1, iy + 9.2)
    canvas.rect(pill_rect, color=pill_fg, fill=pill_bg, width=0.35)
    canvas.text((px0 + 5.0, iy + 6.4), card["fi_label"], bold=True, fontsize=6.1, color=pill_fg)

    iy += 12.0

    # Idea body lines
    for line in card["idea_lines"]:
        canvas.text((ix, iy + 6.8), line, bold=False, fontsize=7.4, color=(0.06, 0.09, 0.16))
        iy += 9.3

    # Metadata divider & lines
    if card["wrapped_meta"]:
        iy += 1.5
        canvas.line((ix, iy), (x + col_w - pad_x, iy), color=(0.90, 0.93, 0.95), width=0.4)
        iy += 3.5
        for lbl, lines in card["wrapped_meta"]:
            for li, line in enumerate(lines):
                if li == 0 and line.startswith(lbl):
                    lbl_w = label_widths[lbl]
                    canvas.text((ix, iy + 5.8), lbl, bold=True, fontsize=6.2, color=(0.20, 0.25, 0.33))
                    canvas.text((ix + lbl_w, iy + 5.8), line[len(lbl):], bold=False, fontsize=6.2, color=(0.28, 0.33, 0.41))
                else:
                    canvas.text((ix, iy + 5.8), line, bold=False, fontsize=6.2, color=(0.28, 0.33, 0.41))
                iy += 8.1


def build_pdf(limit: int | None = None):
    t0 = time.time()
    print(f"1. Loading dataset from {DATA_PATH}...")
    with gzip.open(DATA_PATH, "rt", encoding="utf-8") as f:
        data = json.load(f)

    # Render Part I via Playwright
    print("2. Rendering Part I (Cover, Analytics, 13 Flagship Suites, Bengali Ventures)...")
    front_pdf_path = ROOT / "data" / "exports" / "_front_matter_tmp.pdf"
    front_html = build_front_matter_html(data)
    render_front_matter_pdf(front_html, front_pdf_path)

    doc = fitz.open(str(front_pdf_path))
    front_pages_count = len(doc)
    print(f"   Part I rendered: {front_pages_count} pages")

    # Initial TOC for Part I
    toc = [
        [1, "Cover & Executive Overview", 1],
        [1, "Executive Analytics & Filtering Audit", 2],
        [1, "Part I: 13 Flagship AgroTech Product Suites", 3],
    ]
    for idx, s in enumerate(data["flagship_suites"], 1):
        toc.append([2, f"{idx}. [{s['tier']}-Tier] {s['short_name']} ({s['absorbed_ideas_count']:,} ideas)", 2 + idx])
    toc.append([1, "Multilingual (Bengali) Merged Ventures (6)", max(1, front_pages_count - 1)])

    # Prepare Part II ideas
    eng_ideas = [x for x in data["ideas"] if not x["is_bengali"]]
    if limit is not None:
        # Take balanced sample across categories when testing with --limit
        per_cat = max(1, limit // len(CATEGORY_ORDER))
        sampled = []
        by_c = defaultdict(list)
        for x in eng_ideas:
            by_c[x["category"]].append(x)
        for c in CATEGORY_ORDER:
            sampled.extend(by_c[c][:per_cat])
        eng_ideas = sampled[:limit]
        print(f"   [TEST MODE] Using {len(eng_ideas)} sampled English ideas")

    # Group by Category -> Sector
    grouped = defaultdict(lambda: defaultdict(list))
    for item in eng_ideas:
        grouped[item["category"]][item["sector"]].append(item)

    font_reg = fitz.Font(fontfile=FONT_REG_PATH)
    font_bold = fitz.Font(fontfile=FONT_BOLD_PATH)
    w74 = make_width_fn(font_reg, 7.4)
    w62 = make_width_fn(font_reg, 6.2)
    label_widths = {
        lbl: font_bold.text_length(lbl, fontsize=6.2)
        for lbl in ("Target: ", "Revenue: ", "Tech: ", "Topics: ")
    }

    page_w, page_h = 595.0, 842.0
    margin_x = 26.0
    margin_top = 38.0
    margin_bot = 30.0
    gutter = 10.0
    col_w = (page_w - 2 * margin_x - gutter) / 2.0
    max_y = page_h - margin_bot
    gap_y = 6.0

    current_canvas: list[PageCanvas | None] = [None]

    def new_catalog_canvas(cat_name: str, sector_name: str) -> PageCanvas:
        if current_canvas[0] is not None:
            current_canvas[0].commit()
        p = doc.new_page(width=page_w, height=page_h)
        c = PageCanvas(p, font_reg, font_bold)
        # Running header
        c.text((margin_x, 22.0), "AGROTECH PRODUCT IDEAS MASTER CATALOG 2026", bold=True, fontsize=7.0, color=(0.02, 0.59, 0.41))
        right_lbl = f"{cat_name}  •  {sector_name}"
        rw = font_bold.text_length(right_lbl, fontsize=6.8)
        c.text((page_w - margin_x - rw, 22.0), right_lbl, bold=True, fontsize=6.8, color=(0.39, 0.45, 0.55))
        c.line((margin_x, 27.0), (page_w - margin_x, 27.0), color=(0.88, 0.91, 0.94), width=0.6)
        current_canvas[0] = c
        return c

    print(f"3. Rendering Part II ({len(eng_ideas):,} English AgroTech ideas) via PyMuPDF...")
    rendered_count = 0
    for cat_idx, cat_name in enumerate(CATEGORY_ORDER, 1):
        sectors_dict = grouped.get(cat_name)
        if not sectors_dict:
            continue
        cat_total = sum(len(v) for v in sectors_dict.values())
        cat_meta = CATEGORY_META[cat_name]
        accent_rgb = cat_meta["color"]

        first_sec = next(s for s in SECTOR_ORDER if sectors_dict.get(s))
        canvas = new_catalog_canvas(cat_name, first_sec)
        cat_page_num = len(doc)
        toc.append([1, f"Part II.{cat_idx}: {cat_name} ({cat_total:,})", cat_page_num])

        # Draw Category Banner across top
        banner_rect = fitz.Rect(margin_x, margin_top, page_w - margin_x, margin_top + 48.0)
        canvas.rect(banner_rect, color=accent_rgb, fill=(0.96, 0.98, 0.97), width=0.8)
        canvas.rect(fitz.Rect(margin_x, margin_top, margin_x + 5.0, margin_top + 48.0), color=None, fill=accent_rgb, width=0)
        canvas.text((margin_x + 12.0, margin_top + 17.0), f"CATEGORY {cat_idx}: {cat_name.upper()}  ({cat_total:,} IDEAS)", bold=True, fontsize=10.5, color=(0.06, 0.09, 0.16))
        desc_lines = wrap_text_fast(font_reg, cat_meta["desc"], 7.4, page_w - 2 * margin_x - 20, w74)
        dy = margin_top + 29.0
        for dl in desc_lines[:2]:
            canvas.text((margin_x + 12.0, dy), dl, bold=False, fontsize=7.4, color=(0.28, 0.33, 0.41))
            dy += 9.5

        col = 0
        cur_y = margin_top + 56.0
        col_top_y = cur_y  # Right column on first page of category also starts below banner

        for sec_name in SECTOR_ORDER:
            sec_items = sectors_dict.get(sec_name)
            if not sec_items:
                continue

            # Sector sub-header height = 20pt; ensure room for subheader + at least 1 card (~95pt)
            if cur_y + 110.0 > max_y:
                if col == 0:
                    col = 1
                    cur_y = col_top_y
                else:
                    canvas = new_catalog_canvas(cat_name, sec_name)
                    col = 0
                    col_top_y = margin_top
                    cur_y = margin_top

            sec_x = margin_x if col == 0 else margin_x + col_w + gutter
            sec_rect = fitz.Rect(sec_x, cur_y, sec_x + col_w, cur_y + 17.0)
            canvas.rect(sec_rect, color=None, fill=(0.94, 0.96, 0.98), width=0)
            canvas.rect(fitz.Rect(sec_x, cur_y, sec_x + 3.0, cur_y + 17.0), color=None, fill=accent_rgb, width=0)
            canvas.text((sec_x + 7.5, cur_y + 11.5), f"{sec_name} ({len(sec_items):,})", bold=True, fontsize=7.6, color=(0.06, 0.09, 0.16))
            toc.append([2, f"{sec_name} ({len(sec_items):,})", len(doc)])
            cur_y += 22.0

            for item in sec_items:
                card = prepare_card(item, font_reg, font_bold, col_w, w74, w62)
                if cur_y + card["height"] > max_y:
                    if col == 0:
                        col = 1
                        cur_y = col_top_y
                    else:
                        canvas = new_catalog_canvas(cat_name, sec_name)
                        col = 0
                        col_top_y = margin_top
                        cur_y = margin_top
                cx = margin_x if col == 0 else margin_x + col_w + gutter
                draw_card(canvas, card, cx, cur_y, col_w, accent_rgb, label_widths)
                cur_y += card["height"] + gap_y
                rendered_count += 1

                if rendered_count % 5000 == 0:
                    print(f"   Rendered {rendered_count:,} / {len(eng_ideas):,} cards ({len(doc)} pages) in {time.time()-t0:.1f}s...")

    if current_canvas[0] is not None:
        current_canvas[0].commit()

    # Stamp running page footers on Part II pages via lightweight TextWriter
    total_pages = len(doc)
    print(f"4. Stamping page footers across {total_pages:,} total pages in {time.time()-t0:.1f}s...")
    for pno in range(front_pages_count, total_pages):
        p = doc[pno]
        sh = p.new_shape()
        sh.draw_line((margin_x, page_h - 24.0), (page_w - margin_x, page_h - 24.0))
        sh.finish(color=(0.88, 0.91, 0.94), width=0.5)
        sh.commit()
        tw = fitz.TextWriter(p.rect)
        tw.append((margin_x, page_h - 13.0), "ScholarInsyt / BAU Agro-Research Intelligence  •  AgroTech Product Ideas Master Catalog", font=font_reg, fontsize=6.6)
        tw.write_text(p, color=(0.39, 0.45, 0.55))
        pg_txt = f"Page {pno + 1:,} of {total_pages:,}"
        pw = font_bold.text_length(pg_txt, fontsize=6.8)
        tw2 = fitz.TextWriter(p.rect)
        tw2.append((page_w - margin_x - pw, page_h - 13.0), pg_txt, font=font_bold, fontsize=6.8)
        tw2.write_text(p, color=(0.20, 0.25, 0.33))

    doc.set_toc(toc)
    print("5. Subsetting fonts & compressing PDF...")
    doc.subset_fonts()
    out_path = PDF_OUT if limit is None else ROOT / "data" / "exports" / f"_test_{limit}_agrotech.pdf"
    doc.save(str(out_path), garbage=4, deflate=True)
    doc.close()
    front_pdf_path.unlink(missing_ok=True)

    mb = out_path.stat().st_size / (1024 * 1024)
    print(f"[SUCCESS] Wrote {out_path} ({total_pages:,} pages, {mb:.2f} MB) in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None, help="Optional max ideas for quick test build")
    args = parser.parse_args()
    build_pdf(limit=args.limit)
