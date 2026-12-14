"""
scripts/build_bangla_robotics_pdf.py
======================================
Generates `Bangla_Agro_Robotics_DIY_to_Launch_Blueprint_2026.pdf`:
  - 42 super-simplified Bangla robotics & hardware projects across 7 topics
    (Fisheries, Animal Husbandry, Veterinary Science, Agriculture,
     Agro Mechanization, Drone/UAV, 3D Printing).
  - Programmatic BOM totals, Bangladesh local market guides, step-by-step build
    process, launch-ready checklist, funding appeal guide, and buyer communities.
  - Uses Playwright Chrome/Edge for flawless HarfBuzz Bengali conjunct shaping
    and PyMuPDF for clickable PDF Bookmarks & running page numbers.
"""

import html
import sys
import time
from pathlib import Path

import fitz
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bangla_robotics_data_1 import TOPICS_PART_1
from bangla_robotics_data_2 import (
    MASTER_FUNDING_DIRECTORY,
    MASTER_MARKET_DIRECTORY,
    MASTER_SALES_COMMUNITIES,
    TOPICS_PART_2,
)

ROOT = Path(__file__).resolve().parent.parent
PDF_OUT = ROOT / "Bangla_Agro_Robotics_DIY_to_Launch_Blueprint_2026.pdf"
TMP_PDF = ROOT / "data" / "exports" / "_bangla_robotics_raw.pdf"

ALL_TOPICS = TOPICS_PART_1 + TOPICS_PART_2


def to_bn_num(n: int | str) -> str:
    trans = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
    if isinstance(n, int):
        return f"{n:,}".translate(trans)
    return str(n).translate(trans)


def build_html() -> str:
    total_projects = sum(len(t["projects"]) for t in ALL_TOPICS)

    # Master summary matrix rows
    matrix_rows = []
    topic_index_rows = []
    for t in ALL_TOPICS:
        budgets = [sum(row[3] for row in p["bom"]) for p in t["projects"]]
        min_b, max_b = min(budgets), max(budgets)
        topic_index_rows.append(f"""
        <tr>
          <td><span class="dot" style="background:{t['color']};"></span> <strong>টপিক {to_bn_num(t['num'])}:</strong> {html.escape(t['title'])}</td>
          <td class="num"><strong>{to_bn_num(len(t['projects']))}টি</strong></td>
          <td class="num">৳ {to_bn_num(min_b)} – ৳ {to_bn_num(max_b)}</td>
        </tr>""")
        for p in t["projects"]:
            tot_bom = sum(row[3] for row in p["bom"])
            matrix_rows.append(f"""
            <tr>
              <td><span class="code-badge" style="background:{t['bg']};color:{t['color']};border-color:{t['color']}44;">{html.escape(p['code'])}</span></td>
              <td><strong>{html.escape(p['title'])}</strong></td>
              <td>{html.escape(p['difficulty'])}</td>
              <td>{html.escape(p['build_time'])}</td>
              <td class="num"><strong>৳ {to_bn_num(tot_bom)}</strong></td>
              <td class="num">{html.escape(to_bn_num(p['selling_price']))}</td>
            </tr>""")

    # Market directory rows
    mkt_rows = []
    for place, items, best_for in MASTER_MARKET_DIRECTORY:
        mkt_rows.append(f"""
        <tr>
          <td><strong>{html.escape(place)}</strong></td>
          <td>{html.escape(items)}</td>
          <td>{html.escape(best_for)}</td>
        </tr>""")

    # Funding directory rows
    fund_rows = []
    for org, amt, focus, how in MASTER_FUNDING_DIRECTORY:
        fund_rows.append(f"""
        <tr>
          <td><strong>{html.escape(org)}</strong></td>
          <td><strong>{html.escape(amt)}</strong></td>
          <td>{html.escape(focus)}</td>
          <td>{html.escape(how)}</td>
        </tr>""")

    # Sales community cards
    sales_cards = []
    for cname, cdesc in MASTER_SALES_COMMUNITIES:
        sales_cards.append(f"""
        <div class="mini-card">
          <div class="mini-card-title">{html.escape(cname)}</div>
          <p>{html.escape(cdesc)}</p>
        </div>""")

    # All 7 topics & 42 project sections
    topics_html = []
    for t in ALL_TOPICS:
        t_cards_summary = "".join(
            f"<li><strong>{html.escape(p['code'])}:</strong> {html.escape(p['title'])} — প্রোটোটাইপ বাজেট: <strong>৳ {to_bn_num(sum(r[3] for r in p['bom']))}</strong></li>"
            for p in t["projects"]
        )
        proj_blocks = []
        for p_idx, p in enumerate(t["projects"], 1):
            bom_total = sum(r[3] for r in p["bom"])
            bom_rows_html = []
            for r_idx, (part, qty, where, price) in enumerate(p["bom"], 1):
                bom_rows_html.append(f"""
                <tr>
                  <td class="num">{to_bn_num(r_idx)}</td>
                  <td>{html.escape(part)}</td>
                  <td>{html.escape(qty)}</td>
                  <td>{html.escape(where)}</td>
                  <td class="num">৳ {to_bn_num(price)}</td>
                </tr>""")

            use_li = "".join(f"<li>{html.escape(u)}</li>" for u in p["use_cases"])
            step_li = "".join(
                f"<li><strong>ধাপ {to_bn_num(si)}:</strong> {html.escape(st)}</li>"
                for si, st in enumerate(p["steps"], 1)
            )
            launch_li = "".join(f"<li>{html.escape(l)}</li>" for l in p["launch_ready"])

            proj_blocks.append(f"""
            <article class="project-block" id="proj-{html.escape(p['code'])}">
              <div class="proj-header" style="border-left-color:{t['color']};background:{t['bg']};">
                <div class="proj-meta-row">
                  <span class="proj-code" style="background:{t['color']};">{html.escape(p['code'])}</span>
                  <span class="proj-pill">কঠিনতা: {html.escape(p['difficulty'])}</span>
                  <span class="proj-pill">সময়: {html.escape(p['build_time'])}</span>
                  <span class="proj-pill">প্রোটোটাইপ বাজেট: ৳ {to_bn_num(bom_total)}</span>
                  <span class="proj-pill">রেফারেন্স: {html.escape(p['db_ref'])}</span>
                </div>
                <h2>{html.escape(p['title'])}</h2>
                <p class="proj-summary">{html.escape(p['summary'])}</p>
              </div>

              <div class="two-col">
                <div class="box">
                  <div class="box-head" style="color:{t['color']};">ব্যবহারের ক্ষেত্র ও বাস্তব সমাধান (Use Cases)</div>
                  <ul class="clean-list">{use_li}</ul>
                </div>
                <div class="box">
                  <div class="box-head" style="color:{t['color']};">ব্যবসা, উৎপাদন খরচ ও লাভের হিসাব</div>
                  <div class="biz-stats">
                    <div><span>প্রোটোটাইপ মোট বাজেট:</span> <strong>৳ {to_bn_num(bom_total)}</strong></div>
                    <div><span>বাল্ক বাণিজ্যিক খরচ/ইউনিট:</span> <strong>{html.escape(to_bn_num(p['commercial_unit_cost']))}</strong></div>
                    <div><span>বাজারে বিক্রয়মূল্য:</span> <strong>{html.escape(to_bn_num(p['selling_price']))}</strong></div>
                  </div>
                </div>
              </div>

              <div class="box bom-box">
                <div class="box-head" style="color:{t['color']};">প্রয়োজনীয় যন্ত্রাংশ, কোথায় কিনবেন ও বাজেট তালিকা (BOM)</div>
                <table class="bom-table">
                  <thead>
                    <tr>
                      <th class="num" style="width:28px;">নং</th>
                      <th>যন্ত্রাংশ ও মডেল (Part Name &amp; Model)</th>
                      <th style="width:74px;">পরিমাণ</th>
                      <th style="width:145px;">কোথা থেকে কিনবেন</th>
                      <th class="num" style="width:78px;">দাম (আনুমানিক)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {''.join(bom_rows_html)}
                    <tr class="total-row">
                      <td colspan="4" style="text-align:right;"><strong>মোট প্রোটোটাইপ বাজেট (Total Estimated Budget):</strong></td>
                      <td class="num"><strong>৳ {to_bn_num(bom_total)}</strong></td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div class="box">
                <div class="box-head" style="color:{t['color']};">শুরু থেকে শেষ পর্যন্ত বানানোর সম্পূর্ণ ধাপ (Step-by-Step Build Process)</div>
                <ol class="step-list">{step_li}</ol>
              </div>

              <div class="two-col">
                <div class="box">
                  <div class="box-head" style="color:{t['color']};">লঞ্চ-রেডি চেকলিস্ট (Launch-Ready Roadmap)</div>
                  <ul class="clean-list">{launch_li}</ul>
                </div>
                <div class="box">
                  <div class="box-head" style="color:{t['color']};">ফান্ডিং ও বিক্রির জায়গা (Funding &amp; Buyers)</div>
                  <p class="small-p"><strong>ফান্ডের জন্য আবেদন:</strong> {html.escape(p['funding'])}</p>
                  <p class="small-p" style="margin-top:5px;"><strong>কাদের কাছে বিক্রি করবেন:</strong> {html.escape(p['sell_community'])}</p>
                </div>
              </div>
            </article>""")

        topics_html.append(f"""
        <section class="topic-banner-page" id="topic-{t['id']}">
          <div class="topic-hero" style="background:linear-gradient(135deg, {t['color']} 0%, #0F172A 100%);">
            <div class="topic-tag">টপিক {to_bn_num(t['num'])} / {to_bn_num(len(ALL_TOPICS))} • {to_bn_num(len(t['projects']))}টি প্র্যাকটিক্যাল প্রজেক্ট</div>
            <h1>{html.escape(t['title'])}</h1>
            <p>{html.escape(t['subtitle'])}</p>
          </div>
          <div class="topic-toc-box">
            <div class="section-title" style="border-left-color:{t['color']};">এই অধ্যায়ের প্রজেক্ট তালিকা</div>
            <ul class="topic-proj-list">{t_cards_summary}</ul>
          </div>
        </section>
        {''.join(proj_blocks)}""")

    return f"""<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="UTF-8" />
<title>বাংলা এগ্রো-রোবোটিক্স মেকার ও স্টার্টআপ গাইড ২০২৬</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 16mm 13mm 16mm 13mm;
  }}
  @page :first {{
    margin: 0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Nirmala UI', 'Vrinda', 'Segoe UI', Arial, sans-serif;
    color: #0F172A;
    background: #FFFFFF;
    font-size: 8.6pt;
    line-height: 1.48;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* COVER PAGE */
  .cover-page {{
    width: 210mm;
    min-height: 296mm;
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .cover-hero {{
    background: linear-gradient(135deg, #064E3B 0%, #0F766E 52%, #0F172A 100%);
    color: #FFFFFF;
    padding: 22mm 16mm 16mm 16mm;
  }}
  .cover-kicker {{
    display: inline-block;
    background: rgba(16, 185, 129, 0.22);
    border: 1px solid rgba(110, 231, 183, 0.55);
    color: #A7F3D0;
    font-size: 8.5pt;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 99px;
    margin-bottom: 12px;
  }}
  .cover-hero h1 {{
    font-size: 25pt;
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 10px;
  }}
  .cover-hero p {{
    font-size: 10.5pt;
    color: #D1FAE5;
    line-height: 1.5;
  }}
  .cover-body {{
    padding: 12mm 16mm 14mm 16mm;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 14px;
  }}
  .kpi-box {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: 3.5px solid #059669;
    border-radius: 8px;
    padding: 10px;
  }}
  .kpi-val {{ font-size: 16pt; font-weight: 800; color: #047857; line-height: 1.15; }}
  .kpi-lbl {{ font-size: 7.5pt; color: #475569; margin-top: 3px; font-weight: 600; }}

  .section-title {{
    font-size: 11.5pt;
    font-weight: 800;
    color: #0F172A;
    border-left: 4px solid #059669;
    padding-left: 9px;
    margin-bottom: 8px;
  }}

  table.clean {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8pt;
    margin-bottom: 10px;
  }}
  table.clean th {{
    background: #F1F5F9;
    color: #1E293B;
    text-align: left;
    padding: 6px 7px;
    font-weight: 700;
    border-bottom: 1.5px solid #CBD5E1;
  }}
  table.clean td {{
    padding: 5.5px 7px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: top;
  }}
  .num {{ text-align: right !important; font-variant-numeric: tabular-nums; }}
  .dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 2px; margin-right: 4px; }}
  .code-badge {{
    display: inline-block;
    font-size: 7.2pt;
    font-weight: 800;
    padding: 1.5px 6px;
    border-radius: 4px;
    border: 1px solid;
    white-space: nowrap;
  }}

  .page-break-section {{
    page-break-before: always;
  }}

  /* TOPIC BANNER */
  .topic-banner-page {{
    page-break-before: always;
    margin-bottom: 14px;
  }}
  .topic-hero {{
    color: #FFFFFF;
    border-radius: 10px;
    padding: 16px 18px;
    margin-bottom: 12px;
  }}
  .topic-tag {{
    display: inline-block;
    background: rgba(255,255,255,0.18);
    padding: 2.5px 10px;
    border-radius: 99px;
    font-size: 7.8pt;
    font-weight: 700;
    margin-bottom: 6px;
  }}
  .topic-hero h1 {{ font-size: 16.5pt; font-weight: 800; margin-bottom: 5px; line-height: 1.25; }}
  .topic-hero p {{ font-size: 9pt; color: #F1F5F9; }}
  .topic-toc-box {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 11px 14px;
  }}
  .topic-proj-list {{ padding-left: 18px; font-size: 8.6pt; line-height: 1.6; }}

  /* PROJECT BLOCK */
  .project-block {{
    page-break-before: always;
  }}
  .proj-header {{
    border: 1px solid #CBD5E1;
    border-left: 5px solid #059669;
    border-radius: 8px;
    padding: 10px 12px;
    margin-bottom: 9px;
    break-inside: avoid;
  }}
  .proj-meta-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    align-items: center;
    margin-bottom: 5px;
  }}
  .proj-code {{
    color: #FFFFFF;
    font-size: 7.5pt;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 4px;
  }}
  .proj-pill {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    color: #334155;
    font-size: 7.2pt;
    font-weight: 600;
    padding: 1.5px 7px;
    border-radius: 4px;
  }}
  .proj-header h2 {{
    font-size: 12.5pt;
    font-weight: 800;
    color: #0F172A;
    margin-bottom: 4px;
    line-height: 1.28;
  }}
  .proj-summary {{ font-size: 8.5pt; color: #1E293B; line-height: 1.45; }}

  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 8px;
  }}
  .box {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 8px 10px;
    margin-bottom: 8px;
    break-inside: avoid;
  }}
  .two-col .box {{ margin-bottom: 0; }}
  .box-head {{
    font-size: 8.2pt;
    font-weight: 800;
    margin-bottom: 5px;
    border-bottom: 1px solid #E2E8F0;
    padding-bottom: 3px;
  }}
  .clean-list {{ padding-left: 15px; font-size: 8pt; line-height: 1.45; color: #1E293B; }}
  .clean-list li {{ margin-bottom: 2.5px; }}
  .step-list {{ padding-left: 15px; font-size: 8.1pt; line-height: 1.46; color: #0F172A; list-style: none; padding-left: 0; }}
  .step-list li {{ margin-bottom: 4px; padding-left: 8px; border-left: 2px solid #CBD5E1; }}
  .biz-stats {{ font-size: 8pt; line-height: 1.55; }}
  .biz-stats div {{ display: flex; justify-content: space-between; border-bottom: 1px dashed #E2E8F0; padding: 2px 0; }}
  .small-p {{ font-size: 7.9pt; line-height: 1.45; color: #1E293B; }}

  table.bom-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.6pt;
  }}
  table.bom-table th {{
    background: #F1F5F9;
    color: #334155;
    text-align: left;
    padding: 4.5px 6px;
    border-bottom: 1.5px solid #CBD5E1;
    font-weight: 700;
  }}
  table.bom-table td {{
    padding: 4px 6px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: top;
  }}
  table.bom-table tr.total-row td {{
    background: #ECFDF5;
    color: #065F46;
    border-top: 1.5px solid #10B981;
    padding: 5px 6px;
  }}

  .mini-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 10px;
  }}
  .mini-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 4px solid #059669;
    border-radius: 7px;
    padding: 8px 10px;
    break-inside: avoid;
  }}
  .mini-card-title {{ font-size: 8.8pt; font-weight: 800; color: #047857; margin-bottom: 3px; }}
  .mini-card p {{ font-size: 8pt; color: #1E293B; line-height: 1.42; }}
  .callout {{
    background: #FFFBEB;
    border: 1px solid #F59E0B;
    border-left: 5px solid #D97706;
    border-radius: 7px;
    padding: 9px 12px;
    font-size: 8.2pt;
    line-height: 1.48;
    margin-bottom: 10px;
    break-inside: avoid;
  }}
</style>
</head>
<body>

  <!-- COVER PAGE -->
  <section class="cover-page">
    <div class="cover-hero">
      <div class="cover-kicker">BAU ও ScholarInsyt মেকার হ্যান্ডবুক • সম্পূর্ণ বাংলায় সহজ রোডম্যাপ</div>
      <h1>কৃষি, মৎস্য, পশুপালন, ভেটেরিনারি, ড্রোন ও ৩ডি প্রিন্টিং:<br/>৪২টি সহজ রোবোটিক্স প্রজেক্ট ব্লুপ্রিন্ট</h1>
      <p>
        পার্টস তালিকা (BOM), বাংলাদেশের কোন মার্কেটে পাবেন, আনুমানিক বাজেট, শুরু থেকে শেষ বানানোর ধাপ, লঞ্চ-রেডি চেকলিস্ট, ফান্ডিং আবেদন গাইড এবং কোথায় বিক্রি করবেন—সবকিছু এক বইয়ে!
      </p>
    </div>

    <div class="cover-body">
      <div>
        <div class="kpi-row">
          <div class="kpi-box">
            <div class="kpi-val">{to_bn_num(total_projects)}টি</div>
            <div class="kpi-lbl">সম্পূর্ণ রোবোটিক্স প্রজেক্ট</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-val">{to_bn_num(len(ALL_TOPICS))}টি</div>
            <div class="kpi-lbl">প্রধান টেক-এগ্রি সেক্টর</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-val">৳ ৯৫০ – ৩০হাজার</div>
            <div class="kpi-lbl">বাস্তবসম্মত বাজেট রেঞ্জ</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-val">৮+ ফান্ড</div>
            <div class="kpi-lbl">গ্রান্ট ও বিক্রয় নির্দেশিকা</div>
          </div>
        </div>

        <div class="section-title">বিষয়ভিত্তিক সূচিপত্র (৭টি সেক্টর × ৬টি করে = ৪২টি প্রজেক্ট)</div>
        <table class="clean">
          <thead>
            <tr>
              <th>সেক্টর / টপিক</th>
              <th class="num">প্রজেক্ট</th>
              <th class="num">বাজেট পরিসীমা (টাকা)</th>
            </tr>
          </thead>
          <tbody>
            {''.join(topic_index_rows)}
          </tbody>
        </table>
      </div>

      <div class="callout">
        <strong>বাজেট ও নিরাপত্তা নোট:</strong> এই বইয়ের প্রতিটি প্রজেক্টের দাম বাংলাদেশের স্থানীয় মার্কেট (নবাবপুর, পাটুয়াটুলি, ধোলাইখাল, TechShopBD, RoboticsBD, Robodoc) অনুযায়ী ২০২৬ সালের আনুমানিক প্রোটোটাইপ বাজারদরে হিসাব করা হয়েছে। বাল্কে তৈরি করলে খরচ ১৫–৩০% কমে আসে। ড্রোন ও ভেটেরিনারি/মেডিকেল যন্ত্রাংশ বাণিজ্যিকভাবে ছাড়ার আগে যথাক্রমে CAAB ও DLS/DoF নীতিমালা মেনে চলুন।
      </div>
    </div>
  </section>

  <!-- MASTER BUDGET MATRIX -->
  <section class="page-break-section" id="sec-matrix">
    <div class="section-title">একনজরে ৪২টি প্রজেক্টের বাজেট, সময় ও বিক্রয়মূল্য তালিকা</div>
    <p style="font-size:8.2pt;color:#475569;margin-bottom:8px;">
      আপনার পুঁজি ও সময় অনুযায়ী নিচের তালিকা থেকে প্রজেক্ট বেছে নিয়ে সরাসরি পিডিএফ বুকমার্ক থেকে সেই প্রজেক্টে চলে যান।
    </p>
    <table class="clean" style="font-size:7.3pt;">
      <thead>
        <tr>
          <th style="width:52px;">কোড</th>
          <th>প্রজেক্টের নাম</th>
          <th style="width:68px;">কঠিনতা</th>
          <th style="width:58px;">সময়</th>
          <th class="num" style="width:68px;">প্রোটোটাইপ খরচ</th>
          <th class="num" style="width:92px;">সম্ভাব্য বিক্রয়মূল্য</th>
        </tr>
      </thead>
      <tbody>
        {''.join(matrix_rows)}
      </tbody>
    </table>
  </section>

  <!-- MASTER MARKET DIRECTORY -->
  <section class="page-break-section" id="sec-markets">
    <div class="section-title">বাংলাদেশের কোথায় কী পার্টস কিনবেন (মাস্টার মার্কেট ডিরেক্টরি)</div>
    <table class="clean">
      <thead>
        <tr>
          <th style="width:170px;">মার্কেট / অনলাইন শপ</th>
          <th>কী কী পার্টস পাওয়া যায়</th>
          <th style="width:155px;">কেন সেরা?</th>
        </tr>
      </thead>
      <tbody>
        {''.join(mkt_rows)}
      </tbody>
    </table>

    <div class="section-title" style="margin-top:12px;">শুরু করার জন্য বেসিক মেকার টুলকিট (এককালীন ~৪,৫০০ টাকা)</div>
    <div class="mini-grid">
      <div class="mini-card">
        <div class="mini-card-title">ইলেকট্রনিক্স টুলস (পাটুয়াটুলি / নবাবপুর)</div>
        <p>৬০W টেম্পারেচার-কন্ট্রোলড সোল্ডারিং আয়রন + রাং-রজন (৬৫০৳), ডিজিটাল মাল্টিমিটার (৪৫০৳), ওয়্যার স্ট্রিপার ও কাটিং প্লায়ার্স (৪০০৳), হট গ্লু গান + সিলিকন স্টিক (৩৫০৳), ব্রেডবোর্ড ও জাম্পার তার সেট (৪০০৳)।</p>
      </div>
      <div class="mini-card">
        <div class="mini-card-title">মেকানিক্যাল ও টেস্টিং টুলস</div>
        <p>হ্যান্ড ড্রিল বা মিনি রোটারি টুল (১,২০০৳), ডিজিটাল ক্যালিপার (৪৫০৳), হিট-শ্রিংক টিউব ও ওয়াটারপ্রুফ সিলিকন সিল্যান্ট (৩০০৳), স্ক্রু-ড্রাইভার বিট সেট (৩০০৳)।</p>
      </div>
    </div>
  </section>

  <!-- ALL 7 TOPICS & 42 PROJECTS -->
  {''.join(topics_html)}

  <!-- MASTER FUNDING DIRECTORY -->
  <section class="page-break-section" id="sec-funding">
    <div class="section-title">ফান্ডিংয়ের জন্য কোথায় ও কীভাবে আবেদন করবেন (মাস্টার ফান্ডিং ডিরেক্টরি)</div>
    <p style="font-size:8.2pt;color:#475569;margin-bottom:8px;">
      নিজের টাকায় একটি কার্যকরী প্রোটোটাইপ (Working MVP) বানিয়ে ভিডিও করলে বাংলাদেশের নিচের প্রতিষ্ঠানগুলো থেকে ৫ লাখ থেকে কোটি টাকা পর্যন্ত অনুদান/ইক্যুইটি পাওয়া সম্ভব:
    </p>
    <table class="clean">
      <thead>
        <tr>
          <th style="width:145px;">প্রতিষ্ঠান ও ফান্ড</th>
          <th style="width:115px;">ফান্ডের পরিমাণ</th>
          <th style="width:135px;">কোন প্রজেক্ট নেয়</th>
          <th>আবেদনের কৌশল</th>
        </tr>
      </thead>
      <tbody>
        {''.join(fund_rows)}
      </tbody>
    </table>

    <div class="callout">
      <strong>গ্রান্ট/ফান্ড পাওয়ার ৪টি গোল্ডেন রুল:</strong> (১) শুধু আইডিয়া বা কাগজ নিয়ে নয়—অন্তত ১টি কাজ করা প্রোটোটাইপ আর ১ মিনিটের ফিল্ড-ভিডিও নিয়ে আবেদন করুন। (২) একজন কৃষক/খামারির হাতে যন্ত্রটি ব্যবহারের ডেটা (যেমন '৩০% পানি সাশ্রয়' বা '২০% খাবার কম লেগেছে') দেখান। (৩) BAU/BARI/BLRI/BFRI-এর একজন গবেষক বা অধ্যাপককে উপদেষ্টা (Advisor) রাখলে KGF ও MoST ফান্ড পাওয়ার সম্ভাবনা ৩ গুণ বাড়ে। (৪) প্রতি ইউনিট তৈরির খরচ ও বিক্রয়মূল্যের পরিষ্কার হিসাব রাখুন।
    </div>
  </section>

  <!-- MASTER SALES & LAUNCH PLAYBOOK -->
  <section class="page-break-section" id="sec-sales">
    <div class="section-title">কোথায় বিক্রি করবেন ও লঞ্চ-রেডি স্ট্র্যাটেজি প্লেবুক</div>
    <div class="mini-grid">
      {''.join(sales_cards)}
    </div>

    <div class="section-title" style="margin-top:8px;">০ থেকে প্রথম ১০০ কাস্টমার পাওয়ার ৬-ধাপের রোডম্যাপ</div>
    <div class="box">
      <ol class="step-list">
        <li><strong>ধাপ ১ — ৩টি ফ্রি পাইলট দিন:</strong> আপনার এলাকার ৩ জন পরিচিত খামারি/চাষির খামারে প্রোটোটাইপটি ফ্রি বসিয়ে ১৪–৩০ দিন চালান এবং তাদের মুখের রিভিউ ভিডিও করে রাখুন।</li>
        <li><strong>ধাপ ২ — রিলস/টিকটক ভিডিও মার্কেটিং:</strong> "২,০০০ টাকার এই যন্ত্র কীভাবে আপনার পুকুরের মাছ বাঁচাবে" — এমন সহজ বাংলায় ৬০-সেকেন্ডের মাঠ পর্যায়ের ভিডিও ফেসবুক/ইউটিউবে ছাড়ুন।</li>
        <li><strong>ধাপ ৩ — B2B ডিলার নেটওয়ার্ক ধরুন:</strong> সরাসরি একা কৃষকের কাছে যাওয়ার চেয়ে মফস্বলের বড় ফিড ডিলার, সার-কীটনাশকের দোকান বা হ্যাচারিতে ১টি ডেমো ইউনিট রেখে প্রতিটি সেলে ১০–১৫% কমিশন দিন।</li>
        <li><strong>ধাপ ৪ — 'যন্ত্র + সার্ভিস' বা কিস্তি মডেল:</strong> দামি যন্ত্র (যেমন ড্রোন বা ফিডার কার্ট) সরাসরি বিক্রি কঠিন হলে 'প্রতি একর ভাড়া' বা ৩-কিস্তিতে বিক্রি করুন।</li>
        <li><strong>ধাপ ৫ — ওয়ারেন্টি ও হোয়াটসঅ্যাপ সাপোর্ট:</strong> খামারিদের ভয়ের মূল কারণ 'নষ্ট হলে কে ঠিক করবে?'। অন্তত ৬ মাসের পার্টস রিপ্লেসমেন্ট ও হোয়াটসঅ্যাপ ভিডিও-কল সাপোর্ট দিন।</li>
        <li><strong>ধাপ ৬ — রেগুলেটরি ও সার্টিফিকেশন:</strong> ড্রোনের জন্য CAAB নিবন্ধন, কৃষি যন্ত্রের ভর্তুকির জন্য BARI/BRRI ফিল্ড ভ্যালিডেশন, এবং ভেট/ফুড প্রোডাক্টে DLS/BSTI মানদণ্ড নিশ্চিত করে জাতীয় স্কেলে নামুন।</li>
      </ol>
    </div>
  </section>

</body>
</html>"""


def render_pdf():
    t0 = time.time()
    html_str = build_html()
    TMP_PDF.parent.mkdir(parents=True, exist_ok=True)
    tmp_html = TMP_PDF.with_suffix(".html")
    tmp_html.write_text(html_str, encoding="utf-8")

    print("1. Rendering Bangla HTML -> PDF via Playwright Chrome/Edge...")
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
            raise RuntimeError("No Chrome/Edge executable found.")
        page = browser.new_page()
        page.goto(tmp_html.as_uri(), wait_until="load")
        hdr_tpl = (
            "<div style='width:100%;font-family:\"Nirmala UI\",Arial,sans-serif;font-size:7pt;"
            "color:#059669;font-weight:700;padding:0 13mm;border-bottom:0.5pt solid #E2E8F0;"
            "padding-bottom:3px;display:flex;justify-content:space-between;'>"
            "<span>BAU &amp; ScholarInsyt — ৪২টি এগ্রো-রোবোটিক্স মেকার ব্লুপ্রিন্ট ২০২৬</span>"
            "<span style='color:#64748B;font-weight:600;'>সহজ বাংলা গাইড</span>"
            "</div>"
        )
        ftr_tpl = (
            "<div style='width:100%;font-family:\"Nirmala UI\",Arial,sans-serif;font-size:7pt;"
            "color:#64748B;padding:0 13mm;border-top:0.5pt solid #E2E8F0;padding-top:3px;"
            "display:flex;justify-content:space-between;'>"
            "<span>সব বাংলা: পার্টস, বাজেট, ধাপে ধাপে তৈরি, ফান্ডিং ও বিক্রয় কমিউনিটি</span>"
            "<span style='color:#0F172A;font-weight:700;'>পৃষ্ঠা <span class='pageNumber'></span> / <span class='totalPages'></span></span>"
            "</div>"
        )
        page.pdf(
            path=str(TMP_PDF),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=True,
            header_template=hdr_tpl,
            footer_template=ftr_tpl,
        )
        browser.close()
    tmp_html.unlink(missing_ok=True)

    print("2. Building exact Bengali PDF Bookmarks via PyMuPDF...")
    doc = fitz.open(str(TMP_PDF))
    total_pages = len(doc)

    # Extract exact page numbers by matching section-unique markers (not cover/summary tables)
    toc = [
        [1, "কভার পেজ ও সূচিপত্র", 1],
    ]
    heading_targets = {}
    for pno in range(total_pages):
        txt = doc[pno].get_text("text")
        if "একনজরে ৪২টি প্রজেক্টের বাজেট" in txt and "matrix" not in heading_targets:
            heading_targets["matrix"] = pno + 1
        if "বাংলাদেশের কোথায় কী পার্টস কিনবেন" in txt and "markets" not in heading_targets:
            heading_targets["markets"] = pno + 1
        if "ফান্ডিংয়ের জন্য কোথায় ও কীভাবে আবেদন করবেন" in txt and "funding" not in heading_targets:
            heading_targets["funding"] = pno + 1
        if "কোথায় বিক্রি করবেন ও লঞ্চ-রেডি স্ট্র্যাটেজি" in txt and "sales" not in heading_targets:
            heading_targets["sales"] = pno + 1
        for t in ALL_TOPICS:
            tkey = f"topic_{t['id']}"
            tag_marker = f"টপিক {to_bn_num(t['num'])} / {to_bn_num(len(ALL_TOPICS))}"
            if tag_marker in txt and tkey not in heading_targets:
                heading_targets[tkey] = pno + 1
            for pr in t["projects"]:
                pkey = f"proj_{pr['code']}"
                # Project start page always has `CODE\nকঠিনতা:` in its header card
                if f"{pr['code']}\nকঠিনতা:" in txt and pkey not in heading_targets:
                    heading_targets[pkey] = pno + 1

    if "matrix" in heading_targets:
        toc.append([1, "একনজরে ৪২টি প্রজেক্টের বাজেট তালিকা", heading_targets["matrix"]])
    if "markets" in heading_targets:
        toc.append([1, "মাস্টার পার্টস ও মার্কেট ডিরেক্টরি", heading_targets["markets"]])

    for t in ALL_TOPICS:
        tpg = heading_targets.get(f"topic_{t['id']}", 1)
        toc.append([1, f"টপিক {to_bn_num(t['num'])}: {t['title']}", tpg])
        for pr in t["projects"]:
            ppg = heading_targets.get(f"proj_{pr['code']}", tpg)
            toc.append([2, f"{pr['code']}: {pr['title']}", ppg])

    if "funding" in heading_targets:
        toc.append([1, "মাস্টার ফান্ডিং অ্যাপিল ডিরেক্টরি", heading_targets["funding"]])
    if "sales" in heading_targets:
        toc.append([1, "বিক্রয় কমিউনিটি ও লঞ্চ প্লেবুক", heading_targets["sales"]])

    doc.set_toc(toc)
    doc.subset_fonts()
    doc.save(str(PDF_OUT), garbage=4, deflate=True)
    doc.close()
    TMP_PDF.unlink(missing_ok=True)

    size_mb = PDF_OUT.stat().st_size / (1024 * 1024)
    print(f"[SUCCESS] Built {PDF_OUT} ({total_pages} pages, {size_mb:.2f} MB) in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    render_pdf()
