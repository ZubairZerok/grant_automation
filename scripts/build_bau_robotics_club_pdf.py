"""
scripts/build_bau_robotics_club_pdf.py
======================================
Generates `BAU_Robotics_Club_All_Faculties_Departments_Blueprint_2026.pdf`:
  - 6 Official Faculties of BAU (Bangladesh Agricultural University)
  - 46 Official Departments (1 easy, fast, verified tech/robotics/mechanization project each)
  - 24 Priority Fast-Track Club Builds (4 highlighted ★ builds per Faculty)
  - Verified 2026 Bangladesh hardware prices, real BAU researchers & pitch tips,
    step-by-step build instructions, 2026 ultra-updated upgrades, SVG charts,
    clickable PDF Bookmarks, and automatic 1-page-per-project fit verification.
"""

import html
import sys
import time
from pathlib import Path

import fitz
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bau_club_data_part1 import (
    BAU_ECOSYSTEM_HUBS,
    BD_MARKET_2026,
    CLUB_STARTER_TOOLKIT,
    FACULTIES_PART_1,
)
from bau_club_data_part2 import (
    CLUB_ROADMAP_90_DAYS,
    FACULTIES_PART_2,
    FUNDING_PATHWAYS,
    TECH_2026_UPGRADES,
)

ROOT = Path(__file__).resolve().parent.parent
PDF_OUT = ROOT / "BAU_Robotics_Club_All_Faculties_Departments_Blueprint_2026.pdf"
TMP_PDF = ROOT / "data" / "exports" / "_bau_club_raw.pdf"

ALL_FACULTIES = FACULTIES_PART_1 + FACULTIES_PART_2


def to_bn_num(n: int | str) -> str:
    trans = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
    if isinstance(n, int):
        return f"{n:,}".translate(trans)
    return str(n).translate(trans)


def build_faculty_budget_svg() -> str:
    """Clean horizontal SVG bar chart showing Priority-4 & All-Dept Avg Budget per Faculty."""
    rows_svg = []
    max_val = 6000
    bar_x = 248
    max_w = 230
    y = 28
    for f in ALL_FACULTIES:
        all_costs = [sum(r[3] for r in p["bom"]) for p in f["projects"]]
        prio_costs = [sum(r[3] for r in p["bom"]) for p in f["projects"] if p["priority"]]
        avg_all = round(sum(all_costs) / len(all_costs))
        sum_prio4 = sum(prio_costs)
        w = min(max_w, round((avg_all / max_val) * max_w))
        rows_svg.append(
            f'<text x="8" y="{y + 13}" font-size="9" font-weight="700" fill="#1E293B">{html.escape(f["name_bn"])} ({to_bn_num(len(f["projects"]))})</text>'
            f'<rect x="{bar_x}" y="{y + 2}" width="{max_w}" height="13" rx="4" fill="#F1F5F9"/>'
            f'<rect x="{bar_x}" y="{y + 2}" width="{w}" height="13" rx="4" fill="{f["color"]}"/>'
            f'<text x="{bar_x + max_w + 8}" y="{y + 12}" font-size="8.6" font-weight="700" fill="#0F172A">গড় ৳{to_bn_num(avg_all)} | ৪★ মোট ৳{to_bn_num(sum_prio4)}</text>'
        )
        y += 28
    h = y + 8
    return (
        f'<svg viewBox="0 0 680 {h}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'style="font-family:\'Nirmala UI\',\'Segoe UI\',sans-serif;background:#FFFFFF;border:1px solid #E2E8F0;border-radius:8px;">'
        f'<text x="8" y="17" font-size="9.8" font-weight="800" fill="#0F172A">অনুষদভিত্তিক গড় প্রজেক্ট বাজেট ও ৪টি ★ ফাস্ট-ট্র্যাক প্রজেক্টের মোট খরচ (টাকায়)</text>'
        f'{"".join(rows_svg)}</svg>'
    )


def build_tech_flow_svg() -> str:
    """Clean 5-stage 2026 ultra-updated Agri-Robotics architecture SVG diagram."""
    boxes = [
        ("১. ফিল্ড সেন্সিং", "pH, আর্দ্রতা, গ্যাস,\nIR তাপ, ক্যামেরা", "#059669"),
        ("২. এজ-AI মস্তিষ্ক", "ESP32-S3 + TinyML\nঅফলাইন Edge Impulse", "#7C3AED"),
        ("৩. তারবিহীন নেট", "ESP-NOW (২০০মি) /\nLoRa SX1278 (৩ কিমি)", "#0284C7"),
        ("৪. বাংলা ক্লাউড/বট", "Telegram বট অ্যালার্ট\nও ফ্রি ওয়েব ড্যাশবোর্ড", "#EA580C"),
        ("৫. স্মার্ট অ্যাকশন", "অটো পাম্প, ফ্যান,\nফিডার, সার্ভো গেট", "#0D9488"),
    ]
    parts = []
    x = 12
    for idx, (title, sub, col) in enumerate(boxes):
        parts.append(
            f'<rect x="{x}" y="12" width="114" height="62" rx="8" fill="{col}12" stroke="{col}" stroke-width="1.6"/>'
            f'<rect x="{x}" y="12" width="114" height="19" rx="6" fill="{col}"/>'
            f'<text x="{x + 57}" y="25" text-anchor="middle" font-size="8.6" font-weight="800" fill="#FFFFFF">{title}</text>'
        )
        lines = sub.split("\n")
        for li, ln in enumerate(lines):
            parts.append(
                f'<text x="{x + 57}" y="{46 + li * 13}" text-anchor="middle" font-size="7.8" font-weight="600" fill="#1E293B">{ln}</text>'
            )
        if idx < len(boxes) - 1:
            ax = x + 116
            parts.append(
                f'<line x1="{ax}" y1="43" x2="{ax + 12}" y2="43" stroke="#64748B" stroke-width="2"/>'
                f'<polygon points="{ax + 12},39 {ax + 18},43 {ax + 12},47" fill="#64748B"/>'
            )
        x += 134
    return (
        '<svg viewBox="0 0 680 86" width="100%" xmlns="http://www.w3.org/2000/svg" '
        'style="font-family:\'Nirmala UI\',\'Segoe UI\',sans-serif;background:#F8FAFC;border:1px solid #CBD5E1;border-radius:8px;margin-bottom:8px;">'
        + "".join(parts)
        + "</svg>"
    )


def build_html() -> str:
    total_depts = sum(len(f["projects"]) for f in ALL_FACULTIES)
    total_prio = sum(sum(1 for p in f["projects"] if p["priority"]) for f in ALL_FACULTIES)
    all_budgets = [sum(r[3] for r in p["bom"]) for f in ALL_FACULTIES for p in f["projects"]]
    min_b, max_b = min(all_budgets), max(all_budgets)
    prio_total_cost = sum(sum(r[3] for r in p["bom"]) for f in ALL_FACULTIES for p in f["projects"] if p["priority"])

    # Cover faculty summary rows
    cov_fac_rows = []
    for f in ALL_FACULTIES:
        f_budgets = [sum(r[3] for r in p["bom"]) for p in f["projects"]]
        p_cnt = sum(1 for p in f["projects"] if p["priority"])
        p_sum = sum(sum(r[3] for r in p["bom"]) for p in f["projects"] if p["priority"])
        cov_fac_rows.append(f"""
        <tr>
          <td><span class="dot" style="background:{f['color']};"></span><strong>{to_bn_num(f['num'])}. {html.escape(f['name_bn'])}</strong> <span style="color:#64748B;font-size:7.3pt;">({html.escape(f['name_en'])})</span></td>
          <td class="num"><strong>{to_bn_num(len(f['projects']))}টি</strong></td>
          <td class="num"><span class="star-pill">★ {to_bn_num(p_cnt)}টি</span></td>
          <td class="num">৳{to_bn_num(min(f_budgets))} – ৳{to_bn_num(max(f_budgets))}</td>
          <td class="num"><strong>৳{to_bn_num(p_sum)}</strong></td>
        </tr>""")

    # Master 46-dept matrix rows (split cleanly across pages if needed via normal table flow)
    matrix_rows_1 = []
    matrix_rows_2 = []
    all_flat = [(f, p) for f in ALL_FACULTIES for p in f["projects"]]
    for idx, (f, p) in enumerate(all_flat):
        tot = sum(r[3] for r in p["bom"])
        star = '<span class="star-mini">★ ক্লাব পিক</span>' if p["priority"] else '<span class="dept-mini">বিভাগীয়</span>'
        row = f"""
        <tr>
          <td><span class="code-badge" style="background:{f['bg']};color:{f['color']};border-color:{f['color']}44;">{html.escape(p['code'])}</span></td>
          <td><strong>{html.escape(p['dept_bn'])}</strong></td>
          <td>{html.escape(p['title'])}</td>
          <td>{star}</td>
          <td>{html.escape(p['build_time'])}</td>
          <td class="num"><strong>৳{to_bn_num(tot)}</strong></td>
        </tr>"""
        if idx < 25:
            matrix_rows_1.append(row)
        else:
            matrix_rows_2.append(row)

    # Ecosystem cards
    eco_cards = []
    for ename, esub, edesc in BAU_ECOSYSTEM_HUBS:
        eco_cards.append(f"""
        <div class="mini-card">
          <div class="mini-card-title">{html.escape(ename)}</div>
          <div class="mini-card-sub">{html.escape(esub)}</div>
          <p>{html.escape(edesc)}</p>
        </div>""")

    # Market directory rows
    mkt_rows = "".join(
        f"<tr><td><strong>{html.escape(m[0])}</strong></td><td>{html.escape(m[1])}</td><td>{html.escape(m[2])}</td></tr>"
        for m in BD_MARKET_2026
    )

    # Club starter toolkit rows
    toolkit_total = sum(t[2] for t in CLUB_STARTER_TOOLKIT)
    toolkit_rows = "".join(
        f"<tr><td><strong>{html.escape(t[0])}</strong></td><td>{html.escape(t[1])}</td><td class='num'><strong>৳{to_bn_num(t[2])}</strong></td></tr>"
        for t in CLUB_STARTER_TOOLKIT
    )

    # 6 Faculty sections + 46 Project Pages
    faculties_html = []
    for f in ALL_FACULTIES:
        f_budgets = [sum(r[3] for r in p["bom"]) for p in f["projects"]]
        p_projects = [p for p in f["projects"] if p["priority"]]
        p_cost_sum = sum(sum(r[3] for r in p["bom"]) for p in p_projects)

        # Priority 4 Fast-Track cards on Faculty Banner Page
        prio_cards = []
        for pp in p_projects:
            pp_cost = sum(r[3] for r in pp["bom"])
            prio_cards.append(f"""
            <div class="prio-card" style="border-top:3.5px solid {f['color']};">
              <div class="prio-top">
                <span class="code-badge" style="background:{f['color']};color:#FFFFFF;border-color:{f['color']};">★ {html.escape(pp['code'])}</span>
                <span class="prio-dept">{html.escape(pp['dept_bn'])}</span>
              </div>
              <div class="prio-title">{html.escape(pp['title'])}</div>
              <div class="prio-meta">সময়: <strong>{html.escape(pp['build_time'])}</strong> • কঠিনতা: <strong>{html.escape(pp['difficulty'])}</strong> • বাজেট: <strong>৳{to_bn_num(pp_cost)}</strong></div>
            </div>""")

        # All dept summary table on Faculty Banner Page
        is_compact = len(f["projects"]) > 8
        fac_dept_rows = []
        for p in f["projects"]:
            pc = sum(r[3] for r in p["bom"])
            badge = '<span class="star-mini">★ ফাস্ট-ট্র্যাক</span>' if p["priority"] else "বিভাগীয়"
            raw_res = p["researchers"][0].split("—")[0].strip() if p["researchers"] else ""
            # Trim email inside parenthetical for ultra-clean single-line summary table
            if is_compact and "," in raw_res and "@" in raw_res:
                parts_r = raw_res.split("(", 1)
                if len(parts_r) == 2:
                    inside = parts_r[1].rstrip(")")
                    clean_inside = ", ".join(seg.strip() for seg in inside.split(",") if "@" not in seg)
                    raw_res = f"{parts_r[0].strip()} ({clean_inside})"
            fac_dept_rows.append(f"""
            <tr>
              <td><strong>{html.escape(p['code'])}</strong></td>
              <td><strong>{html.escape(p['dept_bn'])}</strong></td>
              <td>{html.escape(p['title'])}</td>
              <td>{badge}</td>
              <td style="font-size:6.9pt;">{html.escape(raw_res)}</td>
              <td class="num"><strong>৳{to_bn_num(pc)}</strong></td>
            </tr>""")

        # Individual 1-page Project Cards
        proj_pages = []
        for p in f["projects"]:
            bom_total = sum(r[3] for r in p["bom"])
            bom_rows = []
            for ri, (part, qty, where, price) in enumerate(p["bom"], 1):
                bom_rows.append(f"""
                <tr>
                  <td class="num">{to_bn_num(ri)}</td>
                  <td><strong>{html.escape(part)}</strong></td>
                  <td>{html.escape(qty)}</td>
                  <td>{html.escape(where)}</td>
                  <td class="num">৳{to_bn_num(price)}</td>
                </tr>""")

            res_li = "".join(f"<li>{html.escape(r)}</li>" for r in p["researchers"])
            steps_html = "".join(
                f'<div class="step-item"><span class="step-num" style="background:{f["color"]};">{to_bn_num(si)}</span><span>{html.escape(st)}</span></div>'
                for si, st in enumerate(p["steps"], 1)
            )
            prio_pill = (
                '<span class="prio-badge">★ ক্লাবের ফাস্ট-ট্র্যাক (অনুষদের সেরা ৪টির ১টি)</span>'
                if p["priority"]
                else f'<span class="dept-badge" style="color:{f["color"]};border-color:{f["color"]}55;">বিভাগীয় স্পেশাল প্রজেক্ট</span>'
            )

            proj_pages.append(f"""
            <article class="project-page" id="proj-{html.escape(p['code'])}">
              <div class="proj-banner" style="border-left:5.5px solid {f['color']};background:{f['bg']};">
                <div class="proj-top-bar">
                  <div class="proj-badges-left">
                    <span class="proj-code-pill" style="background:{f['color']};">{html.escape(p['code'])}</span>
                    <span class="fac-crumb" style="color:{f['accent']};">{html.escape(f['name_bn'])} • {html.escape(p['dept_bn'])} ({html.escape(p['dept_en'])})</span>
                  </div>
                  {prio_pill}
                </div>
                <h2>{html.escape(p['title'])}</h2>
                <div class="proj-sub-row">
                  <span class="en-sub">{html.escape(p['subtitle'])}</span>
                  <div class="kpi-pills">
                    <span class="kp">কঠিনতা: <strong>{html.escape(p['difficulty'])}</strong></span>
                    <span class="kp">সময়: <strong>{html.escape(p['build_time'])}</strong></span>
                    <span class="kp kp-cost" style="border-color:{f['color']};color:{f['accent']};">মোট বাজেট: <strong>৳{to_bn_num(bom_total)}</strong></span>
                  </div>
                </div>
              </div>

              <div class="two-col-asymm">
                <div class="card">
                  <div class="card-head" style="color:{f['accent']};">১. যন্ত্রটি কী কাজ করবে ও কেন দরকার?</div>
                  <p class="card-text">{html.escape(p['what_it_does'])}</p>
                </div>
                <div class="card">
                  <div class="card-head" style="color:{f['accent']};">২. কোন গবেষক/স্যারের কাছে যাবেন ও কী বলবেন?</div>
                  <ul class="res-list">{res_li}</ul>
                  <div class="pitch-box" style="background:{f['bg']};border-left-color:{f['color']};">
                    <strong>স্যারকে বলার সহজ কথা:</strong> {html.escape(p['approach_pitch'])}
                  </div>
                </div>
              </div>

              <div class="card">
                <div class="card-head" style="color:{f['accent']};">৩. প্রয়োজনীয় যন্ত্রাংশ, কোথায় পাবেন ও ২০২৬ বাজারদর (BOM)</div>
                <table class="bom-table">
                  <thead>
                    <tr>
                      <th class="num" style="width:24px;">নং</th>
                      <th>যন্ত্রাংশের নাম ও মডেল</th>
                      <th style="width:54px;">পরিমাণ</th>
                      <th style="width:140px;">কোথা থেকে কিনবেন</th>
                      <th class="num" style="width:66px;">দাম (টাকা)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {''.join(bom_rows)}
                    <tr class="bom-total" style="background:{f['bg']};color:{f['accent']};">
                      <td colspan="4" style="text-align:right;"><strong>প্রজেক্টের সর্বমোট প্রোটোটাইপ বাজেট (Total Cost):</strong></td>
                      <td class="num"><strong>৳{to_bn_num(bom_total)}</strong></td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div class="card">
                <div class="card-head" style="color:{f['accent']};">৪. শুরু থেকে শেষ বানানোর সহজ ধাপ (Step-by-Step Build Process)</div>
                <div class="steps-grid">{steps_html}</div>
              </div>

              <div class="two-col-even">
                <div class="upgrade-box">
                  <div class="ub-head">৫. ২০২৬ আল্ট্রা-আপডেটেড ভার্সন বানাবেন কীভাবে?</div>
                  <p>{html.escape(p['upgrade_2026'])}</p>
                </div>
                <div class="tip-box">
                  <div class="tb-head">৬. দ্রুত শেষ করার শর্টকাট ও ক্লাব টিপস</div>
                  <p>{html.escape(p['fast_tip'])}<br/><strong>পরবর্তী ধাপ:</strong> প্রোটোটাইপ শেষে Fab Lab BAU-তে কেসিং ফিনিশ করে UIHP BAU বা বিভাগীয় সেমিনারে প্রেজেন্ট করুন।</p>
                </div>
              </div>
            </article>""")

        fac_cls = "faculty-banner-page compact-fac" if is_compact else "faculty-banner-page"
        tbl_cls = "clean-tbl compact-tbl" if is_compact else "clean-tbl"
        faculties_html.append(f"""
        <section class="{fac_cls}" id="fac-{f['id']}">
          <div class="fac-hero" style="background:linear-gradient(135deg, {f['color']} 0%, #0F172A 100%);">
            <div class="fac-kicker">অনুষদ {to_bn_num(f['num'])} / ৬ • {to_bn_num(len(f['projects']))}টি বিভাগীয় প্রজেক্ট (সেরা ৪টি ★ ফাস্ট-ট্র্যাকসহ)</div>
            <h1>{html.escape(f['name_bn'])} ({html.escape(f['name_en'])})</h1>
            <p>{html.escape(f['overview'])}</p>
            <div class="fac-labs-bar"><strong>ক্যাম্পাস ল্যাব ও ফিল্ড সাপোর্ট:</strong> {html.escape(f['faculty_labs'])}</div>
          </div>

          <div class="sec-heading" style="border-left-color:{f['color']};">এই অনুষদে ক্লাবের প্রথম পছন্দ: ৪টি ফাস্ট-ট্র্যাক প্রজেক্ট (৪টি মোট বাজেট: ৳{to_bn_num(p_cost_sum)})</div>
          <div class="prio-grid">{''.join(prio_cards)}</div>

          <div class="sec-heading" style="border-left-color:{f['color']};margin-top:6px;">অনুষদের সকল বিভাগের প্রজেক্ট, গবেষক ও বাজেট তালিকা</div>
          <table class="{tbl_cls}" style="font-size:{'6.85pt' if is_compact else '7.45pt'};">
            <thead>
              <tr>
                <th style="width:42px;">কোড</th>
                <th style="width:120px;">বিভাগের নাম</th>
                <th>প্রস্তাবিত রোবোটিক্স/টেক প্রজেক্ট</th>
                <th style="width:64px;">অগ্রাধিকার</th>
                <th style="width:142px;">প্রধান যোগাযোগ (গবেষক)</th>
                <th class="num" style="width:54px;">বাজেট</th>
              </tr>
            </thead>
            <tbody>{''.join(fac_dept_rows)}</tbody>
          </table>
        </section>
        {''.join(proj_pages)}""")

    # 2026 Tech Stack cards
    tech_cards = "".join(
        f"""<div class="tech-card">
          <div class="tech-top"><strong>{html.escape(t[0])}</strong><span class="tech-cost">{html.escape(t[1])}</span></div>
          <p>{html.escape(t[2])}</p>
        </div>"""
        for t in TECH_2026_UPGRADES
    )

    roadmap_rows = "".join(
        f"<tr><td style='width:165px;'><strong>{html.escape(r[0])}</strong></td><td>{html.escape(r[1])}</td></tr>"
        for r in CLUB_ROADMAP_90_DAYS
    )
    funding_rows = "".join(
        f"<tr><td style='width:175px;'><strong>{html.escape(f[0])}</strong></td><td style='width:110px;'><strong>{html.escape(f[1])}</strong></td><td>{html.escape(f[2])}</td></tr>"
        for f in FUNDING_PATHWAYS
    )

    return f"""<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="UTF-8" />
<title>BAU Robotics Club — ৬ অনুষদ ও ৪৬ বিভাগের সহজ বাংলা রোবোটিক্স ব্লুপ্রিন্ট ২০২৬</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 12mm 11mm 12mm 11mm;
  }}
  @page :first {{
    margin: 0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Nirmala UI', 'Kalpurush', 'Segoe UI', Arial, sans-serif;
    color: #0F172A;
    background: #FFFFFF;
    font-size: 8.15pt;
    line-height: 1.4;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* COVER PAGE */
  .cover-page {{
    width: 210mm;
    height: 296mm;
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #FFFFFF;
  }}
  .cover-hero {{
    background: linear-gradient(135deg, #022C22 0%, #065F46 48%, #0F172A 100%);
    color: #FFFFFF;
    padding: 18mm 15mm 14mm 15mm;
    position: relative;
    overflow: hidden;
  }}
  .cover-kicker {{
    display: inline-block;
    background: rgba(16, 185, 129, 0.22);
    border: 1px solid rgba(110, 231, 183, 0.55);
    color: #A7F3D0;
    font-size: 8.4pt;
    font-weight: 700;
    padding: 3.5px 12px;
    border-radius: 99px;
    margin-bottom: 10px;
  }}
  .cover-hero h1 {{
    font-size: 23.5pt;
    font-weight: 800;
    line-height: 1.22;
    margin-bottom: 9px;
  }}
  .cover-hero p {{
    font-size: 10pt;
    color: #D1FAE5;
    line-height: 1.5;
    max-width: 94%;
  }}
  .cover-body {{
    padding: 10mm 15mm 11mm 15mm;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 9px;
    margin-bottom: 11px;
  }}
  .kpi-box {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: 3.5px solid #059669;
    border-radius: 8px;
    padding: 8px 9px;
  }}
  .kpi-val {{ font-size: 14.5pt; font-weight: 800; color: #047857; line-height: 1.15; }}
  .kpi-lbl {{ font-size: 7.4pt; color: #475569; margin-top: 2px; font-weight: 600; }}

  .sec-heading {{
    font-size: 10.5pt;
    font-weight: 800;
    color: #0F172A;
    border-left: 4px solid #059669;
    padding-left: 8px;
    margin-bottom: 6px;
  }}

  table.clean-tbl {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.8pt;
    margin-bottom: 8px;
  }}
  table.clean-tbl th {{
    background: #F1F5F9;
    color: #1E293B;
    text-align: left;
    padding: 5px 6px;
    font-weight: 700;
    border-bottom: 1.5px solid #CBD5E1;
  }}
  table.clean-tbl td {{
    padding: 4.5px 6px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: top;
  }}
  .num {{ text-align: right !important; font-variant-numeric: tabular-nums; }}
  .dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 2px; margin-right: 4px; }}
  .star-pill {{
    background: #FEF3C7;
    color: #B45309;
    border: 1px solid #F59E0B;
    font-weight: 800;
    font-size: 7.2pt;
    padding: 1px 6px;
    border-radius: 99px;
  }}
  .star-mini {{
    background: #FEF3C7;
    color: #B45309;
    font-weight: 800;
    font-size: 6.9pt;
    padding: 1px 5px;
    border-radius: 4px;
    white-space: nowrap;
  }}
  .dept-mini {{
    background: #F1F5F9;
    color: #475569;
    font-weight: 600;
    font-size: 6.9pt;
    padding: 1px 5px;
    border-radius: 4px;
    white-space: nowrap;
  }}
  .code-badge {{
    display: inline-block;
    font-size: 7pt;
    font-weight: 800;
    padding: 1.5px 5px;
    border-radius: 4px;
    border: 1px solid;
    white-space: nowrap;
  }}
  .callout-amber {{
    background: #FFFBEB;
    border: 1px solid #F59E0B;
    border-left: 5px solid #D97706;
    border-radius: 7px;
    padding: 8px 11px;
    font-size: 7.9pt;
    line-height: 1.44;
  }}

  .page-break {{ page-break-before: always; }}

  .mini-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 9px;
  }}
  .mini-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 4px solid #059669;
    border-radius: 7px;
    padding: 7px 9px;
  }}
  .mini-card-title {{ font-size: 8.7pt; font-weight: 800; color: #047857; }}
  .mini-card-sub {{ font-size: 7.2pt; font-weight: 700; color: #475569; margin-bottom: 3px; }}
  .mini-card p {{ font-size: 7.6pt; color: #1E293B; line-height: 1.38; }}

  /* FACULTY BANNER PAGE */
  .faculty-banner-page {{
    page-break-before: always;
  }}
  .fac-hero {{
    color: #FFFFFF;
    border-radius: 9px;
    padding: 12px 15px;
    margin-bottom: 9px;
  }}
  .fac-kicker {{
    display: inline-block;
    background: rgba(255,255,255,0.2);
    padding: 2px 9px;
    border-radius: 99px;
    font-size: 7.4pt;
    font-weight: 700;
    margin-bottom: 4px;
  }}
  .fac-hero h1 {{ font-size: 14.5pt; font-weight: 800; margin-bottom: 4px; line-height: 1.2; }}
  .fac-hero p {{ font-size: 8.1pt; color: #F1F5F9; line-height: 1.4; margin-bottom: 5px; }}
  .fac-labs-bar {{
    background: rgba(15, 23, 42, 0.35);
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 5px;
    padding: 4px 8px;
    font-size: 7.3pt;
    color: #E2E8F0;
  }}
  .prio-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 7px;
    margin-bottom: 8px;
  }}
  .prio-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 7px 9px;
  }}
  .prio-top {{ display: flex; align-items: center; gap: 6px; margin-bottom: 3px; }}
  .prio-dept {{ font-size: 7.4pt; font-weight: 700; color: #475569; }}
  .prio-title {{ font-size: 8.3pt; font-weight: 800; color: #0F172A; line-height: 1.25; margin-bottom: 3px; }}
  .prio-meta {{ font-size: 7.2pt; color: #334155; }}

  /* COMPACT FACULTY BANNER (17-DEPT AGRICULTURE) */
  .compact-fac .fac-hero {{ padding: 9px 12px; margin-bottom: 6px; }}
  .compact-fac .fac-hero h1 {{ font-size: 13.5pt; margin-bottom: 2px; }}
  .compact-fac .fac-hero p {{ font-size: 7.6pt; margin-bottom: 4px; }}
  .compact-fac .prio-grid {{ gap: 5px; margin-bottom: 6px; }}
  .compact-fac .prio-card {{ padding: 4.5px 7px; }}
  .compact-fac .prio-title {{ font-size: 7.8pt; margin-bottom: 1.5px; }}
  .compact-fac .sec-heading {{ font-size: 9.5pt; margin-bottom: 4px; }}
  table.compact-tbl th {{ padding: 3px 5px; }}
  table.compact-tbl td {{ padding: 2.3px 5px; line-height: 1.24; }}

  /* INDIVIDUAL 1-PAGE PROJECT CARD */
  .project-page {{
    page-break-before: always;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .proj-banner {{
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 8px 11px;
  }}
  .proj-top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    margin-bottom: 3px;
  }}
  .proj-badges-left {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
  .proj-code-pill {{
    color: #FFFFFF;
    font-size: 7.4pt;
    font-weight: 800;
    padding: 1.5px 7px;
    border-radius: 4px;
  }}
  .fac-crumb {{ font-size: 7.5pt; font-weight: 700; }}
  .prio-badge {{
    background: #FEF3C7;
    border: 1px solid #F59E0B;
    color: #B45309;
    font-size: 7pt;
    font-weight: 800;
    padding: 1.5px 7px;
    border-radius: 99px;
    white-space: nowrap;
  }}
  .dept-badge {{
    background: #FFFFFF;
    border: 1px solid;
    font-size: 7pt;
    font-weight: 700;
    padding: 1.5px 7px;
    border-radius: 99px;
    white-space: nowrap;
  }}
  .proj-banner h2 {{
    font-size: 11.4pt;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.22;
    margin-bottom: 3px;
  }}
  .proj-sub-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }}
  .en-sub {{ font-size: 7.3pt; color: #475569; font-weight: 600; }}
  .kpi-pills {{ display: flex; gap: 5px; }}
  .kp {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    padding: 1px 6px;
    font-size: 7.1pt;
    color: #334155;
  }}
  .kp-cost {{ font-weight: 700; }}

  .two-col-asymm {{
    display: grid;
    grid-template-columns: 0.88fr 1.12fr;
    gap: 7px;
  }}
  .two-col-even {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 7px;
  }}
  .card {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 8px 10px;
    break-inside: avoid;
  }}
  .card-head {{
    font-size: 8.3pt;
    font-weight: 800;
    border-bottom: 1px solid #E2E8F0;
    padding-bottom: 3px;
    margin-bottom: 5px;
  }}
  .card-text {{ font-size: 8.05pt; color: #1E293B; line-height: 1.46; }}
  .res-list {{ padding-left: 13px; font-size: 7.65pt; color: #1E293B; line-height: 1.4; margin-bottom: 5px; }}
  .res-list li {{ margin-bottom: 2px; }}
  .pitch-box {{
    border-left: 3px solid;
    padding: 5px 8px;
    border-radius: 4px;
    font-size: 7.5pt;
    color: #0F172A;
    line-height: 1.4;
  }}

  table.bom-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.7pt;
  }}
  table.bom-table th {{
    background: #F1F5F9;
    color: #334155;
    text-align: left;
    padding: 4px 5.5px;
    border-bottom: 1.2px solid #CBD5E1;
    font-weight: 700;
  }}
  table.bom-table td {{
    padding: 3.8px 5.5px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: top;
  }}
  table.bom-table tr.bom-total td {{
    border-top: 1.4px solid #94A3B8;
    border-bottom: none;
    padding: 4.5px 5.5px;
  }}

  .steps-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px 10px;
  }}
  .step-item {{
    display: flex;
    gap: 6px;
    align-items: flex-start;
    font-size: 7.8pt;
    line-height: 1.42;
    color: #0F172A;
  }}
  .step-num {{
    color: #FFFFFF;
    font-size: 6.9pt;
    font-weight: 800;
    min-width: 15px;
    height: 15px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-top: 1px;
  }}

  .upgrade-box {{
    background: #F5F3FF;
    border: 1px solid #DDD6FE;
    border-left: 4px solid #7C3AED;
    border-radius: 7px;
    padding: 7.5px 9px;
  }}
  .ub-head {{ font-size: 8pt; font-weight: 800; color: #5B21B6; margin-bottom: 3px; }}
  .upgrade-box p {{ font-size: 7.7pt; color: #1E1B4B; line-height: 1.42; }}

  .tip-box {{
    background: #ECFDF5;
    border: 1px solid #A7F3D0;
    border-left: 4px solid #059669;
    border-radius: 7px;
    padding: 7.5px 9px;
  }}
  .tb-head {{ font-size: 8pt; font-weight: 800; color: #065F46; margin-bottom: 3px; }}
  .tip-box p {{ font-size: 7.7pt; color: #064E3B; line-height: 1.42; }}

  .tech-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 4px solid #0284C7;
    border-radius: 7px;
    padding: 7px 10px;
    margin-bottom: 6px;
  }}
  .tech-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px; font-size: 8.5pt; color: #0F172A; }}
  .tech-cost {{ background: #E0F2FE; color: #0369A1; font-size: 7.3pt; font-weight: 800; padding: 1.5px 7px; border-radius: 99px; }}
  .tech-card p {{ font-size: 7.7pt; color: #1E293B; line-height: 1.4; }}
</style>
</head>
<body>

  <!-- COVER PAGE -->
  <section class="cover-page">
    <div class="cover-hero">
      <div class="cover-kicker">বাংলাদেশ কৃষি বিশ্ববিদ্যালয় (BAU) রোবোটিক্স ক্লাব • অফিশিয়াল ব্লুপ্রিন্ট ২০২৬</div>
      <h1>বাকৃবির ৬ অনুষদ ও ৪৬ বিভাগের<br/>সহজ ও দ্রুত রোবোটিক্স প্রজেক্ট গাইড</h1>
      <p>
        প্রতিটি অনুষদে ৪টি ★ ফাস্ট-ট্র্যাক ক্লাব প্রজেক্ট (মোট ২৪টি অগ্রাধিকার) এবং বাকৃবির ৪৬টি বিভাগের প্রতিটির জন্য ১টি করে সহজ-দ্রুত-সাশ্রয়ী মেকানাইজেশন/IoT/AI প্রজেক্ট।
        যন্ত্রাংশের আসল ২০২৬ বাজারদর, কোন রিসার্চারের কাছে যাবেন, বানানোর ধাপ ও আল্ট্রা-আপডেটেড টেকনিক—সবকিছু সহজ বাংলায়!
      </p>
    </div>

    <div class="cover-body">
      <div>
        <div class="kpi-row">
          <div class="kpi-box">
            <div class="kpi-val">{to_bn_num(len(ALL_FACULTIES))} অনুষদ</div>
            <div class="kpi-lbl">বাকৃবির সব অফিশিয়াল অনুষদ</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-val">{to_bn_num(total_depts)}টি বিভাগ</div>
            <div class="kpi-lbl">প্রতি বিভাগে ১টি পূর্ণাঙ্গ প্রজেক্ট</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-val">★ {to_bn_num(total_prio)}টি পিক</div>
            <div class="kpi-lbl">প্রতি অনুষদে ৪টি ফাস্ট-ট্র্যাক</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-val">৳{to_bn_num(min_b)} – ৳{to_bn_num(max_b)}</div>
            <div class="kpi-lbl">বাস্তব ২০২৬ বাজারদরে বাজেট</div>
          </div>
        </div>

        <div class="sec-heading">একনজরে ৬টি অনুষদ ও সেমিস্টার-১ ফাস্ট-ট্র্যাক ক্লাব বাজেট</div>
        <table class="clean-tbl">
          <thead>
            <tr>
              <th>অনুষদের নাম (Faculty)</th>
              <th class="num">মোট বিভাগ</th>
              <th class="num">ক্লাব পিক</th>
              <th class="num">প্রজেক্ট বাজেট সীমা</th>
              <th class="num">৪★ পিকের মোট খরচ</th>
            </tr>
          </thead>
          <tbody>
            {''.join(cov_fac_rows)}
            <tr style="background:#ECFDF5;color:#065F46;font-weight:800;">
              <td><strong>সর্বমোট (৬ অনুষদ × ৪টি ফাস্ট-ট্র্যাক = ২৪টি ক্লাব প্রজেক্ট)</strong></td>
              <td class="num"><strong>{to_bn_num(total_depts)}টি</strong></td>
              <td class="num"><strong>★ {to_bn_num(total_prio)}টি</strong></td>
              <td class="num"><strong>২–৫ দিনে তৈরি</strong></td>
              <td class="num"><strong>৳{to_bn_num(prio_total_cost)}</strong></td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="callout-amber">
        <strong>কেন এই হাইব্রিড মডেলটি ক্লাবের জন্য সেরা?</strong> ক্লাব শুরুতে প্রতি অনুষদের <strong>★ চিহ্নিত ৪টি সহজ ও দ্রুত প্রজেক্ট</strong> (মোট ২৪টি) মাত্র ~৳{to_bn_num(prio_total_cost)} বাজেটেই সেমিস্টার-১ এ নামাতে পারবে (যা একাই UIHP BAU-এর ৳১.৫ লাখ স্টুডেন্ট গ্রান্টের মধ্যে!)। আবার বাকৃবির ৪৬টি বিভাগের যেকোনো শিক্ষার্থী ক্লাবে এলে নিজের বিভাগের নির্দিষ্ট ১টি প্রজেক্ট, গবেষক ও ল্যাব গাইড সরাসরি পেয়ে যাবে। প্রতিটি দাম ২০২৬ সালে TechShopBD ও RoboticsBD-র ওয়েবসাইট ও ঢাকার নবাবপুর-পাটুয়াটুলি বাজারদরে যাচাইকৃত।
      </div>
    </div>
  </section>

  <!-- PAGE 2: ECOSYSTEM & BUDGET ANALYTICS -->
  <section class="page-break">
    <div class="sec-heading">বাকৃবি ক্যাম্পাস ইনোভেশন ইকোসিস্টেম ও বাজেট বিশ্লেষণ</div>
    <p style="font-size:8pt;color:#475569;margin-bottom:7px;">
      বাকৃবি রোবোটিক্স ক্লাবের সবচেয়ে বড় সুবিধা হলো—ক্যাম্পাসের ভেতরেই বিশ্বমানের ফ্যাব্রিকেশন, গবেষণাগার, টেস্ট ফার্ম এবং স্টুডেন্ট ফান্ডিং হাব রয়েছে:
    </p>
    <div class="mini-grid">{''.join(eco_cards)}</div>
    {build_faculty_budget_svg()}
    <div class="callout-amber" style="margin-top:8px;">
      <strong>গবেষকদের কাছে যাওয়ার গোল্ডেন সূত্র:</strong> সরাসরি 'টাকা চাই' বা 'গাইড হন' না বলে আগে প্রোটোটাইপের ১টি কাজ-করা ভিডিও বা ব্রেডবোর্ড ডেমো নিয়ে যান এবং বলুন: <em>"স্যার, আপনার গবেষণার কাজে সাহায্য করতে আমরা এই লো-কস্ট সেন্সরটি বানিয়েছি—আপনার ল্যাবের আসল মিটারের সাথে রিডিং মিলিয়ে ভ্যালিডেট করতে চাই।"</em> এতে শিক্ষকেরা নিজেরাই ক্লাবের উপদেষ্টা ও ফান্ডিংয়ে সাহায্য করবেন!
    </div>

    <div class="sec-heading" style="margin-top:9px;">প্রতিটি প্রজেক্ট টিমের গঠন-কাঠামো (৪ জন শিক্ষার্থীর আদর্শ ক্রস-ফ্যাকাল্টি দল)</div>
    <table class="clean-tbl" style="font-size:7.6pt;">
      <thead>
        <tr>
          <th style="width:155px;">দলের সদস্যের ভূমিকা</th>
          <th style="width:165px;">কোন অনুষদ থেকে নেবেন</th>
          <th>দায়িত্ব</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><strong>১. ডোমেইন ও সমস্যা বিশেষজ্ঞ</strong></td><td>লক্ষ্য অনুষদ (যেমন ভেট / কৃষি / মৎস্য)</td><td>বাস্তব সমস্যা বোঝা, ল্যাবে ক্যালিব্রেশন ও ডিপার্টমেন্টাল প্রফেসরের সাথে যোগাযোগ।</td></tr>
        <tr><td><strong>২. সার্কিট ও কোডিং লিড</strong></td><td>কৃষি প্রকৌশল (FPM / CSM)</td><td>ESP32/Arduino ওয়্যারিং, সেন্সর রিডিং, Edge Impulse ও ওয়েব ড্যাশবোর্ড কোড।</td></tr>
        <tr><td><strong>৩. ফ্যাব্রিকেশন ও মেকানিক্যাল</strong></td><td>কৃষি প্রকৌশল / Fab Lab মেম্বার</td><td>Fab Lab BAU-তে ৩ডি প্রিন্টিং (PETG/TPU), লেজার কাটিং ও ওয়াটারপ্রুফ বক্স তৈরি।</td></tr>
        <tr><td><strong>৪. ডকুমেন্টেশন, বাজেট ও পিচ</strong></td><td>কৃষি অর্থনীতি / ভাষা / যেকোনো অনুষদ</td><td>খরচের হিসাব, বাংলা ইউজার ম্যানুয়াল, ১ মিনিটের ডেমো ভিডিও ও UIHP/iDEA গ্রান্ট পিচ।</td></tr>
      </tbody>
    </table>
  </section>

  <!-- PAGES 3-4: MASTER 46-DEPT MATRIX -->
  <section class="page-break">
    <div class="sec-heading">মাস্টার প্রজেক্ট ইনডেক্স (অংশ ১/২): কৃষি ও ভেটেরিনারি সায়েন্স (১–২৫)</div>
    <p style="font-size:7.8pt;color:#475569;margin-bottom:6px;">সরাসরি পিডিএফ বুকমার্ক থেকে আপনার পছন্দের অনুষদ ও বিভাগের পূর্ণাঙ্গ ১-পৃষ্ঠার ব্লুপ্রিন্টে চলে যান।</p>
    <table class="clean-tbl" style="font-size:7.2pt;">
      <thead>
        <tr>
          <th style="width:44px;">কোড</th>
          <th style="width:125px;">বিভাগ</th>
          <th>প্রস্তাবিত সহজ প্রজেক্ট</th>
          <th style="width:58px;">ধরন</th>
          <th style="width:48px;">সময়</th>
          <th class="num" style="width:55px;">বাজেট</th>
        </tr>
      </thead>
      <tbody>{''.join(matrix_rows_1)}</tbody>
    </table>
  </section>

  <section class="page-break">
    <div class="sec-heading">মাস্টার প্রজেক্ট ইনডেক্স (অংশ ২/২): পশুপালন, অর্থনীতি, প্রকৌশল ও মাৎস্যবিজ্ঞান (২৬–৪৬)</div>
    <table class="clean-tbl" style="font-size:7.2pt;">
      <thead>
        <tr>
          <th style="width:44px;">কোড</th>
          <th style="width:125px;">বিভাগ</th>
          <th>প্রস্তাবিত সহজ প্রজেক্ট</th>
          <th style="width:58px;">ধরন</th>
          <th style="width:48px;">সময়</th>
          <th class="num" style="width:55px;">বাজেট</th>
        </tr>
      </thead>
      <tbody>{''.join(matrix_rows_2)}</tbody>
    </table>

    <div class="sec-heading" style="margin-top:8px;">ক্লাবের এককালীন বেসিক টুলকিট ও শেয়ার্ড রেফারেন্স সেট (মোট ~৳{to_bn_num(toolkit_total)})</div>
    <table class="clean-tbl" style="font-size:7.3pt;">
      <thead>
        <tr>
          <th style="width:165px;">টুলকিট ক্যাটাগরি</th>
          <th>প্রয়োজনীয় যন্ত্রপাতি (৪–৫টি টিম শেয়ার করে ব্যবহার করবে)</th>
          <th class="num" style="width:65px;">আনুমানিক দাম</th>
        </tr>
      </thead>
      <tbody>{toolkit_rows}</tbody>
    </table>
  </section>

  <!-- PAGE 5: VERIFIED BD HARDWARE BUYING GUIDE -->
  <section class="page-break">
    <div class="sec-heading">ময়মনসিংহ (BAU) থেকে পার্টস কেনার ২০২৬ মাস্টার ডিরেক্টরি</div>
    <p style="font-size:8pt;color:#475569;margin-bottom:7px;">
      সব পার্টস ময়মনসিংহে খুচরা পাওয়া যায় না, তবে ঢাকার TechShopBD ও RoboticsBD সুন্দরবন/SA পরিবহনে ৩–৫ দিনে BAU ক্যাম্পাসে কুরিয়ার করে। একসাথে ৫–১০টি প্রজেক্টের পার্টস অর্ডার করলে কুরিয়ার ও বাল্ক খরচ অনেক কমে।
    </p>
    <table class="clean-tbl">
      <thead>
        <tr>
          <th style="width:175px;">মার্কেট / অনলাইন শপ</th>
          <th>কী কী পার্টস ও ২০২৬ বাজারদর</th>
          <th style="width:145px;">কেন সেরা?</th>
        </tr>
      </thead>
      <tbody>{mkt_rows}</tbody>
    </table>

    <div class="sec-heading" style="margin-top:9px;">২০২৬ সালের প্রধান কোর পার্টসগুলোর যাচাইকৃত একক দাম (রেফারেন্স লিস্ট)</div>
    <div class="mini-grid">
      <div class="mini-card">
        <div class="mini-card-title">ব্রেইন ও ক্যামেরা বোর্ড (RoboticsBD / TechShopBD)</div>
        <p>• ESP32 NodeMCU (30P): ~৳৪৮০<br/>• ESP32-S3 DevKitC N16R8: ~৳৯৪০ (TechShopBD)<br/>• MINI ESP32-S3 AI Voice Board: ~৳১,৩৫০<br/>• ESP32-CAM (শিল্ডসহ): ~৳১,১৪০–১,৩৭০<br/>• Arduino Nano (CH340): ~৳৩৯৫–৪৮০ | Pi Zero 2W: ~৳৪,৫১৫</p>
      </div>
      <div class="mini-card">
        <div class="mini-card-title">জনপ্রিয় সেন্সর ও অ্যাকচুয়েটর (RoboticsBD / TechShopBD)</div>
        <p>• Capacitive Soil Moisture: ~৳১৯৫ | DHT11: ~৳১২৫ | DHT22: ~৳১৬০<br/>• DS18B20: ~৳১৫০ | MQ-135: ~৳১৭৫ | MPU6050: ~৳৩২০–৩৭২<br/>• Load Cell + HX711: ~৳৫১০ | RC522 RFID: ~৳১৯০ | TCS34725: ~৳৩৯০<br/>• VL53L0X ToF: ~৳৪৫০ | NEO-6M GPS: ~৳৪৮০ | JSN-SR04T: ~৳৮৫০<br/>• LoRa SX1278: ~৳৯২০–৯৫০ | SIM800L: ~৳৪৯০ | pH Kit: ~৳১,৫৫০–২,১৫০</p>
      </div>
    </div>
  </section>

  <!-- ALL 6 FACULTIES & 46 PROJECTS -->
  {''.join(faculties_html)}

  <!-- FINAL 2 PAGES: 2026 ULTRA-UPDATED TECH STACK + 90-DAY ACTION PLAN -->
  <section class="page-break" id="sec-2026-tech">
    <div class="sec-heading">প্রতিটি প্রজেক্টকে ২০২৬-এর 'আল্ট্রা-আপডেটেড' করার ৫টি আধুনিক টেকনিক</div>
    <p style="font-size:8pt;color:#475569;margin-bottom:7px;">
      সাধারণ Arduino-Blink প্রজেক্ট বানিয়ে প্রতিযোগিতায় জেতা যায় না। ক্লাবের প্রতিটি প্রজেক্টে নিচের আধুনিক আর্কিটেকচার যোগ করলে জাতীয় ও আন্তর্জাতিক পর্যায়ে আলাদা হয়ে উঠবে:
    </p>
    {build_tech_flow_svg()}
    {tech_cards}

    <div class="sec-heading" style="margin-top:8px;">কোন প্রজেক্টে কোন মাইক্রোকন্ট্রোলার বোর্ড নেবেন? (দ্রুত বাছাই চার্ট)</div>
    <table class="clean-tbl" style="font-size:7.5pt;">
      <thead>
        <tr>
          <th style="width:145px;">বোর্ড ও ২০২৬ দাম</th>
          <th style="width:155px;">কখন ব্যবহার করবেন</th>
          <th>ক্লাবের জন্য পরামর্শ</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><strong>Arduino Nano (~৳৩৯৫–৪৮০)</strong></td><td>সাধারণ তাপ, সার্ভো, বাটন, রিলে, স্টুডেন্ট প্র্যাকটিস</td><td>সস্তা ও সহজ; Wi-Fi না লাগলে ১ দিনে শুরু করার সেরা বোর্ড।</td></tr>
        <tr><td><strong>ESP32 NodeMCU (~৳৪৮০)</strong></td><td>Wi-Fi, ESP-NOW, Bluetooth ও ক্লাউড লগিং</td><td>৯০% ক্লাব প্রজেক্টের জন্য সেরা ভ্যালু—ব্যাটারিতেও Deep Sleep চলে।</td></tr>
        <tr><td><strong>ESP32-S3 N16R8 (~৳৯৪০–১,৩৫০)</strong></td><td>অফলাইন AI (পাতা/চাল/বাংলা ভয়েস কমান্ড)</td><td>২০২৬-এর আসল গেম-চেঞ্জার; Edge Impulse-এ সরাসরি TinyML চালায়।</td></tr>
        <tr><td><strong>ESP32-CAM (~৳১,১৪০–১,৩৭০)</strong></td><td>বীজ-ট্রে, মুরগি, পোকা ও গাছের টাইম-ল্যাপ্স ছবি</td><td>পিসি/মোবাইলের YOLO11n-এ লাইভ ছবি পাঠাতে দারুণ সাশ্রয়ী।</td></tr>
      </tbody>
    </table>
  </section>

  <section class="page-break" id="sec-roadmap">
    <div class="sec-heading">BAU রোবোটিক্স ক্লাব: ৯০-দিনের সেমিস্টার-১ অ্যাকশন প্ল্যান</div>
    <table class="clean-tbl" style="font-size:7.8pt;">
      <thead>
        <tr>
          <th>সময়সীমা ও ধাপ</th>
          <th>ক্লাবের করণীয় ও টার্গেট</th>
        </tr>
      </thead>
      <tbody>{roadmap_rows}</tbody>
    </table>

    <div class="sec-heading" style="margin-top:9px;">বাকৃবি ক্যাম্পাস ও জাতীয় পর্যায়ে ফান্ডিং পাওয়ার ৫টি সেরা পথ</div>
    <table class="clean-tbl" style="font-size:7.8pt;">
      <thead>
        <tr>
          <th>ফান্ডিং উৎস / প্রোগ্রাম</th>
          <th>ফান্ড/সুবিধা</th>
          <th>কীভাবে পাবেন?</th>
        </tr>
      </thead>
      <tbody>{funding_rows}</tbody>
    </table>

    <div class="callout-amber" style="margin-top:7px;">
      <strong>সফলতার মূলমন্ত্র (KISS Formula — Keep It Simple &amp; Ship):</strong> প্রথমে জটিল ড্রোন বা বড় রোবট না ধরে প্রথম ২ সপ্তাহেই <strong>V-05 (৳১,৪৫০ বা ফোন-মোড ৳৫৭০ মাইক্রোস্কোপ)</strong>, <strong>AG-01 (AWD সেচ)</strong>, <strong>V-08 (সিমেন ওয়ার্মার)</strong> বা <strong>FI-04 (মাছ ফ্রেশনেস স্ক্যানার)</strong>-এর মতো ২-দিনের সহজ প্রজেক্ট দিয়ে যাত্রা শুরু করুন। কাজ-করা প্রোটোটাইপ হাতে থাকলে ক্লাবের মেম্বার, প্রফেসর ও গ্রান্ট—সবকিছুই দ্রুত চলে আসবে!
    </div>
  </section>

</body>
</html>"""


def render_pdf():
    t0 = time.time()
    full_html = build_html()
    TMP_PDF.parent.mkdir(parents=True, exist_ok=True)

    # Split Cover vs Body cleanly so Page 1 has ZERO header/footer overlap,
    # while Body starts on Page 2 (via a 1-page dummy spacer removed during merge)
    # preserving exact `পৃষ্ঠা ২ / N` .. `পৃষ্ঠা N / N` HarfBuzz numbering!
    cover_split = full_html.split("<!-- PAGE 2: ECOSYSTEM & BUDGET ANALYTICS -->")
    head_part = cover_split[0].split("<body>")[0] + "<body>"
    cover_section = cover_split[0].split("<body>")[1]
    body_sections = "<!-- PAGE 2: ECOSYSTEM & BUDGET ANALYTICS -->" + cover_split[1]

    cover_html = head_part + cover_section + "\n</body>\n</html>"
    body_html = head_part + '<div style="height:10mm;">&nbsp;</div>\n' + body_sections

    cover_html_path = TMP_PDF.with_name("_cover_tmp.html")
    body_html_path = TMP_PDF.with_name("_body_tmp.html")
    cover_pdf_path = TMP_PDF.with_name("_cover_tmp.pdf")
    body_pdf_path = TMP_PDF.with_name("_body_tmp.pdf")
    cover_html_path.write_text(cover_html, encoding="utf-8")
    body_html_path.write_text(body_html, encoding="utf-8")

    print("1. Rendering Cover (clean, no header) + Body (with Bangla headers/footers) via Playwright...")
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
        page.goto(cover_html_path.as_uri(), wait_until="load")
        page.pdf(
            path=str(cover_pdf_path),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=False,
        )

        page.goto(body_html_path.as_uri(), wait_until="load")
        hdr_tpl = (
            "<div style='width:100%;font-family:\"Nirmala UI\",Arial,sans-serif;font-size:6.8pt;"
            "color:#059669;font-weight:700;padding:0 11mm;border-bottom:0.5pt solid #CBD5E1;"
            "padding-bottom:2px;display:flex;justify-content:space-between;'>"
            "<span>BAU Robotics Club — ৬ অনুষদ ও ৪৬ বিভাগের রোবোটিক্স ব্লুপ্রিন্ট ২০২৬</span>"
            "<span style='color:#64748B;font-weight:600;'>সহজ বাংলা গাইড</span>"
            "</div>"
        )
        ftr_tpl = (
            "<div style='width:100%;font-family:\"Nirmala UI\",Arial,sans-serif;font-size:6.8pt;"
            "color:#64748B;padding:0 11mm;border-top:0.5pt solid #CBD5E1;padding-top:2px;"
            "display:flex;justify-content:space-between;'>"
            "<span>যন্ত্রাংশ (২০২৬ বাজারদর) • গবেষক তালিকা • ধাপে ধাপে তৈরি • ২০২৬ আপগ্রেড</span>"
            "<span style='color:#0F172A;font-weight:700;'>পৃষ্ঠা <span class='pageNumber'></span> / <span class='totalPages'></span></span>"
            "</div>"
        )
        page.pdf(
            path=str(body_pdf_path),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=True,
            header_template=hdr_tpl,
            footer_template=ftr_tpl,
        )
        browser.close()

    cover_html_path.unlink(missing_ok=True)
    body_html_path.unlink(missing_ok=True)

    print("2. Merging Cover + Body, building exact Bengali PDF Bookmarks & verifying 1-page fit...")
    cov_doc = fitz.open(str(cover_pdf_path))
    doc = fitz.open(str(body_pdf_path))
    # Replace dummy page 0 in body doc with crisp Cover page 0
    doc.delete_page(0)
    doc.insert_pdf(cov_doc, from_page=0, to_page=0, start_at=0)
    cov_doc.close()
    cover_pdf_path.unlink(missing_ok=True)
    total_pages = len(doc)

    # Locate exact start pages for every section, faculty, and project (whitespace-normalized)
    targets = {}
    for pno in range(total_pages):
        raw_txt = doc[pno].get_text("text")
        norm_txt = " ".join(raw_txt.split())
        if "বাকৃবি ক্যাম্পাস ইনোভেশন ইকোসিস্টেম" in norm_txt and "ecosystem" not in targets:
            targets["ecosystem"] = pno + 1
        if "মাস্টার প্রজেক্ট ইনডেক্স (অংশ ১/২)" in norm_txt and "matrix1" not in targets:
            targets["matrix1"] = pno + 1
        if "ময়মনসিংহ (BAU) থেকে পার্টস কেনার ২০২৬ মাস্টার ডিরেক্টরি" in norm_txt and "markets" not in targets:
            targets["markets"] = pno + 1
        if "প্রতিটি প্রজেক্টকে ২০২৬-এর 'আল্ট্রা-আপডেটেড' করার" in norm_txt and "tech2026" not in targets:
            targets["tech2026"] = pno + 1
        if "BAU রোবোটিক্স ক্লাব: ৯০-দিনের" in norm_txt and "roadmap" not in targets:
            targets["roadmap"] = pno + 1

        for f in ALL_FACULTIES:
            fkey = f"fac_{f['id']}"
            marker = f"অনুষদ {to_bn_num(f['num'])} / ৬"
            if marker in norm_txt and fkey not in targets:
                targets[fkey] = pno + 1
            for pr in f["projects"]:
                pkey = f"proj_{pr['code']}"
                if "১. যন্ত্রটি কী কাজ করবে ও কেন দরকার?" in norm_txt and pr["code"] in norm_txt and pr["dept_en"] in norm_txt and pkey not in targets:
                    targets[pkey] = pno + 1

    # Check if any project or faculty banner spilled onto 2 pages!
    all_proj_pages = [(pr["code"], targets.get(f"proj_{pr['code']}")) for f in ALL_FACULTIES for pr in f["projects"]]
    spilled = []
    for i, (code, pg) in enumerate(all_proj_pages):
        if pg is None:
            spilled.append((code, "NOT_FOUND"))
            continue
        next_pg = all_proj_pages[i + 1][1] if i + 1 < len(all_proj_pages) else targets.get("tech2026")
        if next_pg:
            is_last_in_fac = any(f["projects"][-1]["code"] == code for f in ALL_FACULTIES)
            expected_diff = 2 if is_last_in_fac else 1
            if next_pg - pg > expected_diff:
                spilled.append((code, f"pg={pg}, next_pg={next_pg} (diff={next_pg - pg}, expected={expected_diff})"))

    print(f"   Project page-fit check: {len(all_proj_pages)} projects mapped, spills={spilled}")

    toc = [
        [1, "কভার পেজ ও অনুষদ সারসংক্ষেপ", 1],
    ]
    if "ecosystem" in targets:
        toc.append([1, "BAU ইনোভেশন ইকোসিস্টেম ও বাজেট গ্রাফ", targets["ecosystem"]])
    if "matrix1" in targets:
        toc.append([1, "৪৬টি বিভাগের মাস্টার প্রজেক্ট তালিকা", targets["matrix1"]])
    if "markets" in targets:
        toc.append([1, "২০২৬ পার্টস মার্কেট ও দাম ডিরেক্টরি", targets["markets"]])

    for f in ALL_FACULTIES:
        fpg = targets.get(f"fac_{f['id']}", 1)
        toc.append([1, f"অনুষদ {to_bn_num(f['num'])}: {f['name_bn']}", fpg])
        for pr in f["projects"]:
            ppg = targets.get(f"proj_{pr['code']}", fpg)
            star = "★ " if pr["priority"] else ""
            toc.append([2, f"{star}{pr['code']}: {pr['dept_bn']} — {pr['title']}", ppg])

    if "tech2026" in targets:
        toc.append([1, "২০২৬ আল্ট্রা-আপডেটেড টেকনিক", targets["tech2026"]])
    if "roadmap" in targets:
        toc.append([1, "৯০-দিনের ক্লাব প্ল্যান ও ফান্ডিং রোডম্যাপ", targets["roadmap"]])

    doc.set_toc(toc)
    doc.subset_fonts()
    doc.save(str(PDF_OUT), garbage=4, deflate=True)
    doc.close()
    body_pdf_path.unlink(missing_ok=True)
    TMP_PDF.unlink(missing_ok=True)

    size_mb = PDF_OUT.stat().st_size / (1024 * 1024)
    print(f"[SUCCESS] Built {PDF_OUT} ({total_pages} pages, {size_mb:.2f} MB) in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    render_pdf()
