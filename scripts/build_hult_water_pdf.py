"""
scripts/build_hult_water_pdf.py
=================================
Generates the flagship magazine-grade Bangla PDF:
  `Hult_Prize_Life_Below_Water_20_Tech_Ideas_Bangla_2026.pdf`

Features:
  - Modern Bangla font: Hind Siliguri (400/500/600/700)
  - Modern Numeric/English font: Plus Jakarta Sans (variable 400-800)
  - AUTOMATED ENFORCEMENT: 100% of visible numbers in the entire PDF are
    rendered in ENGLISH DIGITS (0-9) and BOLD (`<b class="en-num">...</b>`)!
    Automated verification fails the build if even ONE Bengali digit (০-৯) leaks!
  - 61 crisp 3D PNG renders embedded (1 Cover Hero + 20 projects x 3 shots each:
    Hero 3D, Close-Up Macro, Engineering Exploded CAD View) — with automatic
    missing-image check so nothing ever silently breaks.
  - 20 exact vector SVG wiring/signal/dimension diagrams + 5 Beginner Primer SVGs.
  - 2 rich full pages per project (40 project pages + Cover + Master Index +
    Zero-to-Hero Primer + 30+ Hult Prize Team Names + Pitch Playbook +
    BD Market & Funding + Glossary).
  - Clickable PDF Bookmarks (PyMuPDF) + English-digit bold page numbers.
"""

from __future__ import annotations

import html
import re
import sys
import time
from pathlib import Path

import fitz
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hult_water_data_p1 import PROJECTS_P1
from hult_water_data_p2 import PROJECTS_P2
from hult_water_data_p3 import PROJECTS_P3
from hult_water_data_p4 import PROJECTS_P4
from hult_water_primer_data import (
    BD_CRISIS_ROWS,
    BD_MARKET_DIRECTORY,
    BEGINNER_SENSORS_TABLE,
    FUNDING_PATHWAYS_BD,
    GLOSSARY_TERMS,
    PITCH_SCRIPT_SAMPLE,
    TEAM_NAME_GROUPS,
    TOP_5_PICKS_REASON,
    WATER_BASICS_ANALOGIES,
)
from hult_water_svgs import (
    build_bd_fisheries_chart_svg,
    build_hult_pitch_timeline_svg,
    build_project_wiring_svg,
    build_robotics_body_analogy_svg,
    build_water_safe_ranges_svg,
    build_waterproofing_buoyancy_svg,
)

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "assets" / "hult_water_images"
EMBED_DIR = ROOT / "data" / "exports" / "_embed_imgs"
FONT_DIR = ROOT / "assets" / "fonts"
PDF_OUT = ROOT / "Hult_Prize_Life_Below_Water_20_Tech_Ideas_Bangla_2026.pdf"
TMP_DIR = ROOT / "data" / "exports"

ALL_PROJECTS = PROJECTS_P1 + PROJECTS_P2 + PROJECTS_P3 + PROJECTS_P4

BN_TO_EN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
BN_DIGIT_RE = re.compile(r"[০-৯]")


def clean_num_str(s: str) -> str:
    """Guarantee English digits only."""
    return str(s).translate(BN_TO_EN)


def fmt_bdt(n: int) -> str:
    return f"{int(n):,}"


def esc(s: str) -> str:
    safe = html.escape(clean_num_str(s))
    # Convert inline **bold** and `code` cleanly (so zero raw markdown asterisks/backticks ever show!)
    safe = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", safe)
    safe = re.sub(r"`([^`]+)`", r'<code class="inl-code">\1</code>', safe)
    return safe


# Safe HTML text-node numeric bolding (never modifies tags, attributes, SVG, <style>, or <script>!)
_TAG_SPLIT_RE = re.compile(r"(<[^>]+>)")
_NUM_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_])(\d[\d,]*(?:\.\d+)?)(?![A-Za-z_])|(\d+)")


def wrap_english_bold_numbers(html_str: str) -> str:
    """
    Wraps every visible English digit sequence in `<b class="en-num">...</b>`
    while strictly skipping HTML tags, `<style>`, `<script>`, and `<svg>...</svg>` blocks.
    """
    # Split out <svg>...</svg>, <style>...</style>, <script>...</script> so we never corrupt SVG attributes/layout
    protected_re = re.compile(r"(<svg[\s\S]*?</svg>|<style[\s\S]*?</style>|<script[\s\S]*?</script>)", re.IGNORECASE)
    chunks = protected_re.split(html_str)
    out = []
    for chunk in chunks:
        if chunk.lower().startswith(("<svg", "<style", "<script")):
            # Inside SVG only convert any accidental Bengali digits in text nodes
            out.append(chunk.translate(BN_TO_EN))
            continue
        # Normal HTML chunk: split tags vs text nodes
        parts = _TAG_SPLIT_RE.split(chunk)
        for p in parts:
            if not p or p.startswith("<"):
                out.append(p)
            else:
                txt = p.translate(BN_TO_EN)
                # Avoid double-wrapping inside entities like &amp; or &#123;
                ent_parts = re.split(r"(&[A-Za-z0-9#]+;)", txt)
                new_ent = []
                for ep in ent_parts:
                    if ep.startswith("&") and ep.endswith(";"):
                        new_ent.append(ep)
                    else:
                        new_ent.append(re.sub(r"(\d[\d,]*(?:\.\d+)?)", r'<b class="en-num">\1</b>', ep))
                out.append("".join(new_ent))
    return "".join(out)


def img_uri(filename: str) -> str:
    p = IMG_DIR / filename
    if not p.exists():
        return ""
    EMBED_DIR.mkdir(parents=True, exist_ok=True)
    jpg_p = EMBED_DIR / (p.stem + ".jpg")
    # Re-encode only if source PNG is newer or cached JPG missing (keeps originals intact as PNG!)
    if (not jpg_p.exists()) or (jpg_p.stat().st_mtime < p.stat().st_mtime):
        im = Image.open(p).convert("RGB")
        if im.width > 1200:
            new_h = round(im.height * (1200 / im.width))
            im = im.resize((1200, new_h), Image.Resampling.LANCZOS)
        im.save(jpg_p, "JPEG", quality=88, optimize=True)
    return jpg_p.as_uri()


def avail_badge_class(status: str) -> str:
    st = status.lower()
    if "online" in st:
        return "av-online"
    if "wholesale" in st or "old dhaka" in st:
        return "av-wholesale"
    if "3d" in st or "diy" in st:
        return "av-diy"
    if "import" in st:
        return "av-import"
    return "av-local"


def build_font_css() -> str:
    hs_reg = (FONT_DIR / "HindSiliguri-Regular.ttf").as_uri()
    hs_med = (FONT_DIR / "HindSiliguri-Medium.ttf").as_uri()
    hs_semi = (FONT_DIR / "HindSiliguri-SemiBold.ttf").as_uri()
    hs_bold = (FONT_DIR / "HindSiliguri-Bold.ttf").as_uri()
    pjs = (FONT_DIR / "PlusJakartaSans.ttf").as_uri()
    return f"""
    @font-face {{
      font-family: 'Hind Siliguri';
      src: url('{hs_reg}') format('truetype');
      font-weight: 400;
      font-style: normal;
    }}
    @font-face {{
      font-family: 'Hind Siliguri';
      src: url('{hs_med}') format('truetype');
      font-weight: 500;
      font-style: normal;
    }}
    @font-face {{
      font-family: 'Hind Siliguri';
      src: url('{hs_semi}') format('truetype');
      font-weight: 600;
      font-style: normal;
    }}
    @font-face {{
      font-family: 'Hind Siliguri';
      src: url('{hs_bold}') format('truetype');
      font-weight: 700;
      font-style: normal;
    }}
    @font-face {{
      font-family: 'Plus Jakarta Sans';
      src: url('{pjs}') format('truetype');
      font-weight: 400 800;
      font-style: normal;
    }}
    """


def build_html(allow_missing_images: bool = False) -> str:
    missing = []
    if not (IMG_DIR / "COVER_hero.png").exists():
        missing.append("COVER_hero.png")
    for pr in ALL_PROJECTS:
        c = pr["code"].replace("-", "")
        for s in ("hero", "closeup", "eng"):
            fn = f"{c}_{s}.png"
            if not (IMG_DIR / fn).exists():
                missing.append(fn)
    if missing and not allow_missing_images:
        raise FileNotFoundError(f"Missing {len(missing)} images: {missing[:10]}")
    if missing:
        print(f"[WARN] Preview mode — {len(missing)} images missing.")

    totals = [sum(row[5] for row in pr["bom"]) for pr in ALL_PROJECTS]
    min_cost, max_cost = min(totals), max(totals)
    avg_cost = round(sum(totals) / len(totals))

    # Master index rows
    idx_rows = []
    for pr in ALL_PROJECTS:
        tot = sum(row[5] for row in pr["bom"])
        idx_rows.append(f"""
        <tr>
          <td><span class="pill-code" style="background:{pr['pillar_color']};">{esc(pr['code'])}</span></td>
          <td>
            <div class="idx-title">{esc(pr['title_bn'])}</div>
            <div class="idx-sub">{esc(pr['title_en'])}</div>
          </td>
          <td><span class="sdg-chip" style="color:{pr['pillar_color']};background:{pr['pillar_bg']};border-color:{pr['pillar_color']}44;">{esc(pr['sdg_target'])}</span></td>
          <td class="c">{esc(pr['difficulty'])}</td>
          <td class="c">{esc(pr['build_time'])}</td>
          <td class="c"><span class="score-chip">{esc(pr['hult_score'])}</span></td>
          <td class="r">{fmt_bdt(tot)} BDT</td>
        </tr>""")

    # Crisis rows
    crisis_rows = "".join(
        f"<tr><td><strong>{esc(r[0])}</strong></td><td>{esc(r[1])}</td><td><span class='ref-codes'>{esc(r[2])}</span></td></tr>"
        for r in BD_CRISIS_ROWS
    )

    # Sensor primer rows
    sensor_rows = "".join(
        f"<tr><td><strong>{esc(s[0])}</strong></td><td><span class='nick-chip'>{esc(s[1])}</span></td><td>{esc(s[2])}</td><td class='r'>{esc(s[3])}</td></tr>"
        for s in BEGINNER_SENSORS_TABLE
    )

    # Water analogies cards
    water_cards = "".join(
        f"<div class='an-card'><div class='an-head'>{esc(w[0])}</div><p>{esc(w[1])}</p></div>"
        for w in WATER_BASICS_ANALOGIES
    )

    # Budget overview SVG bar chart (all 20 projects!)
    bar_rows = []
    max_b = max(totals)
    y = 32
    for i, pr in enumerate(ALL_PROJECTS):
        tot = sum(row[5] for row in pr["bom"])
        bw = max(12, round((tot / max_b) * 335))
        short_en = pr["title_en"].split("(")[0].strip()
        if len(short_en) > 38:
            short_en = short_en[:36].rstrip() + "…"
        bar_rows.append(
            f'<text x="12" y="{y+10.8}" font-size="7.2" font-weight="800" fill="{pr["pillar_color"]}">{pr["code"]}</text>'
            f'<text x="44" y="{y+10.8}" font-size="6.85" font-weight="600" fill="#1E293B">{html.escape(short_en)}</text>'
            f'<rect x="280" y="{y+2}" width="335" height="10" rx="3" fill="#F1F5F9"/>'
            f'<rect x="280" y="{y+2}" width="{bw}" height="10" rx="3" fill="{pr["pillar_color"]}"/>'
            f'<text x="688" y="{y+10.4}" text-anchor="end" font-size="7.2" font-weight="800" fill="#0F172A">{fmt_bdt(tot)} BDT</text>'
        )
        y += 15.8
    budget_svg = (
        f'<svg viewBox="0 0 700 {y+10}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'style="font-family:\'Plus Jakarta Sans\',\'Hind Siliguri\',sans-serif;background:#FFFFFF;border:1px solid #CBD5E1;border-radius:10px;">'
        f'<rect x="0" y="0" width="700" height="24" rx="10" fill="#0B3C5D"/>'
        f'<rect x="0" y="12" width="700" height="12" fill="#0B3C5D"/>'
        f'<text x="14" y="16" font-size="9.5" font-weight="800" fill="#FFFFFF">All 20 Projects — Verified 2026 Bangladesh Prototype Cost Comparison (BDT)</text>'
        + "".join(bar_rows) + "</svg>"
    )

    # Team name groups HTML
    team_html_blocks = []
    team_idx = 1
    for gname, gcol, names in TEAM_NAME_GROUPS:
        cards = []
        for en, bn_pron, fit, tag in names:
            cards.append(f"""
            <div class="team-card" style="border-top:3.5px solid {gcol};">
              <div class="team-top">
                <span class="team-no" style="background:{gcol};">#{team_idx}</span>
                <span class="team-fit">{esc(fit)}</span>
              </div>
              <div class="team-en">{esc(en)}</div>
              <div class="team-bn">{esc(bn_pron)}</div>
              <div class="team-tag">"{esc(tag)}"</div>
            </div>""")
            team_idx += 1
        team_html_blocks.append(f"""
        <div class="team-group">
          <div class="team-group-head" style="color:{gcol};border-left:4px solid {gcol};">{esc(gname)}</div>
          <div class="team-grid">{''.join(cards)}</div>
        </div>""")

    top5_html = "".join(
        f"<div class='top5-item'><div class='top5-name'>{esc(t[0])}</div><p>{esc(t[1])}</p></div>"
        for t in TOP_5_PICKS_REASON
    )

    # Market, Funding, Pitch, Glossary
    market_rows = "".join(
        f"<tr><td><strong>{esc(m[0])}</strong></td><td>{esc(m[1])}</td><td>{esc(m[2])}</td></tr>"
        for m in BD_MARKET_DIRECTORY
    )
    funding_rows = "".join(
        f"<tr><td><strong>{esc(f[0])}</strong></td><td><strong style='color:#0B3C5D;'>{esc(f[1])}</strong></td><td>{esc(f[2])}</td></tr>"
        for f in FUNDING_PATHWAYS_BD
    )
    pitch_rows = "".join(
        f"<tr><td class='c'><span class='time-chip'>{esc(p[0])}</span></td><td><strong>{esc(p[1])}</strong></td><td>{esc(p[2])}</td></tr>"
        for p in PITCH_SCRIPT_SAMPLE
    )
    gloss_cards = "".join(
        f"<div class='gloss-card'><div class='gloss-term'>{esc(g[0])}</div><p>{esc(g[1])}</p></div>"
        for g in GLOSSARY_TERMS
    )

    # 20 Projects — 2 FULL Magazine Pages EACH!
    proj_sections = []
    for p_num, pr in enumerate(ALL_PROJECTS, 1):
        code_clean = pr["code"].replace("-", "")
        hero_u = img_uri(f"{code_clean}_hero.png")
        close_u = img_uri(f"{code_clean}_closeup.png")
        eng_u = img_uri(f"{code_clean}_eng.png")
        bom_total = sum(r[5] for r in pr["bom"])

        hero_img_tag = f'<img src="{hero_u}" alt="{esc(pr["code"])} Hero" />' if hero_u else '<div class="img-ph">HERO 3D RENDER</div>'
        close_img_tag = f'<img src="{close_u}" alt="{esc(pr["code"])} Close-Up" />' if close_u else '<div class="img-ph">CLOSE-UP RENDER</div>'
        eng_img_tag = f'<img src="{eng_u}" alt="{esc(pr["code"])} Engineering" />' if eng_u else '<div class="img-ph">ENGINEERING CAD</div>'

        how_li = "".join(f"<li>{esc(h)}</li>" for h in pr["how_it_works"])
        build_html = "".join(
            f'<div class="b-step"><span class="b-no" style="background:{pr["pillar_color"]};">{si}</span><span>{esc(st)}</span></div>'
            for si, st in enumerate(pr["build_steps"], 1)
        )
        bom_rows = []
        for ri, (part, qty, where, avail, unit_p, tot_p) in enumerate(pr["bom"], 1):
            cls = avail_badge_class(avail)
            bom_rows.append(f"""
            <tr>
              <td class="c">{ri}</td>
              <td><strong>{esc(part)}</strong></td>
              <td class="c">{esc(qty)}</td>
              <td>{esc(where)}</td>
              <td class="c"><span class="av-badge {cls}">{esc(avail)}</span></td>
              <td class="r">{fmt_bdt(unit_p)}</td>
              <td class="r"><strong>{fmt_bdt(tot_p)}</strong></td>
            </tr>""")

        wiring_svg = build_project_wiring_svg(pr["diagram"])
        econ = pr["economics"]

        proj_sections.append(f"""
        <!-- ============ {pr['code']} PAGE A (CONCEPT & 3D GALLERY) ============ -->
        <section class="proj-page-a" id="proj-{esc(pr['code'])}">
          <div class="proj-hero-bar" style="background:linear-gradient(125deg, #041C2C 0%, {pr['pillar_color']} 100%);">
            <div class="ph-top">
              <div class="ph-left">
                <span class="ph-code">{esc(pr['code'])}</span>
                <span class="ph-pillar">{esc(pr['pillar'])}</span>
                <span class="ph-sdg">{esc(pr['sdg_target'])}</span>
              </div>
              <div class="ph-score">Hult Score: {esc(pr['hult_score'])}</div>
            </div>
            <h2>{esc(pr['title_bn'])}</h2>
            <div class="ph-en">{esc(pr['title_en'])}</div>
            <div class="ph-meta-row">
              <span class="pm-pill">BD Problem: {esc(pr['bd_tag'])}</span>
              <span class="pm-pill">Level: {esc(pr['difficulty'])}</span>
              <span class="pm-pill">Build: {esc(pr['build_time'])}</span>
              <span class="pm-pill">Size: {esc(pr['target_size'])}</span>
              <span class="pm-pill pm-cost">Proto Cost: {fmt_bdt(bom_total)} BDT</span>
            </div>
          </div>

          <!-- 3-SHOT 3D STUDIO GALLERY -->
          <div class="gallery-wrap">
            <div class="gal-hero">
              <span class="gal-tag">SHOT 1 • HERO 3D</span>
              {hero_img_tag}
              <div class="gal-cap">{esc(pr['img_captions'][0])}</div>
            </div>
            <div class="gal-side">
              <div class="gal-sub">
                <span class="gal-tag gal-tag-sub">SHOT 2 • CLOSE-UP</span>
                {close_img_tag}
                <div class="gal-cap">{esc(pr['img_captions'][1])}</div>
              </div>
              <div class="gal-sub">
                <span class="gal-tag gal-tag-eng">SHOT 3 • 3D ENGINEERING</span>
                {eng_img_tag}
                <div class="gal-cap">{esc(pr['img_captions'][2])}</div>
              </div>
            </div>
          </div>

          <!-- BEGINNER-FRIENDLY STORY & EXPLANATION -->
          <div class="card card-accent" style="border-left:4px solid {pr['pillar_color']};background:{pr['pillar_bg']};">
            <div class="c-head" style="color:{pr['pillar_color']};">1. একদম সহজ ভাষায় এটা কী? (কোনো রোবোটিক্স জ্ঞান ছাড়াই বুঝুন!)</div>
            <p class="c-body">{esc(pr['simple_what'])}</p>
            <div class="example-strip">
              <strong>দৈনন্দিন জীবনের সহজ উদাহরণ:</strong> {esc(pr['everyday_example'])}
            </div>
          </div>

          <div class="two-col">
            <div class="card">
              <div class="c-head" style="color:#B91C1C;">2. বাংলাদেশের ঠিক কোন বড় সমস্যা সমাধান করে?</div>
              <p class="c-body">{esc(pr['bd_problem'])}</p>
            </div>
            <div class="card">
              <div class="c-head" style="color:{pr['pillar_color']};">3. এটা কীভাবে কাজ করে? (ধাপে ধাপে সহজ গল্প)</div>
              <ul class="how-list">{how_li}</ul>
            </div>
          </div>

          <div class="card biz-card">
            <div class="c-head" style="color:#047857;">4. Hult Prize বিজনেস মডেল ও $1,000,000 পিচ ইম্প্যাক্ট</div>
            <p class="c-body">{esc(pr['business_model'])}</p>
            <div class="impact-banner">
              <strong>SDG 14 পরিমাপযোগ্য প্রভাব (Impact Metric):</strong> {esc(pr['impact_metrics'])}
            </div>
          </div>
        </section>

        <!-- ============ {pr['code']} PAGE B (ENGINEERING, BOM & BUILD) ============ -->
        <section class="proj-page-b">
          <div class="pb-mini-hdr" style="border-bottom:2.5px solid {pr['pillar_color']};">
            <div><span class="pill-code" style="background:{pr['pillar_color']};">{esc(pr['code'])}</span> <strong>{esc(pr['title_en'])}</strong> — Engineering Blueprint &amp; BD BOM</div>
            <div class="pb-cost-badge" style="color:{pr['pillar_color']};border-color:{pr['pillar_color']};">Total BOM: {fmt_bdt(bom_total)} BDT</div>
          </div>

          <!-- 100% ACCURATE VECTOR WIRING DIAGRAM -->
          <div class="svg-wrap">{wiring_svg}</div>

          <!-- ACCURATE BD BOM TABLE -->
          <div class="card" style="padding:7px 9px;">
            <div class="c-head" style="color:{pr['pillar_color']};margin-bottom:4px;">5. সম্পূর্ণ যন্ত্রাংশের তালিকা, BD-তে প্রাপ্যতা ও 2026 বাজারদর (100% Verified BOM)</div>
            <table class="bom-tbl">
              <thead>
                <tr>
                  <th class="c" style="width:22px;">#</th>
                  <th>যন্ত্রাংশের নাম ও সঠিক মডেল (Exact Part Name)</th>
                  <th class="c" style="width:48px;">Qty</th>
                  <th style="width:128px;">কোথায় পাবেন (BD)</th>
                  <th class="c" style="width:82px;">Availability</th>
                  <th class="r" style="width:52px;">Unit (৳)</th>
                  <th class="r" style="width:58px;">Total (৳)</th>
                </tr>
              </thead>
              <tbody>
                {''.join(bom_rows)}
                <tr class="bom-total-row">
                  <td colspan="6" class="r"><strong>মোট প্রোটোটাইপ আনুমানিক খরচ (Total Prototype Cost in BDT):</strong></td>
                  <td class="r"><strong>{fmt_bdt(bom_total)} ৳</strong></td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- STEP-BY-STEP BUILD GUIDE -->
          <div class="card" style="padding:7px 9px;">
            <div class="c-head" style="color:{pr['pillar_color']};margin-bottom:4px;">6. শূন্য থেকে বানানোর ধাপে ধাপে সহজ গাইড (Beginner Build Roadmap)</div>
            <div class="build-grid">{build_html}</div>
          </div>

          <!-- REAL BD STORY + UNIT ECONOMICS -->
          <div class="two-col-eq">
            <div class="card" style="background:#F0FDF4;border-color:#BBF7D0;padding:7px 9px;">
              <div class="c-head" style="color:#065F46;">7. বাংলাদেশের বাস্তব গল্প (Before vs After Example)</div>
              <p class="c-body" style="font-size:7.6pt;">{esc(pr['story'])}</p>
            </div>
            <div class="card" style="background:#F8FAFC;border-color:#CBD5E1;padding:7px 9px;">
              <div class="c-head" style="color:#0B3C5D;">8. স্টার্টআপ লাভ-ক্ষতির হিসাব (Unit Economics)</div>
              <div class="econ-grid">
                <div><span>Bulk Cost:</span><strong>{esc(econ['bulk_cost'])}</strong></div>
                <div><span>Sell / Plan:</span><strong>{esc(econ['sell_price'])}</strong></div>
                <div><span>Payback:</span><strong>{esc(econ['payback'])}</strong></div>
                <div><span>Margin:</span><strong>{esc(econ['margin'])}</strong></div>
              </div>
            </div>
          </div>

          <!-- 2026 UPGRADE + HONEST LIMITATION -->
          <div class="two-col-eq">
            <div class="callout-cyan">
              <strong>2026 Pro Upgrade Path:</strong> {esc(pr['upgrade_2026'])}
            </div>
            <div class="callout-amber">
              <strong>সততা নোট (Limitations):</strong> {esc(pr['honest_limit'])}
            </div>
          </div>
        </section>""")

    cover_uri = img_uri("COVER_hero.png")
    cover_img_html = f'<img class="cover-art" src="{cover_uri}" alt="Bangladesh Blue Economy Robotics" />' if cover_uri else ""

    raw_html = f"""<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="UTF-8" />
<title>Hult Prize Life Below Water — 20 Tech Ideas Master Blueprint (Bangla 2026)</title>
<style>
  {build_font_css()}

  @page {{
    size: A4 portrait;
    margin: 13mm 10mm 13mm 10mm;
  }}
  @page :first {{
    margin: 0;
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Hind Siliguri', 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    color: #0F172A;
    background: #FFFFFF;
    font-size: 8.2pt;
    line-height: 1.44;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* GUARANTEED BOLD ENGLISH NUMBERS EVERYWHERE */
  b.en-num, .en-num {{
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    font-weight: 800;
    letter-spacing: -0.01em;
    font-variant-numeric: tabular-nums;
  }}

  code.inl-code {{
    font-family: 'Plus Jakarta Sans', monospace;
    font-size: 6.9pt;
    background: #E2E8F0;
    color: #0B3C5D;
    padding: 0.5px 3.5px;
    border-radius: 3px;
    font-weight: 700;
  }}
  .pick-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    margin-top: 8px;
  }}
  .pick-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: 3.5px solid #0891B2;
    border-radius: 8px;
    padding: 8px 11px;
  }}
  .pick-card h4 {{ font-size: 8.6pt; color: #0B3C5D; margin-bottom: 3px; }}
  .pick-card p {{ font-size: 7.5pt; color: #334155; line-height: 1.44; }}
  .page-break {{ page-break-before: always; }}
  .c {{ text-align: center; }}
  .r {{ text-align: right; }}

  /* ================= COVER PAGE ================= */
  .cover-page {{
    width: 210mm;
    height: 296.5mm;
    background: linear-gradient(165deg, #02121E 0%, #072A40 42%, #0B3C5D 100%);
    color: #FFFFFF;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
    page-break-after: always;
  }}
  .cover-top {{
    padding: 15mm 14mm 7mm 14mm;
  }}
  .cover-kicker {{
    display: inline-block;
    background: rgba(20, 184, 166, 0.2);
    border: 1px solid rgba(94, 234, 212, 0.6);
    color: #5EEAD4;
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
    font-size: 8pt;
    font-weight: 700;
    padding: 4px 13px;
    border-radius: 99px;
    margin-bottom: 10px;
    letter-spacing: 0.04em;
  }}
  .cover-title {{
    font-size: 26pt;
    font-weight: 700;
    line-height: 1.18;
    margin-bottom: 6px;
    color: #FFFFFF;
  }}
  .cover-title span {{
    color: #38BDF8;
  }}
  .cover-subtitle {{
    font-size: 10.2pt;
    color: #CBD5E1;
    line-height: 1.5;
    max-width: 175mm;
  }}
  .cover-art-frame {{
    margin: 2mm 14mm 5mm 14mm;
    border-radius: 14px;
    overflow: hidden;
    border: 1.5px solid rgba(56, 189, 248, 0.45);
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.45);
    background: #041C2C;
  }}
  .cover-art {{
    width: 100%;
    height: 102mm;
    object-fit: cover;
    display: block;
  }}
  .cover-kpis {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    padding: 0 14mm;
  }}
  .ckpi {{
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(148, 163, 184, 0.3);
    border-top: 3px solid #2DD4BF;
    border-radius: 10px;
    padding: 10px 11px;
  }}
  .ckpi-val {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 14.5pt;
    font-weight: 800;
    color: #5EEAD4;
    line-height: 1.15;
    white-space: nowrap;
  }}
  .ckpi-val.ckpi-range {{ font-size: 11.4pt; padding-top: 3px; }}
  .ckpi-lbl {{
    font-size: 7.4pt;
    color: #E2E8F0;
    margin-top: 3px;
  }}
  .cover-pillars {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    padding: 6mm 14mm 0 14mm;
  }}
  .cpil {{
    background: rgba(4, 28, 44, 0.72);
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 8px;
    padding: 7px 11px;
    font-size: 7.8pt;
    color: #E0F2FE;
  }}
  .cpil strong {{
    color: #38BDF8;
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
  }}
  .cover-footer {{
    padding: 8mm 14mm 10mm 14mm;
    border-top: 1px solid rgba(148, 163, 184, 0.25);
    display: flex;
    justify-content: space-between;
    font-size: 7.5pt;
    color: #94A3B8;
  }}

  /* ================= SECTION HEADINGS & COMMON ================= */
  .sec-hdr {{
    background: linear-gradient(120deg, #041C2C 0%, #0B3C5D 100%);
    color: #FFFFFF;
    padding: 8px 13px;
    border-radius: 9px;
    margin-bottom: 9px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .sec-hdr h1 {{ font-size: 13pt; font-weight: 700; line-height: 1.25; }}
  .sec-badge {{
    background: #14B8A6;
    color: #041C2C;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 7pt;
    font-weight: 800;
    padding: 3px 9px;
    border-radius: 99px;
    white-space: nowrap;
  }}
  .sub-h {{
    font-size: 9.6pt;
    font-weight: 700;
    color: #0B3C5D;
    border-left: 3.5px solid #0891B2;
    padding-left: 8px;
    margin: 9px 0 5px 0;
  }}
  .lead-p {{
    font-size: 8.1pt;
    color: #334155;
    margin-bottom: 7px;
    line-height: 1.48;
  }}

  /* TABLES */
  table.std-tbl {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.1pt;
    margin-bottom: 6px;
  }}
  table.std-tbl th {{
    background: #0B3C5D;
    color: #FFFFFF;
    padding: 4.5px 6px;
    text-align: left;
    font-weight: 700;
    border: 0.5px solid #0B3C5D;
  }}
  table.std-tbl td {{
    padding: 3.8px 6px;
    border: 0.5px solid #CBD5E1;
    vertical-align: middle;
  }}
  table.std-tbl tr:nth-child(even) td {{ background: #F8FAFC; }}
  .idx-title {{ font-weight: 700; font-size: 7.3pt; color: #0F172A; line-height: 1.22; }}
  .idx-sub {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.2pt; color: #64748B; }}

  .pill-code {{
    display: inline-block;
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 6.7pt;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 5px;
    white-space: nowrap;
  }}
  .sdg-chip {{
    display: inline-block;
    border: 1px solid;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 6.1pt;
    font-weight: 800;
    padding: 1.5px 5px;
    border-radius: 4px;
    white-space: nowrap;
  }}
  .score-chip {{
    display: inline-block;
    background: #ECFDF5;
    color: #065F46;
    border: 1px solid #6EE7B7;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 6.4pt;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 99px;
    white-space: nowrap;
  }}
  .ref-codes {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 6.7pt;
    font-weight: 800;
    color: #0891B2;
  }}
  .nick-chip {{
    display: inline-block;
    background: #E0F2FE;
    color: #075985;
    font-size: 6.8pt;
    font-weight: 700;
    padding: 1.5px 5px;
    border-radius: 4px;
  }}
  .time-chip {{
    display: inline-block;
    background: #0B3C5D;
    color: #5EEAD4;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 6.5pt;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
    white-space: nowrap;
  }}

  /* PRIMER CARDS */
  .an-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 7px;
    margin-bottom: 8px;
  }}
  .an-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 3.5px solid #0D9488;
    border-radius: 7px;
    padding: 6.5px 9px;
  }}
  .an-head {{ font-size: 8.1pt; font-weight: 700; color: #0F766E; margin-bottom: 2px; }}
  .an-card p {{ font-size: 7.4pt; color: #334155; line-height: 1.4; }}

  /* ================= PROJECT PAGE A (MAGAZINE VISUAL) ================= */
  .proj-page-a {{
    page-break-before: always;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }}
  .proj-hero-bar {{
    color: #FFFFFF;
    padding: 10px 13px;
    border-radius: 10px;
  }}
  .ph-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4px;
  }}
  .ph-left {{ display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }}
  .ph-code {{
    background: #FFFFFF;
    color: #041C2C;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 8pt;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 5px;
  }}
  .ph-pillar {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 7.2pt;
    font-weight: 700;
    color: #E0F2FE;
  }}
  .ph-sdg {{
    background: rgba(255,255,255,0.18);
    border: 1px solid rgba(255,255,255,0.4);
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 6.6pt;
    font-weight: 700;
    padding: 1.5px 7px;
    border-radius: 99px;
  }}
  .ph-score {{
    background: #F59E0B;
    color: #041C2C;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 7.2pt;
    font-weight: 800;
    padding: 2.5px 9px;
    border-radius: 99px;
  }}
  .proj-hero-bar h2 {{
    font-size: 13.8pt;
    font-weight: 700;
    line-height: 1.22;
    margin-bottom: 2px;
  }}
  .ph-en {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 7.7pt;
    color: #E2E8F0;
    margin-bottom: 6px;
  }}
  .ph-meta-row {{ display: flex; gap: 5px; flex-wrap: wrap; }}
  .pm-pill {{
    background: rgba(4, 28, 44, 0.45);
    border: 1px solid rgba(255,255,255,0.28);
    color: #FFFFFF;
    font-size: 6.6pt;
    padding: 2px 7px;
    border-radius: 99px;
  }}
  .pm-cost {{
    background: #FFFFFF;
    color: #041C2C;
    font-weight: 700;
    border-color: #FFFFFF;
  }}

  /* 3-SHOT 3D STUDIO GALLERY */
  .gallery-wrap {{
    display: grid;
    grid-template-columns: 1.48fr 1fr;
    gap: 7px;
    height: 98mm;
  }}
  .gal-hero, .gal-sub {{
    position: relative;
    border-radius: 9px;
    overflow: hidden;
    border: 1px solid #CBD5E1;
    background: #0F172A;
    display: flex;
    flex-direction: column;
  }}
  .gal-side {{
    display: grid;
    grid-template-rows: 1fr 1fr;
    gap: 7px;
    height: 98mm;
  }}
  .gal-hero img {{ width: 100%; height: 91mm; object-fit: cover; display: block; }}
  .gal-sub img {{ width: 100%; height: 40.5mm; object-fit: cover; display: block; }}
  .gal-cap {{
    background: #041C2C;
    color: #E2E8F0;
    font-size: 6.35pt;
    padding: 3px 7px;
    line-height: 1.3;
    flex: 1;
    display: block;
    overflow: hidden;
  }}
  .gal-tag {{
    position: absolute;
    top: 6px;
    left: 6px;
    background: rgba(4, 28, 44, 0.85);
    color: #5EEAD4;
    border: 1px solid rgba(94, 234, 212, 0.55);
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 5.9pt;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
    letter-spacing: 0.03em;
  }}
  .gal-tag-sub {{ color: #FDE68A; border-color: rgba(253, 230, 138, 0.55); }}
  .gal-tag-eng {{ color: #BAE6FD; border-color: rgba(186, 230, 253, 0.55); }}
  .img-ph {{
    height: 100%;
    min-height: 36mm;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #94A3B8;
    font-size: 9pt;
    font-weight: 700;
    background: #0B2538;
  }}

  /* CONTENT CARDS */
  .card {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 8px 10px;
  }}
  .c-head {{
    font-size: 8.6pt;
    font-weight: 700;
    margin-bottom: 3.5px;
    line-height: 1.25;
  }}
  .c-body {{
    font-size: 7.9pt;
    color: #1E293B;
    line-height: 1.48;
  }}
  .example-strip {{
    margin-top: 5px;
    background: #FFFFFF;
    border: 1px dashed #0891B2;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 7.6pt;
    color: #0F172A;
  }}
  .two-col {{
    display: grid;
    grid-template-columns: 0.92fr 1.08fr;
    gap: 7px;
  }}
  .two-col-eq {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 7px;
  }}
  .how-list {{
    padding-left: 14px;
    font-size: 7.6pt;
    color: #1E293B;
  }}
  .how-list li {{ margin-bottom: 3px; line-height: 1.4; }}
  .biz-card {{
    background: #F0FDF4;
    border-color: #86EFAC;
  }}
  .impact-banner {{
    margin-top: 5px;
    background: #065F46;
    color: #ECFDF5;
    padding: 4.5px 9px;
    border-radius: 6px;
    font-size: 7.6pt;
  }}

  /* ================= PROJECT PAGE B (ENGINEERING & BOM) ================= */
  .proj-page-b {{
    page-break-before: always;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }}
  .pb-mini-hdr {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 4px;
    font-size: 8.4pt;
    color: #0F172A;
  }}
  .pb-cost-badge {{
    border: 1.5px solid;
    padding: 2px 9px;
    border-radius: 99px;
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
    font-size: 7.6pt;
    font-weight: 800;
    background: #FFFFFF;
  }}
  .svg-wrap {{ line-height: 0; }}

  table.bom-tbl {{
    width: 100%;
    border-collapse: collapse;
    font-size: 6.95pt;
  }}
  table.bom-tbl th {{
    background: #0F172A;
    color: #FFFFFF;
    padding: 4px 5px;
    text-align: left;
    font-weight: 700;
  }}
  table.bom-tbl td {{
    padding: 3.3px 5px;
    border-bottom: 0.5px solid #CBD5E1;
    border-left: 0.5px solid #E2E8F0;
    border-right: 0.5px solid #E2E8F0;
    vertical-align: middle;
  }}
  table.bom-tbl tr:nth-child(even) td {{ background: #F8FAFC; }}
  .bom-total-row td {{
    background: #E0F2FE !important;
    border-top: 1.5px solid #0B3C5D !important;
    color: #041C2C;
    font-size: 7.5pt;
    padding: 4.5px 5px !important;
  }}
  .av-badge {{
    display: inline-block;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 5.9pt;
    font-weight: 800;
    padding: 1.5px 5px;
    border-radius: 99px;
    white-space: nowrap;
  }}
  .av-online {{ background: #DCFCE7; color: #166534; }}
  .av-wholesale {{ background: #FEF3C7; color: #92400E; }}
  .av-diy {{ background: #EDE9FE; color: #5B21B6; }}
  .av-import {{ background: #FEE2E2; color: #991B1B; }}
  .av-local {{ background: #E0F2FE; color: #075985; }}

  .build-grid {{ display: flex; flex-direction: column; gap: 3.5px; }}
  .b-step {{
    display: grid;
    grid-template-columns: 18px 1fr;
    gap: 6px;
    align-items: start;
    font-size: 7.45pt;
    line-height: 1.38;
    color: #1E293B;
  }}
  .b-no {{
    width: 17px;
    height: 17px;
    border-radius: 99px;
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 6.8pt;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 1px;
  }}

  .econ-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4px;
    margin-top: 3px;
  }}
  .econ-grid div {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    padding: 4px 6px;
    font-size: 7.1pt;
  }}
  .econ-grid span {{ display: block; color: #64748B; font-size: 6.2pt; }}
  .econ-grid strong {{ color: #0B3C5D; font-size: 7.4pt; }}

  .callout-cyan {{
    background: #ECFEFF;
    border: 1px solid #67E8F9;
    border-left: 3.5px solid #0891B2;
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 7.25pt;
    color: #0E7490;
    line-height: 1.38;
  }}
  .callout-amber {{
    background: #FFFBEB;
    border: 1px solid #FCD34D;
    border-left: 3.5px solid #D97706;
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 7.25pt;
    color: #78350F;
    line-height: 1.38;
  }}

  /* ================= TEAM NAMES ================= */
  .team-group {{ margin-bottom: 9px; }}
  .team-group-head {{
    font-size: 8.6pt;
    font-weight: 700;
    padding-left: 7px;
    margin-bottom: 5px;
  }}
  .team-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 6px;
  }}
  .team-card {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 6px 8px;
  }}
  .team-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 2px; }}
  .team-no {{
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 6.1pt;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 4px;
  }}
  .team-fit {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 5.9pt;
    color: #64748B;
    font-weight: 700;
  }}
  .team-en {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 10.5pt;
    font-weight: 800;
    color: #041C2C;
    line-height: 1.15;
  }}
  .team-bn {{ font-size: 6.8pt; color: #0891B2; font-weight: 600; margin-bottom: 2px; }}
  .team-tag {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.2pt; color: #475569; font-style: italic; line-height: 1.3; }}

  .top5-grid {{ display: grid; grid-template-columns: 1fr; gap: 5px; margin-top: 5px; }}
  .top5-item {{
    background: #F0F9FF;
    border: 1px solid #BAE6FD;
    border-left: 4px solid #0B3C5D;
    border-radius: 6px;
    padding: 5.5px 9px;
  }}
  .top5-name {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 9pt; font-weight: 800; color: #0B3C5D; }}
  .top5-item p {{ font-size: 7.4pt; color: #334155; }}

  /* GLOSSARY */
  .gloss-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px; }}
  .gloss-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: 2.5px solid #0891B2;
    border-radius: 6px;
    padding: 6px 8px;
  }}
  .gloss-term {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 7.8pt;
    font-weight: 800;
    color: #0B3C5D;
    margin-bottom: 2px;
  }}
  .gloss-card p {{ font-size: 7.3pt; color: #334155; line-height: 1.38; }}
</style>
</head>
<body>

  <!-- ================= PAGE 1: FLAGSHIP COVER ================= -->
  <section class="cover-page">
    <div class="cover-top">
      <div class="cover-kicker">HULT PRIZE 2026 • SDG 14: LIFE BELOW WATER • BANGLADESH MASTER BLUEPRINT</div>
      <div class="cover-title">লাইফ বিলো ওয়াটার: <span>20টি</span> আধুনিক<br/>ফিশারিজ ও আন্ডারওয়াটার টেক প্রজেক্ট</div>
      <div class="cover-subtitle">
        শূন্য থেকে Hult Prize জেতার পূর্ণাঙ্গ সহজ বাংলা গাইড — কোনো রোবোটিক্স বা ফিশারিজ জ্ঞান ছাড়াই বুঝতে পারবেন!
        প্রতিটি প্রজেক্টে 3টি 3D শট (Hero, Close-Up ও Engineering CAD), নির্ভুল ওয়্যারিং ডায়াগ্রাম,
        2026 বাংলাদেশ বাজারদর, প্রাপ্যতা ও 30টি উইনিং টিম নেম!
      </div>
    </div>

    <div class="cover-art-frame">{cover_img_html}</div>

    <div class="cover-kpis">
      <div class="ckpi"><div class="ckpi-val">20</div><div class="ckpi-lbl">সম্পূর্ণ আলাদা টেক প্রজেক্ট (4 Pillar)</div></div>
      <div class="ckpi"><div class="ckpi-val">60+</div><div class="ckpi-lbl">3D PNG শট + 25 Vector CAD</div></div>
      <div class="ckpi"><div class="ckpi-val ckpi-range">{fmt_bdt(min_cost)} – {fmt_bdt(max_cost)}</div><div class="ckpi-lbl">BDT প্রোটোটাইপ বাজেট রেঞ্জ</div></div>
      <div class="ckpi"><div class="ckpi-val">30+</div><div class="ckpi-lbl">Hult Prize টিম নেম ও স্লোগান</div></div>
    </div>

    <div class="cover-pillars">
      <div class="cpil"><strong>Pillar A (W-01 - W-05):</strong> স্মার্ট পুকুর, AcuSense ফিডার, বায়োফ্লক, উপকূলীয় স্লুইস গেট ও তলদেশের গ্যাস স্নিফার</div>
      <div class="cpil"><strong>Pillar B (W-06 - W-10):</strong> আন্ডারওয়াটার ROV, ইকো-সোনার বোট, ঘূর্ণিঝড় SOS বীকন, ডলফিন পিংগার ও জাটকা AI স্ক্যানার</div>
      <div class="cpil"><strong>Pillar C (W-11 - W-15):</strong> প্লাস্টিক স্কিমার বোট, ঘোস্ট-নেট ট্যাগ, মাইক্রোপ্লাস্টিক স্কোপ, সুন্দরবন বুম ও অয়েল স্কিমার</div>
      <div class="cpil"><strong>Pillar D (W-16 - W-20):</strong> মাছ ফ্রেশনেস ই-নোজ, সোলার শুঁটকি ড্রায়ার, কাইটোসান রিঅ্যাক্টর, হ্যাচারি ইনকিউবেটর ও PCM কোল্ড বক্স</div>
    </div>

    <div class="cover-footer">
      <span>Prepared for Hult Prize SDG 14 Season • Bangladesh Verified 2026 Market Edition</span>
      <span>Modern Design • All Numbers Bold &amp; English • Zero-to-Hero Bangla</span>
    </div>
  </section>

  <!-- ================= PAGE 2: MASTER 20-PROJECT INDEX ================= -->
  <section id="sec-index">
    <div class="sec-hdr">
      <h1>মাস্টার ইনডেক্স: 20টি সম্পূর্ণ আলাদা ফিশারিজ ও আন্ডারওয়াটার টেক আইডিয়া</h1>
      <span class="sec-badge">OVERVIEW • 20 PROJECTS</span>
    </div>
    <p class="lead-p">
      প্রতিটি প্রজেক্ট 2টি পূর্ণাঙ্গ পৃষ্ঠায় সাজানো হয়েছে — প্রথম পৃষ্ঠায় 3টি 3D শট (Hero, Close-Up ও Engineering CAD),
      সহজ বাংলা ব্যাখ্যা, উদাহরণ ও Hult Prize বিজনেস মডেল; দ্বিতীয় পৃষ্ঠায় নির্ভুল ওয়্যারিং ডায়াগ্রাম,
      2026 বাংলাদেশ বাজারদরসহ BOM তালিকা, বানানোর ধাপ, বাস্তব গল্প ও সততা নোট! (গড় প্রোটোটাইপ খরচ: {fmt_bdt(avg_cost)} BDT)।
    </p>
    <table class="std-tbl" style="font-size:6.85pt;">
      <thead>
        <tr>
          <th style="width:42px;">Code</th>
          <th>প্রজেক্টের নাম (বাংলা ও English)</th>
          <th style="width:76px;">SDG 14</th>
          <th class="c" style="width:66px;">Difficulty</th>
          <th class="c" style="width:48px;">Time</th>
          <th class="c" style="width:52px;">Hult</th>
          <th class="r" style="width:68px;">Proto Cost</th>
        </tr>
      </thead>
      <tbody>{''.join(idx_rows)}</tbody>
    </table>
  </section>

  <!-- ================= PAGE 3: BUDGET CHART & QUICK-PICK GUIDE ================= -->
  <section class="page-break" id="sec-budget">
    <div class="sec-hdr">
      <h1>বাজেট তুলনা ও দ্রুত বাছাই গাইড: আপনার টিমের জন্য সেরা প্রজেক্ট কোনটি?</h1>
      <span class="sec-badge">BUDGET &amp; PICK GUIDE</span>
    </div>
    <p class="lead-p">
      সবগুলো 20টি প্রজেক্টের 2026 সালের যাচাইকৃত বাংলাদেশি প্রোটোটাইপ বাজেট নিচে এক নজরে তুলনা করা হলো।
      কোনো জটিল যন্ত্র দিয়ে শুরু না করে আপনার টিমের বাজেট, সময় ও দক্ষতা অনুযায়ী নিচের 4টি 'Quick-Pick' গ্রুপ থেকে 1টি বেছে নিন:
    </p>
    {budget_svg}

    <div class="sub-h" style="margin-top:11px;">টিমের অবস্থা অনুযায়ী সেরা প্রজেক্ট বাছাইয়ের 4টি শর্টকাট ফর্মুলা</div>
    <div class="pick-grid">
      <div class="pick-card" style="border-top-color:#059669;">
        <h4>1. কম বাজেট (&lt; 5,000 BDT) — স্টুডেন্ট ফ্রেন্ডলি!</h4>
        <p><strong>W-09</strong> TurtleSafe Pinger (1,420 BDT), <strong>W-16</strong> FreshScan Pro (3,100 BDT), <strong>W-08</strong> SeaSafe SOS Beacon (4,370 BDT), <strong>W-13</strong> MicroPlastic Scope (4,370 BDT), <strong>W-05</strong> PondBottom Gas Sniffer (4,450 BDT), <strong>W-10</strong> JatkaGuard AI (4,780 BDT)।</p>
      </div>
      <div class="pick-card" style="border-top-color:#0891B2;">
        <h4>2. সবচেয়ে দ্রুত তৈরি (মাত্র 2 দিনে MVP রেডি!)</h4>
        <p><strong>W-03</strong> Biofloc Guardian, <strong>W-09</strong> TurtleSafe Net Pinger, <strong>W-16</strong> FreshScan Pro, এবং <strong>W-20</strong> ColdCrate PCM (2-3 দিন) — ক্লাব বা ক্যাম্পাস রাউন্ডের আগে দ্রুত হাতে-কলমে ডেমো দেখাতে সেরা!</p>
      </div>
      <div class="pick-card" style="border-top-color:#D97706;">
        <h4>3. সর্বোচ্চ Hult Score (9.6 – 9.8 / 10 — গ্লোবাল ফাইনাল!)</h4>
        <p><strong>W-13</strong> MicroPlastic Scope (9.8), <strong>W-08</strong> SeaSafe SOS (9.7), <strong>W-18</strong> ChitoVat Chitosan Reactor (9.7), <strong>W-02</strong> AcuSense Feeder (9.6), <strong>W-11</strong> BurigangaSkim (9.6), <strong>W-20</strong> ColdCrate PCM (9.6)।</p>
      </div>
      <div class="pick-card" style="border-top-color:#7C3AED;">
        <h4>4. শক্তিশালী সার্কুলার ইকোনমি ও $1M স্কেলিং গল্প</h4>
        <p><strong>W-18</strong> চিংড়ির খোসা → কাইটোসান ($4.2B মার্কেট!), <strong>W-12</strong> হারানো ঘোস্ট নেট → নাইলন সুতা, <strong>W-11</strong> নদীর প্লাস্টিক → ESG ক্রেডিট, <strong>W-17</strong> বিষমুক্ত শুঁটকি → প্রবাসী রপ্তানি ব্র্যান্ড!</p>
      </div>
    </div>

    <div class="callout-cyan" style="margin-top:9px;">
      <strong>প্রো টিপ (Combo Idea = Unbeatable Pitch!):</strong> একই টিমের জন্য দুটি ছোট প্রজেক্ট জুড়ে 1টি 'Ecosystem' বানাতে পারেন —
      যেমন <strong>W-01 + W-02</strong> ('Smart Pond OS'), <strong>W-08 + W-09 + W-12</strong> ('SafeBay Ocean Pack'), অথবা
      <strong>W-16 + W-17 + W-20</strong> ('Net-to-Plate FreshChain')! এতে Hult Prize জাজদের কাছে <strong>Scaling Roadmap</strong> আরও শক্তিশালী দেখায়!
    </div>
  </section>

  <!-- ================= PAGE 3: HULT PRIZE & BD CRISIS PRIMER ================= -->
  <section class="page-break" id="sec-primer-1">
    <div class="sec-hdr">
      <h1>জিরো-টু-হিরো গাইড (1/3): Hult Prize, SDG 14 ও বাংলাদেশের বাস্তব সংকট</h1>
      <span class="sec-badge">BEGINNER GUIDE</span>
    </div>
    <p class="lead-p">
      <strong>Hult Prize কী?</strong> একে বলা হয় শিক্ষার্থীদের 'নোবেল প্রাইজ'! প্রতি বছর বিশ্বের 100+ দেশের শিক্ষার্থীরা
      সামাজিক সমস্যা সমাধান করে <strong>US$ 1,000,000 (প্রায় 12 কোটি টাকা!)</strong> সীড ফান্ড জেতার জন্য লড়াই করেন।
      মনে রাখবেন—এটি কোনো দান/NGO প্রতিযোগিতা নয়; জাজরা এমন বিজনেস চান যা <strong>সমুদ্র ও মাছ বাঁচিয়ে নিজেও লাভজনক হবে (For-Profit, For-Good)!</strong>
      আর <strong>SDG 14: Life Below Water</strong> মানে হলো—নদী, খাল, পুকুর, সুন্দরবন ও সমুদ্রের পানি এবং জলজ প্রাণী রক্ষা করা।
    </p>

    {build_bd_fisheries_chart_svg()}

    <div class="sub-h">বাংলাদেশের 6টি বড় জলজ সমস্যা — যা আমাদের 20টি প্রজেক্ট সরাসরি সমাধান করে!</div>
    <table class="std-tbl" style="font-size:7.35pt;">
      <thead>
        <tr>
          <th style="width:170px;">বাংলাদেশের বাস্তব সমস্যা</th>
          <th>যাচাইকৃত তথ্য ও মানুষের ক্ষতির মাত্রা (Verified Data)</th>
          <th style="width:98px;">সমাধান প্রজেক্ট</th>
        </tr>
      </thead>
      <tbody>{crisis_rows}</tbody>
    </table>

    <div class="callout-cyan" style="margin-top:6px;">
      <strong>কেন বাংলাদেশ বিশ্বসেরা Hult Prize 'Living Lab'?</strong> দুনিয়ার সবচেয়ে বড় বদ্বীপ (Delta), 700+ নদী,
      সুন্দরবনের মতো ম্যানগ্রোভ নার্সারি, বিশ্বের 80%+ ইলিশ, 2.97M MT পুকুর-চাষ এবং 170M+ মানুষের 60%+ প্রাণিজ আমিষ —
      বাংলাদেশে কাজ করলে আপনার হাতে প্রমাণ, ইমোশনাল গল্প ও বিশাল বাজার একসাথেই আছে! তারপর একই যন্ত্র
      ভারত, ভিয়েতনাম, ইন্দোনেশিয়া ও ফিলিপাইনে এক্সপোর্ট করা যায়।
    </div>
  </section>

  <!-- ================= PAGE 4: ROBOTICS IN 5 MINUTES ================= -->
  <section class="page-break" id="sec-primer-2">
    <div class="sec-hdr">
      <h1>জিরো-টু-হিরো গাইড (2/3): 5 মিনিটে রোবোটিক্স শিখুন (মানুষের শরীরের উদাহরণে!)</h1>
      <span class="sec-badge">ROBOTICS 101</span>
    </div>
    <p class="lead-p">
      আপনি জীবনে কখনো সার্কিট বা কোড না দেখলেও ভয় পাবেন না! পৃথিবীর প্রতিটি রোবট বা স্মার্ট ডিভাইস আসলে
      <strong>মানুষের শরীরের 5টি অংশের</strong> মতো কাজ করে। নিচের ছবিটা দেখলে পুরো PDF-এর সব প্রজেক্ট পানির মতো সহজ হয়ে যাবে:
    </p>

    {build_robotics_body_analogy_svg()}

    <div class="sub-h">আমাদের 20টি প্রজেক্টে ব্যবহৃত 10টি প্রধান সেন্সর ও 2026 BD দাম (একদম সহজ ভাষায়)</div>
    <table class="std-tbl" style="font-size:7.15pt;">
      <thead>
        <tr>
          <th style="width:142px;">সেন্সরের নাম (Exact Model)</th>
          <th style="width:105px;">সহজ ডাকনাম</th>
          <th>সহজ ভাষায় কী কাজ করে ও উদাহরণ</th>
          <th class="r" style="width:82px;">2026 BD দাম</th>
        </tr>
      </thead>
      <tbody>{sensor_rows}</tbody>
    </table>

    <div class="two-col-eq" style="margin-top:6px;">
      <div class="card" style="background:#EFF6FF;border-color:#BFDBFE;">
        <div class="c-head" style="color:#1E3A8A;">কোন ব্রেইন (বোর্ড) কখন নেবেন?</div>
        <p class="c-body" style="font-size:7.35pt;">
          • <strong>ATtiny85 / Arduino Nano (~320-480 BDT):</strong> ইন্টারনেট ছাড়া সাধারণ ছোট কাজ (পিংগার, মিনি ROV)।<br/>
          • <strong>ESP32 NodeMCU (~480 BDT):</strong> সেরা অলরাউন্ডার! Wi-Fi, Bluetooth ও ESP-NOW আছে।<br/>
          • <strong>ESP32-S3 N16R8 (~940 BDT):</strong> অফলাইন AI/TinyML চালানোর 2026 সালের জাদু বোর্ড!<br/>
          • <strong>ESP32-CAM (~1,250 BDT):</strong> সস্তায় ছবি তুলে মাছের সাইজ বা মাইক্রোপ্লাস্টিক গণনা!
        </p>
      </div>
      <div class="card" style="background:#F0FDFA;border-color:#99F6E4;">
        <div class="c-head" style="color:#0F766E;">ইন্টারনেট ছাড়াই কীভাবে খবর পাঠাবেন?</div>
        <p class="c-body" style="font-size:7.35pt;">
          • <strong>ESP-NOW (ফ্রি!):</strong> দুটি ESP32 200 m পর্যন্ত সিম ছাড়াই কথা বলে।<br/>
          • <strong>LoRa SX1278 (~940 BDT):</strong> 3-5 km (খোলা নদী/সাগরে আরও!) রেডিও লিংক!<br/>
          • <strong>SIM800L GSM (~490-750 BDT):</strong> গ্রামীণ 2G সিমে সরাসরি বাংলা SMS অ্যালার্ট!<br/>
          • <strong>CAT6 Tether Cable:</strong> পানির নিচে রেডিও চলে না—তাই ROV-তে তার লাগবেই!
        </p>
      </div>
    </div>
  </section>

  <!-- ================= PAGE 5: WATER SCIENCE & WATERPROOFING ================= -->
  <section class="page-break" id="sec-primer-3">
    <div class="sec-hdr">
      <h1>জিরো-টু-হিরো গাইড (3/3): পানির বিজ্ঞান, ওয়াটারপ্রুফিং ও নিরাপত্তার গোল্ডেন রুলস</h1>
      <span class="sec-badge">WATER &amp; SAFETY</span>
    </div>

    {build_water_safe_ranges_svg()}

    <div class="sub-h">দৈনন্দিন উদাহরণে 8টি জরুরি ফিশারিজ ও সমুদ্র-বিজ্ঞানের শব্দ</div>
    <div class="an-grid">{water_cards}</div>

    {build_waterproofing_buoyancy_svg()}

    <div class="callout-amber" style="margin-top:6px;">
      <strong>নতুনদের জন্য 3টি জীবন-রক্ষাকারী সেফটি নিয়ম:</strong> (1) <strong>220V AC</strong> (বাসার কারেন্ট) সবসময় 12V DC বোর্ড থেকে আলাদা প্লাস্টিক পার্টিশনে রাখুন ও ইলেকট্রিশিয়ানের সাহায্য নিন;
      (2) পানিতে নামানোর আগে <strong>সবসময় 24 ঘণ্টা খালি বক্স বালতিতে ডুবিয়ে টিস্যু-টেস্ট</strong> করুন;
      (3) <strong>PLA প্লাস্টিক রোদে গলে যায়</strong> — বাইরে বা জলের প্রজেক্টে সবসময় <strong>PETG / PVC / HDPE</strong> এবং গ্যাসকেটে <strong>TPU / EPDM রাবার</strong> ব্যবহার করুন!
    </div>
  </section>

  <!-- ================= 40 PAGES: 20 PROJECTS (2 PAGES EACH) ================= -->
  {''.join(proj_sections)}

  <!-- ================= 30+ HULT PRIZE TEAM NAMES (PAGE 1/2) ================= -->
  <section class="page-break" id="sec-teams">
    <div class="sec-hdr">
      <h1>30টি উইনিং Hult Prize টিম নেম, বাংলা উচ্চারণ ও পিচ স্লোগান (5টি থিম)</h1>
      <span class="sec-badge">30+ TEAM NAMES</span>
    </div>
    <p class="lead-p">
      ভালো টিম নেম হবে <strong>ছোট (1-2 শব্দ)</strong>, আন্তর্জাতিক স্টেজে সহজে উচ্চারণযোগ্য, আর নামের ভেতরেই
      লুকানো থাকবে আপনার <strong>Mission + Ocean/Fisheries Vibe!</strong> নিচের 30টি নাম থেকে আপনার বাছাই করা
      প্রজেক্টের সাথে সবচেয়ে মানানসই নামটি বেছে নিন:
    </p>
    {''.join(team_html_blocks[:3])}
  </section>

  <section class="page-break">
    {''.join(team_html_blocks[3:])}
    <div class="sub-h">জাজদের সবচেয়ে পছন্দের সেরা 5টি টিম নেম (Top 5 Finalist Picks!)</div>
    <div class="top5-grid">{top5_html}</div>
    <div class="callout-cyan" style="margin-top:8px;">
      <strong>নাম ফাইনাল করার 3-সেকেন্ড চেক:</strong> (1) একজন বিদেশি জাজকে একবার বললে কি বানান করতে পারবেন?
      (2) <code class="inl-code">.com</code> / <code class="inl-code">.org</code> বা <code class="inl-code">@teamname</code> সোশ্যাল হ্যান্ডেল খালি আছে কি? (3) নামের পাশে 1টি সহজ <strong>তরঙ্গ / মাছ / সার্কিট</strong> আইকন দিয়ে
      ক্যানভায় 10 মিনিটে মিনিমাল লোগো বানিয়ে ফেলুন!
    </div>
  </section>

  <!-- ================= HULT PRIZE 4-MIN PITCH PLAYBOOK ================= -->
  <section class="page-break" id="sec-pitch">
    <div class="sec-hdr">
      <h1>Hult Prize 4-মিনিট পিচ প্লেবুক, BD মার্কেট ডিরেক্টরি ও ফান্ডিং রোডম্যাপ</h1>
      <span class="sec-badge">WINNING PLAYBOOK</span>
    </div>

    {build_hult_pitch_timeline_svg()}

    <div class="sub-h">মিনিট-বাই-মিনিট রেডিমেড ইংলিশ পিচ স্ক্রিপ্ট টেমপ্লেট (যেকোনো প্রজেক্টের জন্য!)</div>
    <table class="std-tbl" style="font-size:7.1pt;">
      <thead>
        <tr>
          <th class="c" style="width:76px;">Time</th>
          <th style="width:120px;">Beat / ধাপ</th>
          <th>কী বলবেন (Word-for-Word Inspiration)</th>
        </tr>
      </thead>
      <tbody>{pitch_rows}</tbody>
    </table>

    <div class="sub-h">বাংলাদেশে ফান্ডিং, পাইলট ও গ্রান্ট পাওয়ার 5টি যাচাইকৃত পথ</div>
    <table class="std-tbl" style="font-size:7.1pt;">
      <thead>
        <tr>
          <th style="width:170px;">প্রোগ্রাম / উৎস</th>
          <th style="width:135px;">ফান্ড / সুবিধা</th>
          <th>কীভাবে পাবেন?</th>
        </tr>
      </thead>
      <tbody>{funding_rows}</tbody>
    </table>

    <div class="sub-h">জয়ী হওয়ার 90-দিনের অ্যাকশন চেকলিস্ট (First Prototype → Nationals!)</div>
    <div class="callout-amber">
      <strong>Weeks 1-2:</strong> 2-4 জনের টিম বানান (1 Fisheries/Science + 1 Electronics/Robotics + 1 AI/App + 1 Business/Pitch) →
      1টি প্রজেক্ট লক করুন। <strong>Weeks 3-5:</strong> TechShopBD/RoboticsBD থেকে পার্টস অর্ডার করে কাজ করা প্রোটোটাইপ বানান।
      <strong>Weeks 6-8:</strong> অন্তত 3-5টি আসল পুকুর/ঘাট/বাজারে পাইলট করে 1 মিনিটের ভিডিও + 3টি Signed Letter of Intent (LOI) সংগ্রহ করুন।
      <strong>Weeks 9-12:</strong> জাজদের কঠিন প্রশ্নের (Unit Economics, Waterproofing, Honest Limitations) প্র্যাকটিস করে মঞ্চে উঠুন!
    </div>
  </section>

  <!-- ================= BD MARKET DIRECTORY & GLOSSARY ================= -->
  <section class="page-break" id="sec-market-glossary">
    <div class="sec-hdr">
      <h1>BD হার্ডওয়্যার মার্কেট ডিরেক্টরি ও সম্পূর্ণ টেকনিক্যাল ডিকশনারি (Glossary)</h1>
      <span class="sec-badge">BD GUIDE &amp; GLOSSARY</span>
    </div>

    <div class="sub-h">2026 সালে বাংলাদেশের কোথায় কী পার্টস কিনবেন? (Verified Directory)</div>
    <table class="std-tbl" style="font-size:7.2pt;">
      <thead>
        <tr>
          <th style="width:168px;">মার্কেট / অনলাইন শপ</th>
          <th>কী কী পাওয়া যায় ও আনুমানিক 2026 দাম</th>
          <th style="width:142px;">কেন সেরা?</th>
        </tr>
      </thead>
      <tbody>{market_rows}</tbody>
    </table>

    <div class="sub-h">সব টেকনিক্যাল শব্দের একদম সহজ বাংলা অর্থ (Zero-Jargon Glossary)</div>
    <div class="gloss-grid">{gloss_cards}</div>

    <div class="card" style="margin-top:9px;background:linear-gradient(125deg,#041C2C,#0B3C5D);color:#FFFFFF;border:none;padding:10px 14px;">
      <div style="font-size:10.5pt;font-weight:700;color:#5EEAD4;margin-bottom:3px;">শেষ কথা: আপনি জিততে পারেন!</div>
      <p style="font-size:7.8pt;color:#E2E8F0;line-height:1.48;">
        বড় ল্যাব বা কোটি টাকার ফান্ড নিয়ে কেউ Hult Prize শুরু করে না। শুরু করুন মাত্র 1টি <strong>কাজ-করা প্রোটোটাইপ</strong>
        (যেমন W-01 বয়া, W-02 AcuSense, W-08 SeaSafe, W-13 MicroPlastic Scope অথবা W-16 FreshScan Pro), 1টি
        সত্যিকারের বাংলাদেশি কৃষক/জেলের গল্প এবং স্পষ্ট <strong>Profit + Impact</strong> হিসাব দিয়ে। Best of luck for Hult Prize 2026 — go save Life Below Water!
      </p>
    </div>
  </section>

</body>
</html>"""

    # Enforce 100% BOLD ENGLISH NUMBERS across the entire HTML document
    final_html = wrap_english_bold_numbers(raw_html)
    # Hard verification: ZERO Bengali digits, ZERO raw **markdown**, ZERO Devanagari letters (except danda '।')
    leaked = BN_DIGIT_RE.findall(final_html)
    if leaked:
        raise ValueError(f"Found {len(leaked)} leaked Bengali digits in HTML!")
    raw_stars = re.findall(r"\*\*[^*\n]+\*\*", re.sub(r"<style[\s\S]*?</style>", "", final_html))
    if raw_stars:
        raise ValueError(f"Found {len(raw_stars)} raw markdown bold tokens: {raw_stars[:5]}")
    dev_letters = re.findall(r"[\u0900-\u0963\u0966-\u097F]+", final_html)
    if dev_letters:
        raise ValueError(f"Found stray Devanagari letters: {dev_letters[:5]}")
    return final_html


def render_pdf(allow_missing_images: bool = False):
    t0 = time.time()
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    full_html = build_html(allow_missing_images=allow_missing_images)

    # Split Cover (no header/footer) vs Body (crisp English-bold running header/footer)
    marker = "<!-- ================= PAGE 2: MASTER 20-PROJECT INDEX ================= -->"
    head_part = full_html.split("<body>")[0] + "<body>"
    cover_part = full_html.split("<body>")[1].split(marker)[0]
    body_part = marker + full_html.split(marker)[1]

    cover_html_p = TMP_DIR / "_hult_cover.html"
    body_html_p = TMP_DIR / "_hult_body.html"
    cover_pdf_p = TMP_DIR / "_hult_cover.pdf"
    body_pdf_p = TMP_DIR / "_hult_body.pdf"

    cover_html_p.write_text(head_part + cover_part + "\n</body></html>", encoding="utf-8")
    # Dummy spacer page 0 (broken cleanly after) so doc.delete_page(0) drops ONLY the spacer and preserves Page 2 Master Index!
    body_html_p.write_text(
        head_part + '<div style="height:10mm;page-break-after:always;">&nbsp;</div>\n' + body_part,
        encoding="utf-8",
    )

    print("1. Rendering Cover + Body via Playwright Chromium (Hind Siliguri + Plus Jakarta Sans)...")
    with sync_playwright() as p:
        browser = None
        for ch in ("chrome", "msedge", None):
            try:
                kw = {"headless": True}
                if ch:
                    kw["channel"] = ch
                browser = p.chromium.launch(**kw)
                break
            except Exception:
                continue
        if browser is None:
            raise RuntimeError("No Chromium/Chrome/Edge found.")
        page = browser.new_page()
        page.goto(cover_html_p.as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.pdf(
            path=str(cover_pdf_p),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=False,
        )

        page.goto(body_html_p.as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        hdr_tpl = (
            '<div style="width:100%;font-family:\'Plus Jakarta Sans\',\'Hind Siliguri\',sans-serif;font-size:6.4pt;'
            'color:#0B3C5D;padding:0 10mm;border-bottom:0.6pt solid #CBD5E1;padding-bottom:2px;'
            'display:flex;justify-content:space-between;align-items:center;">'
            '<span><strong>HULT PRIZE 2026</strong> • SDG <strong>14</strong>: Life Below Water — <strong>20</strong> Tech Ideas Blueprint</span>'
            '<span style="color:#0891B2;font-weight:700;">Simplified Bangla Edition</span>'
            '</div>'
        )
        ftr_tpl = (
            '<div style="width:100%;font-family:\'Plus Jakarta Sans\',\'Hind Siliguri\',sans-serif;font-size:6.4pt;'
            'color:#64748B;padding:0 10mm;border-top:0.6pt solid #CBD5E1;padding-top:2px;'
            'display:flex;justify-content:space-between;align-items:center;">'
            '<span><strong>3D</strong> Shots • Engineering CAD • <strong>2026</strong> BD Market BOM • <strong>30+</strong> Team Names</span>'
            '<span style="color:#0B3C5D;font-weight:800;">Page <span class="pageNumber"></span> / <span class="totalPages"></span></span>'
            '</div>'
        )
        page.pdf(
            path=str(body_pdf_p),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=True,
            header_template=hdr_tpl,
            footer_template=ftr_tpl,
        )
        browser.close()

    cover_html_p.unlink(missing_ok=True)
    body_html_p.unlink(missing_ok=True)

    print("2. Merging PDF, verifying exact 2-page-per-project fit, checking 0 Bengali digits & adding Bookmarks...")
    cov_doc = fitz.open(str(cover_pdf_p))
    doc = fitz.open(str(body_pdf_p))
    doc.delete_page(0)
    doc.insert_pdf(cov_doc, from_page=0, to_page=0, start_at=0)
    cov_doc.close()
    cover_pdf_p.unlink(missing_ok=True)

    total_pages = len(doc)
    bn_leaks = 0
    targets = {}
    for pno in range(total_pages):
        txt = doc[pno].get_text("text")
        bn_leaks += len(BN_DIGIT_RE.findall(txt))
        norm = " ".join(txt.split())
        if "মাস্টার ইনডেক্স:" in norm and "index" not in targets:
            targets["index"] = pno + 1
        if "জিরো-টু-হিরো গাইড (1/3)" in norm and "primer1" not in targets:
            targets["primer1"] = pno + 1
        if "জিরো-টু-হিরো গাইড (2/3)" in norm and "primer2" not in targets:
            targets["primer2"] = pno + 1
        if "জিরো-টু-হিরো গাইড (3/3)" in norm and "primer3" not in targets:
            targets["primer3"] = pno + 1
        if "30টি উইনিং Hult Prize টিম নেম" in norm and "teams" not in targets:
            targets["teams"] = pno + 1
        if "Hult Prize 4-মিনিট পিচ প্লেবুক" in norm and "pitch" not in targets:
            targets["pitch"] = pno + 1
        if "BD হার্ডওয়্যার মার্কেট ডিরেক্টরি" in norm and "glossary" not in targets:
            targets["glossary"] = pno + 1

        for pr in ALL_PROJECTS:
            pk = f"proj_{pr['code']}"
            if pk not in targets and pr["code"] in norm and "SHOT 1" in norm and "Hult Score:" in norm:
                targets[pk] = pno + 1

    # Verify every project took EXACTLY 2 pages (no 3-page accidental spill!)
    proj_pages = [(pr["code"], targets.get(f"proj_{pr['code']}")) for pr in ALL_PROJECTS]
    spills = []
    for i, (code, pg) in enumerate(proj_pages):
        if pg is None:
            spills.append((code, "NOT_FOUND"))
            continue
        nxt = proj_pages[i + 1][1] if i + 1 < len(proj_pages) else targets.get("teams")
        if nxt and nxt - pg != 2:
            spills.append((code, f"start={pg}, next={nxt}, diff={nxt-pg}"))

    print(f"   Total pages: {total_pages} | Bengali digit leaks in PDF text: {bn_leaks}")
    print(f"   Projects mapped: {sum(1 for _, pg in proj_pages if pg)} / 20 | Page-fit spills: {spills}")

    toc = [[1, "Cover — Hult Prize Life Below Water 2026", 1]]
    if "index" in targets:
        toc.append([1, "Master Index & 20-Project Budget Chart", targets["index"]])
    if "primer1" in targets:
        toc.append([1, "Zero-to-Hero Beginner Guide (1-3)", targets["primer1"]])

    pillar_seen = set()
    for pr in ALL_PROJECTS:
        pil = pr["pillar"]
        ppg = targets.get(f"proj_{pr['code']}", 1)
        if pil not in pillar_seen:
            pillar_seen.add(pil)
            toc.append([1, pil, ppg])
        toc.append([2, f"{pr['code']}: {pr['title_en']}", ppg])

    if "teams" in targets:
        toc.append([1, "30+ Hult Prize Team Names & Top 5 Picks", targets["teams"]])
    if "pitch" in targets:
        toc.append([1, "4-Min Pitch Playbook & Funding Pathways", targets["pitch"]])
    if "glossary" in targets:
        toc.append([1, "BD Hardware Directory & Beginner Glossary", targets["glossary"]])

    doc.set_toc(toc)
    doc.subset_fonts()
    doc.save(str(PDF_OUT), garbage=4, deflate=True)
    doc.close()
    body_pdf_p.unlink(missing_ok=True)

    size_mb = PDF_OUT.stat().st_size / (1024 * 1024)
    print(f"[SUCCESS] Saved {PDF_OUT} ({total_pages} pages, {size_mb:.2f} MB) in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    allow_missing = "--preview" in sys.argv
    render_pdf(allow_missing_images=allow_missing)
