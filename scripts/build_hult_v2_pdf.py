"""
scripts/build_hult_v2_pdf.py
============================
Generates the GOATED Stress-Tested V2 Edition:
  `Hult_Prize_Life_Below_Water_V2_GOATED_Bangla_2026.pdf`

  - Incorporates ALL findings from:
      1. `Bangladesh Fisheries Problem Intelligence.pdf` (99 pp, T1-T4)
      2. `Untitled document.pdf` (49 pp, 64 global+BD entities, 12 post-mortems, FTO)
  - ZERO Three.js CAD models (all 49 deleted!).
  - Uses ONLY genuine Nano Banana 3 PNGs (Cover, G-05=W01 3/3, G-06=W02 3/3).
  - Remaining 18 projects show crisp, accurate Nano Banana 3 Blueprint Slot Cards
    + exports `prompts/NANO_BANANA_3_V2_SHOT_MANIFEST.json` (54 ready prompts!).
  - 32 non-slop, founder-crafted brand names (ZERO AI slop!).
  - Hind Siliguri + Plus Jakarta Sans; 100% BOLD ENGLISH DIGITS (0-9).
  - Automated strict checks: 0 Bengali digits, 0 raw **markdown**, 0 stray Devanagari,
    0 Three.js assets, exact 2-page-per-project fit, clickable PDF Bookmarks!
"""

from __future__ import annotations

import html
import json
import re
import sys
import time
from pathlib import Path

import fitz
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hult_v2_data_a import PROJECTS_V2_A
from hult_v2_data_b import PROJECTS_V2_B
from hult_v2_meta import (
    BD_ECOSYSTEM_ENTITIES,
    BD_MARKET_DIRECTORY,
    CONFLICTS_AND_RETRACTIONS,
    FAILURES_POST_MORTEMS,
    FUNDING_PATHWAYS_BD,
    GLOSSARY_TERMS,
    OPEN_SOURCE_VAULT,
    PITCH_SCRIPT_V2,
    RESERVE_5_IDEAS,
    STRESS_TEST_CUTS_AND_FIXES,
    TEAM_NAME_GROUPS_V2,
    TOP_5_BRAND_PICKS,
    TOP_BD_PARTNERS,
    VERIFIED_DASHBOARD,
)
from hult_water_primer_data import BEGINNER_SENSORS_TABLE, WATER_BASICS_ANALOGIES
from hult_water_svgs import (
    build_bd_fisheries_chart_svg,
    build_hult_pitch_timeline_svg,
    build_project_wiring_svg,
    build_robotics_body_analogy_svg,
    build_water_safe_ranges_svg,
    build_waterproofing_buoyancy_svg,
)

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "assets" / "hult_water_images"
EMBED_DIR = ROOT / "data" / "exports" / "_embed_v2"
FONT_DIR = ROOT / "assets" / "fonts"
MANIFEST_OUT = ROOT / "prompts" / "NANO_BANANA_3_V2_SHOT_MANIFEST.json"
PDF_OUT = ROOT / "Hult_Prize_Life_Below_Water_V2_GOATED_Bangla_2026.pdf"
TMP_DIR = ROOT / "data" / "exports"

ALL_PROJECTS = PROJECTS_V2_A + PROJECTS_V2_B

BN_TO_EN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
BN_DIGIT_RE = re.compile(r"[০-৯]")


def clean_num(s: str) -> str:
    return str(s).translate(BN_TO_EN)


def fmt_bdt(n: int) -> str:
    return f"{int(n):,}"


def esc(s: str) -> str:
    safe = html.escape(clean_num(s))
    safe = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", safe)
    safe = re.sub(r"`([^`]+)`", r'<code class="inl-code">\1</code>', safe)
    safe = re.sub(r"\*([^*\n]+)\*", r"<em>\1</em>", safe)
    return safe


def wrap_english_bold_numbers(html_str: str) -> str:
    protected_re = re.compile(r"(<svg[\s\S]*?</svg>|<style[\s\S]*?</style>|<script[\s\S]*?</script>)", re.IGNORECASE)
    chunks = protected_re.split(html_str)
    out = []
    for ch in chunks:
        if ch.lower().startswith(("<svg", "<style", "<script")):
            out.append(ch.translate(BN_TO_EN))
            continue
        parts = re.split(r"(<[^>]+>)", ch)
        for p in parts:
            if not p or p.startswith("<"):
                out.append(p)
            else:
                txt = p.translate(BN_TO_EN)
                ent_parts = re.split(r"(&[A-Za-z0-9#]+;)", txt)
                new_ent = []
                for ep in ent_parts:
                    if ep.startswith("&") and ep.endswith(";"):
                        new_ent.append(ep)
                    else:
                        new_ent.append(re.sub(r"(\d[\d,]*(?:\.\d+)?)", r'<b class="en-num">\1</b>', ep))
                out.append("".join(new_ent))
    return "".join(out)


def img_uri_for(prefix: str, shot: str) -> str:
    p = IMG_DIR / f"{prefix}_{shot}.png"
    if not p.exists():
        return ""
    EMBED_DIR.mkdir(parents=True, exist_ok=True)
    jpg_p = EMBED_DIR / f"{prefix}_{shot}.jpg"
    if (not jpg_p.exists()) or (jpg_p.stat().st_mtime < p.stat().st_mtime):
        im = Image.open(p).convert("RGB")
        if im.width > 1200:
            im = im.resize((1200, round(im.height * 1200 / im.width)), Image.Resampling.LANCZOS)
        im.save(jpg_p, "JPEG", quality=88, optimize=True)
    return jpg_p.as_uri()


def export_nb3_manifest() -> int:
    """Exports exact Nano Banana 3 prompts for all shots not yet generated."""
    manifest = []
    for pr in ALL_PROJECTS:
        prefix = pr.get("img_prefix") or pr["code"].replace("-", "")
        shots_needed = []
        for idx, shot_name in enumerate(("hero", "closeup", "eng")):
            fn = f"{prefix}_{shot_name}.png"
            if not (IMG_DIR / fn).exists():
                spec = pr["nb3_specs"][idx] if idx < len(pr["nb3_specs"]) else pr["nb3_specs"][0]
                shots_needed.append({
                    "filename": fn,
                    "shot": shot_name,
                    "aspect": "16:9",
                    "prompt": (
                        f"Photorealistic industrial-design 3D render for Bangladesh SDG 14 project {pr['code']} "
                        f"({pr['title_en']}). {spec}. "
                        "Style: Unreal Engine 5 / Fusion 360 industrial photography, ultra-accurate real-world hardware. "
                        "CRITICAL: ZERO text, ZERO letters, ZERO numbers, ZERO logos, ZERO watermarks."
                    ),
                })
        if shots_needed:
            manifest.append({"code": pr["code"], "title_en": pr["title_en"], "shots": shots_needed})
    MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return sum(len(x["shots"]) for x in manifest)


def build_font_css() -> str:
    return f"""
    @font-face {{ font-family: 'Hind Siliguri'; src: url('{(FONT_DIR/'HindSiliguri-Regular.ttf').as_uri()}') format('truetype'); font-weight: 400; }}
    @font-face {{ font-family: 'Hind Siliguri'; src: url('{(FONT_DIR/'HindSiliguri-Medium.ttf').as_uri()}') format('truetype'); font-weight: 500; }}
    @font-face {{ font-family: 'Hind Siliguri'; src: url('{(FONT_DIR/'HindSiliguri-SemiBold.ttf').as_uri()}') format('truetype'); font-weight: 600; }}
    @font-face {{ font-family: 'Hind Siliguri'; src: url('{(FONT_DIR/'HindSiliguri-Bold.ttf').as_uri()}') format('truetype'); font-weight: 700; }}
    @font-face {{ font-family: 'Plus Jakarta Sans'; src: url('{(FONT_DIR/'PlusJakartaSans.ttf').as_uri()}') format('truetype'); font-weight: 400 800; }}
    """


def avail_badge(status: str) -> str:
    st = status.lower()
    if "online" in st:
        return "av-online"
    if "wholesale" in st or "old dhaka" in st:
        return "av-wholesale"
    if "3d" in st or "diy" in st or "reuse" in st:
        return "av-diy"
    if "import" in st or "lab" in st:
        return "av-import"
    return "av-local"


def build_html() -> str:
    pending_shots = export_nb3_manifest()
    gen_count = 1 + sum(
        1 for pr in ALL_PROJECTS
        for s in ("hero", "closeup", "eng")
        if (IMG_DIR / f"{pr.get('img_prefix') or pr['code'].replace('-', '')}_{s}.png").exists()
    )

    # Index rows
    idx_rows = []
    for pr in ALL_PROJECTS:
        tot = sum(r[5] for r in pr["bom"])
        pfx = pr.get("img_prefix") or pr["code"].replace("-", "")
        shots_done = sum(1 for s in ("hero", "closeup", "eng") if (IMG_DIR / f"{pfx}_{s}.png").exists())
        img_dot = f'<span class="dot-ok">NB3 {shots_done}/3</span>' if shots_done == 3 else (f'<span class="dot-wait">NB3 {shots_done}/3</span>' if shots_done > 0 else '<span class="dot-wait">QUEUE</span>')
        is_new = "NEW" in pr["origin_tag"]
        new_pill = '<span class="new-chip">NEW</span> ' if is_new else ""
        cost_txt = f"{fmt_bdt(tot)} BDT" + ("*" if any(r[5] == 0 for r in pr["bom"]) else "")
        idx_rows.append(f"""
        <tr>
          <td><span class="pill-code" style="background:{pr['pillar_color']};">{esc(pr['code'])}</span></td>
          <td>
            <div class="idx-title">{new_pill}{esc(pr['title_bn'])}</div>
            <div class="idx-sub">{esc(pr['title_en'])}</div>
          </td>
          <td class="c"><span class="sdg-chip" style="color:{pr['pillar_color']};background:{pr['pillar_bg']};border-color:{pr['pillar_color']}44;">{esc(pr['sdg_target'])}</span></td>
          <td class="c"><span class="score-chip">{esc(pr['sev'])}</span></td>
          <td class="c"><span class="score-chip sc-blue">{esc(pr['score'])}</span></td>
          <td class="c">{img_dot}</td>
          <td class="r">{cost_txt}</td>
        </tr>""")

    # Stress-test changelog rows
    chg_rows = "".join(
        f"<tr><td class='c'><span class='chg-badge' style='background:{c[1]};'>{esc(c[0])}</span></td>"
        f"<td><strong>{esc(c[2])}</strong></td><td>{esc(c[3])}</td><td>{esc(c[4])}</td></tr>"
        for c in STRESS_TEST_CUTS_AND_FIXES
    )

    # Verified Dashboard rows
    dash_rows = "".join(
        f"<tr><td><strong>{esc(d[0])}</strong></td><td>{esc(d[1])}</td><td class='c'>{esc(d[2])}</td><td><span class='src-chip'>{esc(d[3])}</span></td></tr>"
        for d in VERIFIED_DASHBOARD
    )

    # Conflicts & Retractions
    conf_cards = "".join(
        f"<div class='conf-card'><div class='conf-h'>{esc(x[0])}</div><p>{esc(x[1])}</p></div>"
        for x in CONFLICTS_AND_RETRACTIONS
    )

    # Failures Post-Mortems
    fail_rows = "".join(
        f"<tr><td><strong>{esc(f[0])}</strong><div class='fail-cat'>{esc(f[1])}</div></td>"
        f"<td>{esc(f[2])}</td><td><strong>{esc(f[3])}</strong></td></tr>"
        for f in FAILURES_POST_MORTEMS
    )

    # BD Ecosystem rows
    bd_eco_rows = "".join(
        f"<tr><td><strong>{esc(e[0])}</strong><div class='idx-sub'>{esc(e[1])} • {esc(e[2])}</div></td>"
        f"<td class='c'><span class='st-chip'>{esc(e[3])}</span></td><td>{esc(e[4])}</td><td>{esc(e[5])}</td></tr>"
        for e in BD_ECOSYSTEM_ENTITIES
    )

    # OSS Vault rows
    oss_rows = "".join(
        f"<tr><td><strong>{esc(o[0])}</strong></td><td class='c'>{esc(o[1])}</td><td class='c'>{esc(o[2])}</td><td>{esc(o[3])}</td></tr>"
        for o in OPEN_SOURCE_VAULT
    )

    # Reserve 5 & Partners
    res_rows = "".join(
        f"<tr><td class='c'><span class='pill-code' style='background:#475569;'>{esc(r[0])}</span></td>"
        f"<td><strong>{esc(r[1])}</strong></td><td class='c'><span class='score-chip'>{esc(r[2])}</span></td><td>{esc(r[3])}</td></tr>"
        for r in RESERVE_5_IDEAS
    )
    part_rows = "".join(
        f"<tr><td><strong>{esc(p[0])}</strong></td><td>{esc(p[1])}</td><td>{esc(p[2])}</td></tr>"
        for p in TOP_BD_PARTNERS
    )

    # Team names V2 (32 genuine non-slop names!)
    team_blocks = []
    tno = 1
    for gname, gcol, names in TEAM_NAME_GROUPS_V2:
        cards = []
        for en, bn_meaning, fit, tag in names:
            cards.append(f"""
            <div class="team-card" style="border-top:3px solid {gcol};">
              <div class="team-top"><span class="team-no" style="background:{gcol};">#{tno}</span><span class="team-fit">{esc(fit)}</span></div>
              <div class="team-en">{esc(en)}</div>
              <div class="team-bn">{esc(bn_meaning)}</div>
              <div class="team-tag">"{esc(tag)}"</div>
            </div>""")
            tno += 1
        team_blocks.append(
            f"<div class='team-group'><div class='team-group-head' style='color:{gcol};border-left:4px solid {gcol};'>{esc(gname)}</div>"
            f"<div class='team-grid-4'>{''.join(cards)}</div></div>"
        )
    top5_html = "".join(
        f"<div class='top5-item'><div class='top5-name'>{esc(t[0])}</div><p>{esc(t[1])}</p></div>"
        for t in TOP_5_BRAND_PICKS
    )

    # Sensor, Water Analogies, Market, Funding, Pitch, Glossary
    sensor_rows = "".join(f"<tr><td><strong>{esc(s[0])}</strong></td><td><span class='nick-chip'>{esc(s[1])}</span></td><td>{esc(s[2])}</td><td class='r'>{esc(s[3])}</td></tr>" for s in BEGINNER_SENSORS_TABLE)
    water_cards = "".join(f"<div class='an-card'><div class='an-head'>{esc(w[0])}</div><p>{esc(w[1])}</p></div>" for w in WATER_BASICS_ANALOGIES)
    market_rows = "".join(f"<tr><td><strong>{esc(m[0])}</strong></td><td>{esc(m[1])}</td><td>{esc(m[2])}</td></tr>" for m in BD_MARKET_DIRECTORY)
    funding_rows = "".join(f"<tr><td><strong>{esc(f[0])}</strong></td><td><strong style='color:#0B3C5D;'>{esc(f[1])}</strong></td><td>{esc(f[2])}</td></tr>" for f in FUNDING_PATHWAYS_BD)
    pitch_rows = "".join(f"<tr><td class='c'><span class='time-chip'>{esc(p[0])}</span></td><td><strong>{esc(p[1])}</strong></td><td>{esc(p[2])}</td></tr>" for p in PITCH_SCRIPT_V2)
    gloss_cards = "".join(f"<div class='gloss-card'><div class='gloss-term'>{esc(g[0])}</div><p>{esc(g[1])}</p></div>" for g in GLOSSARY_TERMS)

    # 20 GOATED PROJECTS (2 Full Pages Each!)
    proj_sections = []
    for pr in ALL_PROJECTS:
        prefix = pr.get("img_prefix") or pr["code"].replace("-", "")
        bom_total = sum(r[5] for r in pr["bom"])
        bom_label = f"{fmt_bdt(bom_total)} BDT" + (" (+Reagent)" if any(r[5] == 0 and "Reagent" in r[0] for r in pr["bom"]) else (" (+Reuse)" if any(r[5] == 0 for r in pr["bom"]) else ""))

        if (IMG_DIR / f"{prefix}_hero.png").exists() and (IMG_DIR / f"{prefix}_closeup.png").exists() and (IMG_DIR / f"{prefix}_eng.png").exists():
            h_u, c_u, e_u = img_uri_for(prefix, "hero"), img_uri_for(prefix, "closeup"), img_uri_for(prefix, "eng")
            gallery_html = f"""
            <div class="gallery-wrap">
              <div class="gal-hero">
                <span class="gal-tag">NANO BANANA 3 • HERO 3D</span>
                <img src="{h_u}" alt="{esc(pr['code'])} Hero" />
                <div class="gal-cap">Verified photorealistic Nano Banana 3 Hero render ({esc(prefix)}_hero.png)</div>
              </div>
              <div class="gal-side">
                <div class="gal-sub">
                  <span class="gal-tag gal-tag-sub">SHOT 2 • CLOSE-UP</span>
                  <img src="{c_u}" alt="{esc(pr['code'])} Close-Up" />
                  <div class="gal-cap">Nano Banana 3 macro detail ({esc(prefix)}_closeup.png)</div>
                </div>
                <div class="gal-sub">
                  <span class="gal-tag gal-tag-eng">SHOT 3 • ENGINEERING CAD</span>
                  <img src="{e_u}" alt="{esc(pr['code'])} Engineering" />
                  <div class="gal-cap">Nano Banana 3 exploded CAD ({esc(prefix)}_eng.png)</div>
                </div>
              </div>
            </div>"""
        else:
            # ZERO Three.js models! Clean architectural Nano Banana 3 queue blueprint cards!
            s1, s2, s3 = pr["nb3_specs"][0], pr["nb3_specs"][1], pr["nb3_specs"][2]
            gallery_html = f"""
            <div class="nb3-queue-wrap" style="border-color:{pr['pillar_color']}55;">
              <div class="nb3-q-hdr" style="background:{pr['pillar_color']};">
                <span>NANO BANANA 3 RENDER QUEUE — 3 HIGH-ACCURACY SHOTS (Three.js Models Removed!)</span>
                <span class="nb3-q-pill">Quota Reset: ~23:59 BD Time</span>
              </div>
              <div class="nb3-q-grid">
                <div class="nb3-slot">
                  <div class="nb3-slot-tag">SHOT 1 • HERO 3D (16:9)</div>
                  <div class="nb3-slot-icon">NB3</div>
                  <p>{esc(s1.replace('Shot 1 (Hero): ', ''))}</p>
                </div>
                <div class="nb3-slot">
                  <div class="nb3-slot-tag">SHOT 2 • CLOSE-UP (16:9)</div>
                  <div class="nb3-slot-icon nb3-ic2">NB3</div>
                  <p>{esc(s2.replace('Shot 2 (Close-Up): ', ''))}</p>
                </div>
                <div class="nb3-slot">
                  <div class="nb3-slot-tag">SHOT 3 • ENGINEERING CAD (16:9)</div>
                  <div class="nb3-slot-icon nb3-ic3">NB3</div>
                  <p>{esc(s3.replace('Shot 3 (Engineering CAD): ', ''))}</p>
                </div>
              </div>
              <div class="nb3-q-foot">Exact prompts saved in <code>prompts/NANO_BANANA_3_V2_SHOT_MANIFEST.json</code> — zero placeholder/Three.js renders embedded.</div>
            </div>"""

        how_li = "".join(f"<li>{esc(h)}</li>" for h in pr["how_it_works"])
        build_html = "".join(
            f'<div class="b-step"><span class="b-no" style="background:{pr["pillar_color"]};">{si}</span><span>{esc(st)}</span></div>'
            for si, st in enumerate(pr["build_steps"], 1)
        )
        bom_rows = []
        for ri, (part, qty, where, avail, unit_p, tot_p) in enumerate(pr["bom"], 1):
            cls = avail_badge(avail)
            u_txt = "TBD" if unit_p == 0 else fmt_bdt(unit_p)
            t_txt = "Quote" if tot_p == 0 else fmt_bdt(tot_p)
            bom_rows.append(f"""
            <tr>
              <td class="c">{ri}</td>
              <td><strong>{esc(part)}</strong></td>
              <td class="c">{esc(qty)}</td>
              <td>{esc(where)}</td>
              <td class="c"><span class="av-badge {cls}">{esc(avail)}</span></td>
              <td class="r">{u_txt}</td>
              <td class="r"><strong>{t_txt}</strong></td>
            </tr>""")

        wiring_svg = build_project_wiring_svg(pr["diagram"])
        econ = pr["economics"]

        proj_sections.append(f"""
        <!-- {pr['code']} PAGE A -->
        <section class="proj-page-a" id="proj-{esc(pr['code'])}">
          <div class="proj-hero-bar" style="background:linear-gradient(125deg, #041C2C 0%, {pr['pillar_color']} 100%);">
            <div class="ph-top">
              <div class="ph-left">
                <span class="ph-code">{esc(pr['code'])}</span>
                <span class="ph-pillar">{esc(pr['origin_tag'])}</span>
                <span class="ph-sdg">{esc(pr['sdg_target'])}</span>
              </div>
              <div class="ph-score">Sev {esc(pr['sev'])} • {esc(pr['score'])}</div>
            </div>
            <h2>{esc(pr['title_bn'])}</h2>
            <div class="ph-en">{esc(pr['title_en'])}</div>
            <div class="ph-meta-row">
              <span class="pm-pill">{esc(pr['bd_tag'])}</span>
              <span class="pm-pill">Level: {esc(pr['difficulty'])}</span>
              <span class="pm-pill">Build: {esc(pr['build_time'])}</span>
              <span class="pm-pill pm-cost">BOM: {esc(bom_label)}</span>
            </div>
          </div>

          {gallery_html}

          <div class="card" style="border-left:4px solid {pr['pillar_color']};background:{pr['pillar_bg']};">
            <div class="c-head" style="color:{pr['pillar_color']};">1. একদম সহজ ভাষায় এটা কী? (Zero-Jargon Bangla + V2 Upgrade!)</div>
            <p class="c-body">{esc(pr['simple_what'])}</p>
            <div class="example-strip"><strong>সহজ উদাহরণ:</strong> {esc(pr['everyday_example'])}</div>
          </div>

          <div class="two-col">
            <div class="card">
              <div class="c-head" style="color:#B91C1C;">2. যাচাইকৃত বাংলাদেশ সমস্যা (T1-T4 Proof)</div>
              <p class="c-body">{esc(pr['bd_problem'])}</p>
            </div>
            <div class="card">
              <div class="c-head" style="color:{pr['pillar_color']};">3. কীভাবে কাজ করে? (Step-by-Step Story)</div>
              <ul class="how-list">{how_li}</ul>
            </div>
          </div>

          <div class="card comp-card">
            <div class="c-head" style="color:#1E3A8A;">4. গ্লোবাল ও BD প্রতিদ্বন্দ্বী, Failure Lesson ও আমাদের Moat</div>
            <p class="c-body">{esc(pr['competitors_and_moat'])}</p>
          </div>

          <div class="card biz-card">
            <div class="c-head" style="color:#047857;">5. Hult Prize বিজনেস মডেল ও পরিমাপযোগ্য SDG 14 ইম্প্যাক্ট</div>
            <p class="c-body">{esc(pr['business_model'])}</p>
            <div class="impact-banner"><strong>Impact Target:</strong> {esc(pr['impact_metrics'])}</div>
          </div>
        </section>

        <!-- {pr['code']} PAGE B -->
        <section class="proj-page-b">
          <div class="pb-mini-hdr" style="border-bottom:2.5px solid {pr['pillar_color']};">
            <div><span class="pill-code" style="background:{pr['pillar_color']};">{esc(pr['code'])}</span> <strong>{esc(pr['title_en'])}</strong> — Engineering &amp; Verified BOM</div>
            <div class="pb-cost-badge" style="color:{pr['pillar_color']};border-color:{pr['pillar_color']};">{esc(bom_label)}</div>
          </div>

          <div class="svg-wrap">{wiring_svg}</div>

          <div class="card" style="padding:7px 9px;">
            <div class="c-head" style="color:{pr['pillar_color']};margin-bottom:4px;">6. যন্ত্রাংশের তালিকা, BD প্রাপ্যতা ও 2026 বাজারদর (Verified BOM)</div>
            <table class="bom-tbl">
              <thead>
                <tr>
                  <th class="c" style="width:22px;">#</th>
                  <th>যন্ত্রাংশের নাম ও সঠিক মডেল</th>
                  <th class="c" style="width:48px;">Qty</th>
                  <th style="width:126px;">কোথায় পাবেন (BD)</th>
                  <th class="c" style="width:80px;">Availability</th>
                  <th class="r" style="width:48px;">Unit (৳)</th>
                  <th class="r" style="width:54px;">Total (৳)</th>
                </tr>
              </thead>
              <tbody>
                {''.join(bom_rows)}
                <tr class="bom-total-row">
                  <td colspan="6" class="r"><strong>মোট প্রোটোটাইপ হার্ডওয়্যার খরচ (Hardware Subtotal):</strong></td>
                  <td class="r"><strong>{esc(bom_label)}</strong></td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="card" style="padding:7px 9px;">
            <div class="c-head" style="color:{pr['pillar_color']};margin-bottom:4px;">7. বানানোর ও পাইলট করার ধাপে ধাপে সহজ গাইড</div>
            <div class="build-grid">{build_html}</div>
          </div>

          <div class="two-col-eq">
            <div class="card" style="background:#F0FDF4;border-color:#BBF7D0;padding:7px 9px;">
              <div class="c-head" style="color:#065F46;">8. বাস্তব দৃশ্যপট (Illustrative Field Scenario)</div>
              <p class="c-body" style="font-size:7.5pt;">{esc(pr['story'])}</p>
            </div>
            <div class="card" style="background:#F8FAFC;border-color:#CBD5E1;padding:7px 9px;">
              <div class="c-head" style="color:#0B3C5D;">9. ইউনিট ইকোনমিক্স ও সৎ WTP স্ট্যাটাস</div>
              <div class="econ-grid">
                <div><span>Bulk Cost:</span><strong>{esc(econ['bulk_cost'])}</strong></div>
                <div><span>Sell / Plan:</span><strong>{esc(econ['sell_price'])}</strong></div>
                <div><span>Payback:</span><strong>{esc(econ['payback'])}</strong></div>
                <div><span>Margin / Note:</span><strong>{esc(econ['margin'])}</strong></div>
              </div>
            </div>
          </div>

          <div class="two-col-eq">
            <div class="callout-cyan"><strong>2026 Next Upgrade:</strong> {esc(pr['upgrade_2026'])}</div>
            <div class="callout-amber"><strong>সততা ও মাঠ ঝুঁকি (Honest Limits):</strong> {esc(pr['honest_limit'])}</div>
          </div>
        </section>""")

    cover_uri = img_uri_for("COVER", "hero")
    cover_img_html = f'<img class="cover-art" src="{cover_uri}" alt="Bangladesh Blue Economy" />' if cover_uri else ""

    raw_html = f"""<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="UTF-8" />
<title>Hult Prize Life Below Water V2 — GOATED Stress-Tested Blueprint (Bangla 2026)</title>
<style>
  {build_font_css()}
  @page {{ size: A4 portrait; margin: 12.5mm 9.5mm 12.5mm 9.5mm; }}
  @page :first {{ margin: 0; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Hind Siliguri', 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    color: #0F172A; background: #FFFFFF; font-size: 8.1pt; line-height: 1.43;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }}
  b.en-num, .en-num {{
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    font-weight: 800; font-variant-numeric: tabular-nums;
  }}
  code.inl-code {{
    font-family: 'Plus Jakarta Sans', monospace; font-size: 6.7pt;
    background: #E2E8F0; color: #0B3C5D; padding: 0.5px 3.5px; border-radius: 3px; font-weight: 700;
  }}
  .page-break {{ page-break-before: always; }}
  .c {{ text-align: center; }}
  .r {{ text-align: right; }}

  /* COVER */
  .cover-page {{
    width: 210mm; height: 296.5mm;
    background: linear-gradient(165deg, #02121E 0%, #072A40 42%, #0B3C5D 100%);
    color: #FFFFFF; display: flex; flex-direction: column; justify-content: space-between;
    overflow: hidden; page-break-after: always;
  }}
  .cover-top {{ padding: 14mm 14mm 6mm 14mm; }}
  .cover-kicker {{
    display: inline-block; background: rgba(244,63,94,0.22); border: 1px solid rgba(251,113,133,0.65);
    color: #FECDD3; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 7.5pt; font-weight: 800;
    padding: 4px 13px; border-radius: 99px; margin-bottom: 9px; letter-spacing: 0.04em;
  }}
  .cover-title {{ font-size: 24.5pt; font-weight: 700; line-height: 1.18; margin-bottom: 6px; }}
  .cover-title span {{ color: #38BDF8; }}
  .cover-subtitle {{ font-size: 9.7pt; color: #CBD5E1; line-height: 1.48; max-width: 178mm; }}
  .cover-art-frame {{
    margin: 2mm 14mm 4mm 14mm; border-radius: 13px; overflow: hidden;
    border: 1.5px solid rgba(56,189,248,0.45); box-shadow: 0 18px 40px rgba(0,0,0,0.45);
  }}
  .cover-art {{ width: 100%; height: 100mm; object-fit: cover; display: block; }}
  .cover-kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; padding: 0 14mm; }}
  .ckpi {{
    background: rgba(255,255,255,0.08); border: 1px solid rgba(148,163,184,0.3);
    border-top: 3px solid #2DD4BF; border-radius: 9px; padding: 9px 10px;
  }}
  .ckpi-val {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 13.5pt; font-weight: 800; color: #5EEAD4; white-space: nowrap; }}
  .ckpi-lbl {{ font-size: 7.1pt; color: #E2E8F0; margin-top: 2px; }}
  .cover-pillars {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 7px; padding: 5mm 14mm 0 14mm; }}
  .cpil {{ background: rgba(4,28,44,0.75); border: 1px solid rgba(56,189,248,0.28); border-radius: 8px; padding: 6.5px 10px; font-size: 7.4pt; color: #E0F2FE; }}
  .cpil strong {{ color: #38BDF8; font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif; }}
  .cover-footer {{
    padding: 7mm 14mm 9mm 14mm; border-top: 1px solid rgba(148,163,184,0.25);
    display: flex; justify-content: space-between; font-size: 7.2pt; color: #94A3B8;
  }}

  /* HEADINGS & TABLES */
  .sec-hdr {{
    background: linear-gradient(120deg, #041C2C 0%, #0B3C5D 100%);
    color: #FFFFFF; padding: 7.5px 12px; border-radius: 9px; margin-bottom: 7px;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .sec-hdr h1 {{ font-size: 12.2pt; font-weight: 700; line-height: 1.24; }}
  .sec-badge {{
    background: #14B8A6; color: #041C2C; font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 6.6pt; font-weight: 800; padding: 3px 8px; border-radius: 99px; white-space: nowrap;
  }}
  .sub-h {{ font-size: 9pt; font-weight: 700; color: #0B3C5D; border-left: 3.5px solid #0891B2; padding-left: 7px; margin: 7px 0 4px 0; }}
  .lead-p {{ font-size: 7.7pt; color: #334155; margin-bottom: 6px; line-height: 1.44; }}

  table.std-tbl {{ width: 100%; border-collapse: collapse; font-size: 6.7pt; margin-bottom: 5px; }}
  table.std-tbl th {{ background: #0B3C5D; color: #FFFFFF; padding: 4px 5px; text-align: left; font-weight: 700; border: 0.5px solid #0B3C5D; }}
  table.std-tbl td {{ padding: 3.2px 5px; border: 0.5px solid #CBD5E1; vertical-align: middle; line-height: 1.32; }}
  table.std-tbl tr:nth-child(even) td {{ background: #F8FAFC; }}
  .idx-title {{ font-weight: 700; font-size: 7pt; color: #0F172A; line-height: 1.2; }}
  .idx-sub {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.9pt; color: #64748B; }}

  .pill-code {{ display: inline-block; color: #FFFFFF; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.4pt; font-weight: 800; padding: 1.8px 5.5px; border-radius: 5px; white-space: nowrap; }}
  .new-chip {{ display: inline-block; background: #BE123C; color: #FFFFFF; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.5pt; font-weight: 800; padding: 0.5px 4px; border-radius: 3px; vertical-align: middle; }}
  .sdg-chip {{ display: inline-block; border: 1px solid; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.8pt; font-weight: 800; padding: 1px 4px; border-radius: 4px; white-space: nowrap; }}
  .score-chip {{ display: inline-block; background: #FFF1F2; color: #BE123C; border: 1px solid #FECDD3; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.9pt; font-weight: 800; padding: 1px 4px; border-radius: 99px; white-space: nowrap; }}
  .sc-blue {{ background: #ECFDF5; color: #065F46; border-color: #6EE7B7; }}
  .dot-ok {{ background: #DCFCE7; color: #166534; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.7pt; font-weight: 800; padding: 1.5px 5px; border-radius: 99px; }}
  .dot-wait {{ background: #FEF3C7; color: #92400E; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.7pt; font-weight: 800; padding: 1.5px 5px; border-radius: 99px; }}
  .chg-badge {{ color: #FFFFFF; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.6pt; font-weight: 800; padding: 2px 5px; border-radius: 4px; white-space: nowrap; }}
  .src-chip {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6pt; font-weight: 700; color: #0E7490; }}
  .st-chip {{ background: #E0F2FE; color: #075985; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.7pt; font-weight: 800; padding: 1.5px 4.5px; border-radius: 4px; white-space: nowrap; }}
  .fail-cat {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.6pt; font-weight: 800; color: #B91C1C; margin-top: 1px; }}
  .nick-chip {{ display: inline-block; background: #E0F2FE; color: #075985; font-size: 6.6pt; font-weight: 700; padding: 1px 5px; border-radius: 4px; }}
  .time-chip {{ display: inline-block; background: #0B3C5D; color: #5EEAD4; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.3pt; font-weight: 800; padding: 2px 6px; border-radius: 4px; white-space: nowrap; }}

  .conf-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 5px; margin-top: 4px; }}
  .conf-card {{ background: #FEF2F2; border: 1px solid #FECACA; border-left: 3px solid #DC2626; border-radius: 5px; padding: 4.5px 7px; }}
  .conf-h {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.8pt; font-weight: 800; color: #991B1B; margin-bottom: 1px; }}
  .conf-card p {{ font-size: 6.5pt; color: #334155; line-height: 1.32; }}

  .an-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px; margin-bottom: 7px; }}
  .an-card {{ background: #F8FAFC; border: 1px solid #CBD5E1; border-left: 3.5px solid #0D9488; border-radius: 6px; padding: 5.5px 8px; }}
  .an-head {{ font-size: 7.9pt; font-weight: 700; color: #0F766E; margin-bottom: 2px; }}
  .an-card p {{ font-size: 7.2pt; color: #334155; line-height: 1.38; }}

  /* PROJECT PAGES */
  .proj-page-a {{ page-break-before: always; display: flex; flex-direction: column; gap: 6.2px; }}
  .proj-hero-bar {{ color: #FFFFFF; padding: 9px 12px; border-radius: 10px; }}
  .ph-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px; }}
  .ph-left {{ display: flex; gap: 5px; align-items: center; flex-wrap: wrap; }}
  .ph-code {{ background: #FFFFFF; color: #041C2C; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 8pt; font-weight: 800; padding: 1.5px 7px; border-radius: 5px; }}
  .ph-pillar {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.7pt; font-weight: 700; color: #FEF08A; }}
  .ph-sdg {{ background: rgba(255,255,255,0.18); border: 1px solid rgba(255,255,255,0.4); font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.3pt; font-weight: 700; padding: 1px 6px; border-radius: 99px; }}
  .ph-score {{ background: #F59E0B; color: #041C2C; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.8pt; font-weight: 800; padding: 2px 8px; border-radius: 99px; white-space: nowrap; }}
  .proj-hero-bar h2 {{ font-size: 13pt; font-weight: 700; line-height: 1.2; margin-bottom: 1.5px; }}
  .ph-en {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 7.2pt; color: #E2E8F0; margin-bottom: 5px; }}
  .ph-meta-row {{ display: flex; gap: 5px; flex-wrap: wrap; }}
  .pm-pill {{ background: rgba(4,28,44,0.45); border: 1px solid rgba(255,255,255,0.28); color: #FFFFFF; font-size: 6.4pt; padding: 1.5px 6.5px; border-radius: 99px; }}
  .pm-cost {{ background: #FFFFFF; color: #041C2C; font-weight: 700; border-color: #FFFFFF; }}

  /* GENUINE NANO BANANA 3 GALLERY */
  .gallery-wrap {{ display: grid; grid-template-columns: 1.48fr 1fr; gap: 6px; height: 88mm; }}
  .gal-hero, .gal-sub {{ position: relative; border-radius: 8px; overflow: hidden; border: 1px solid #CBD5E1; background: #0F172A; display: flex; flex-direction: column; }}
  .gal-side {{ display: grid; grid-template-rows: 1fr 1fr; gap: 6px; height: 88mm; }}
  .gal-hero img {{ width: 100%; height: 81.5mm; object-fit: cover; display: block; }}
  .gal-sub img {{ width: 100%; height: 35.8mm; object-fit: cover; display: block; }}
  .gal-cap {{ background: #041C2C; color: #E2E8F0; font-size: 6.1pt; padding: 2.5px 7px; display: block; flex: 1; }}
  .gal-tag {{ position: absolute; top: 5px; left: 5px; background: rgba(4,28,44,0.86); color: #5EEAD4; border: 1px solid rgba(94,234,212,0.55); font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.5pt; font-weight: 800; padding: 1.5px 5.5px; border-radius: 4px; }}
  .gal-tag-sub {{ color: #FDE68A; border-color: rgba(253,230,138,0.55); }}
  .gal-tag-eng {{ color: #BAE6FD; border-color: rgba(186,230,253,0.55); }}

  /* CLEAN NANO BANANA 3 QUEUE BLUEPRINT CARD (ZERO THREE.JS!) */
  .nb3-queue-wrap {{ border: 1.5px dashed; border-radius: 9px; overflow: hidden; background: #F8FBFE; }}
  .nb3-q-hdr {{ color: #FFFFFF; padding: 4px 10px; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.6pt; font-weight: 800; display: flex; justify-content: space-between; align-items: center; }}
  .nb3-q-pill {{ background: rgba(255,255,255,0.22); border-radius: 99px; padding: 1px 7px; font-size: 5.9pt; }}
  .nb3-q-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; padding: 7px 8px; }}
  .nb3-slot {{ background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; padding: 6px 7px; display: flex; flex-direction: column; gap: 3px; }}
  .nb3-slot-tag {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.7pt; font-weight: 800; color: #0B3C5D; }}
  .nb3-slot-icon {{ display: inline-block; width: fit-content; background: #041C2C; color: #5EEAD4; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6pt; font-weight: 800; padding: 1.5px 6px; border-radius: 4px; }}
  .nb3-ic2 {{ color: #FDE68A; }}
  .nb3-ic3 {{ color: #BAE6FD; }}
  .nb3-slot p {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.2pt; color: #334155; line-height: 1.32; }}
  .nb3-q-foot {{ background: #F1F5F9; color: #475569; font-size: 6pt; padding: 3px 9px; border-top: 0.5px solid #CBD5E1; }}

  .card {{ background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 7px; padding: 7px 9.5px; }}
  .c-head {{ font-size: 8.2pt; font-weight: 700; margin-bottom: 3px; line-height: 1.24; }}
  .c-body {{ font-size: 7.65pt; color: #1E293B; line-height: 1.44; }}
  .example-strip {{ margin-top: 4px; background: #FFFFFF; border: 1px dashed #0891B2; border-radius: 5px; padding: 4px 7px; font-size: 7.3pt; color: #0F172A; }}
  .two-col {{ display: grid; grid-template-columns: 0.94fr 1.06fr; gap: 6px; }}
  .two-col-eq {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }}
  .how-list {{ padding-left: 13px; font-size: 7.35pt; color: #1E293B; }}
  .how-list li {{ margin-bottom: 2.5px; line-height: 1.37; }}
  .comp-card {{ background: #EFF6FF; border-color: #BFDBFE; }}
  .biz-card {{ background: #F0FDF4; border-color: #86EFAC; }}
  .impact-banner {{ margin-top: 4px; background: #065F46; color: #ECFDF5; padding: 4px 8px; border-radius: 5px; font-size: 7.3pt; }}

  .proj-page-b {{ page-break-before: always; display: flex; flex-direction: column; gap: 6.5px; }}
  .pb-mini-hdr {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 4px; font-size: 8pt; color: #0F172A; }}
  .pb-cost-badge {{ border: 1.5px solid; padding: 2px 8px; border-radius: 99px; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 7.2pt; font-weight: 800; background: #FFFFFF; white-space: nowrap; }}
  .svg-wrap {{ line-height: 0; }}
  table.bom-tbl {{ width: 100%; border-collapse: collapse; font-size: 6.9pt; }}
  table.bom-tbl th {{ background: #0F172A; color: #FFFFFF; padding: 3.8px 5px; text-align: left; font-weight: 700; }}
  table.bom-tbl td {{ padding: 3.2px 5px; border: 0.5px solid #CBD5E1; vertical-align: middle; }}
  table.bom-tbl tr:nth-child(even) td {{ background: #F8FAFC; }}
  .bom-total-row td {{ background: #E0F2FE !important; border-top: 1.5px solid #0B3C5D !important; font-size: 7.3pt; }}
  .av-badge {{ display: inline-block; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.7pt; font-weight: 800; padding: 1.2px 4.5px; border-radius: 99px; white-space: nowrap; }}
  .av-online {{ background: #DCFCE7; color: #166534; }}
  .av-wholesale {{ background: #FEF3C7; color: #92400E; }}
  .av-diy {{ background: #EDE9FE; color: #5B21B6; }}
  .av-import {{ background: #FEE2E2; color: #991B1B; }}
  .av-local {{ background: #E0F2FE; color: #075985; }}

  .build-grid {{ display: flex; flex-direction: column; gap: 3.5px; }}
  .b-step {{ display: grid; grid-template-columns: 17px 1fr; gap: 6px; align-items: start; font-size: 7.35pt; line-height: 1.38; }}
  .b-no {{ width: 16px; height: 16px; border-radius: 99px; color: #FFFFFF; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 6.5pt; font-weight: 800; display: flex; align-items: center; justify-content: center; margin-top: 1px; }}
  .econ-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px; margin-top: 3px; }}
  .econ-grid div {{ background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 5px; padding: 3.5px 5.5px; font-size: 6.9pt; }}
  .econ-grid span {{ display: block; color: #64748B; font-size: 6pt; }}
  .econ-grid strong {{ color: #0B3C5D; font-size: 7.1pt; }}
  .callout-cyan {{ background: #ECFEFF; border: 1px solid #67E8F9; border-left: 3.5px solid #0891B2; border-radius: 6px; padding: 5.5px 8px; font-size: 7.1pt; color: #0E7490; line-height: 1.36; }}
  .callout-amber {{ background: #FFFBEB; border: 1px solid #FCD34D; border-left: 3.5px solid #D97706; border-radius: 6px; padding: 5.5px 8px; font-size: 7.1pt; color: #78350F; line-height: 1.36; }}

  /* TEAM NAMES V2 */
  .team-group {{ margin-bottom: 8px; }}
  .team-group-head {{ font-size: 8.3pt; font-weight: 700; padding-left: 7px; margin-bottom: 4px; }}
  .team-grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 5.5px; }}
  .team-card {{ background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 7px; padding: 5.5px 7px; }}
  .team-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 2px; }}
  .team-no {{ color: #FFFFFF; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.6pt; font-weight: 800; padding: 1px 4.5px; border-radius: 3px; }}
  .team-fit {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.4pt; color: #64748B; font-weight: 700; }}
  .team-en {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 10.6pt; font-weight: 800; color: #041C2C; line-height: 1.15; }}
  .team-bn {{ font-size: 6.4pt; color: #0891B2; font-weight: 600; margin-bottom: 1.5px; }}
  .team-tag {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 5.9pt; color: #475569; font-style: italic; line-height: 1.28; }}
  .top5-grid {{ display: grid; grid-template-columns: 1fr; gap: 4.5px; margin-top: 4px; }}
  .top5-item {{ background: #F0F9FF; border: 1px solid #BAE6FD; border-left: 4px solid #0B3C5D; border-radius: 6px; padding: 5px 8px; }}
  .top5-name {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 9pt; font-weight: 800; color: #0B3C5D; }}
  .top5-item p {{ font-size: 7.2pt; color: #334155; }}
  .gloss-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 5.5px; }}
  .gloss-card {{ background: #F8FAFC; border: 1px solid #CBD5E1; border-top: 2.5px solid #0891B2; border-radius: 6px; padding: 5.5px 7.5px; }}
  .gloss-term {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 7.6pt; font-weight: 800; color: #0B3C5D; margin-bottom: 1.5px; }}
  .gloss-card p {{ font-size: 7.1pt; color: #334155; line-height: 1.36; }}
</style>
</head>
<body>

  <!-- PAGE 1: COVER -->
  <section class="cover-page">
    <div class="cover-top">
      <div class="cover-kicker">V2 GOATED STRESS-TESTED EDITION • 148 PAGES OF DEEP RESEARCH • SDG 14</div>
      <div class="cover-title">লাইফ বিলো ওয়াটার <span>V2</span>: আল্ট্রা স্ট্রেস-টেস্টেড<br/><span>20টি</span> ফিশারিজ ও ওশান টেক ব্লুপ্রিন্ট</div>
      <div class="cover-subtitle">
        99 পৃষ্ঠার বাংলাদেশ প্রবলেম ইন্টেলিজেন্স + 49 পৃষ্ঠার গ্লোবাল কম্পিটিটিভ রিপোর্ট দিয়ে যাচাইকৃত!
        4টি দুর্বল প্রজেক্ট বাদ দিয়ে নতুন 4টি গেম-চেঞ্জার যুক্ত, eFishery-সহ 12টি ব্যর্থতার শিক্ষা,
        সকল Three.js মডেল ডিলিট করে শুধু Nano Banana 3 ইমেজ আর্কিটেকচার এবং 32টি রিয়েল নন-স্লপ ব্র্যান্ড নেম!
      </div>
    </div>
    <div class="cover-art-frame">{cover_img_html}</div>
    <div class="cover-kpis">
      <div class="ckpi"><div class="ckpi-val">148 pp</div><div class="ckpi-lbl">2টি ডিপ রিসার্চ PDF অডিটেড</div></div>
      <div class="ckpi"><div class="ckpi-val">20 + 5</div><div class="ckpi-lbl">টপ V2 প্রজেক্ট + রিজার্ভ আইডিয়া</div></div>
      <div class="ckpi"><div class="ckpi-val">{gen_count} / 61</div><div class="ckpi-lbl">NB3 রেডি (বাকি {pending_shots} ~23:59!)</div></div>
      <div class="ckpi"><div class="ckpi-val">32</div><div class="ckpi-lbl">নন-স্লপ হিউম্যান ব্র্যান্ড নেম</div></div>
    </div>
    <div class="cover-pillars">
      <div class="cpil"><strong>Pillar 1 (G-01 - G-04) — NEW!:</strong> AquaPatho WSSV/EHP টেস্ট, ডিজিটাল VGF লেজার, ঘূর্ণিঝড় ঘের-গার্ড ও ভ্যানামেই কিট</div>
      <div class="cpil"><strong>Pillar 2 (G-05 - G-08):</strong> অফলাইন AquaGuard, Anti-eFishery AcuSense ফিডার, SluiceLock ও গলদা-রেনু ইনকিউবেটর</div>
      <div class="cpil"><strong>Pillar 3 (G-09 - G-12):</strong> চর-সোনার B2G, মাঝি AIS/Fog ব্ল্যাক-বক্স, শুশুক পটেড পিংগার ও জাটকা-গার্ড+VGF</div>
      <div class="cpil"><strong>Pillar 4-5 (G-13 - G-20):</strong> ধারা হটস্পট বুম, Bureo জাল বাই-ব্যাক, মাইক্রোপ্লাস্টিক, ম্যানগ্রোভ, ড্রাইলাইন ও কাইটোসান</div>
    </div>
    <div class="cover-footer">
      <span>Hult Prize 2026 • Stress-Tested Against Real T1-T4 Data &amp; 12 Global Post-Mortems</span>
      <span>Hind Siliguri + Plus Jakarta Sans • All Numbers Bold &amp; English • Zero AI-Slop</span>
    </div>
  </section>

  <!-- PAGE 2: MASTER V2 INDEX -->
  <section id="sec-index">
    <div class="sec-hdr">
      <h1>মাস্টার V2 ইনডেক্স: স্ট্রেস-টেস্টেড সেরা 20টি প্রজেক্ট (G-01 থেকে G-20)</h1>
      <span class="sec-badge">GOATED TOP 20</span>
    </div>
    <p class="lead-p">
      V1-এর 4টি দুর্বল/অবাস্তব আইডিয়া (Biofloc W-03, Hobby ROV W-06, Gas Sniffer W-05, Oil Boat W-15) বাদ দিয়ে
      <strong>4টি উচ্চ-প্রমাণিত চ্যাম্পিয়ন (G-01 - G-04)</strong> যুক্ত করা হয়েছে! যেগুলোতে <code>NB3</code> লেখা সেগুলোতে আসল Nano Banana 3 ইমেজ আছে;
      বাকিগুলো <code>QUEUE</code> (মডেল কোটা ~23:59 BD Time এ রিসেট হবে — কোনো Three.js রেন্ডার রাখা হয়নি!)।
    </p>
    <table class="std-tbl" style="font-size:6.55pt;">
      <thead>
        <tr>
          <th style="width:38px;">Code</th>
          <th>প্রজেক্টের নাম (বাংলা ও English)</th>
          <th class="c" style="width:72px;">SDG 14</th>
          <th class="c" style="width:46px;">Sev</th>
          <th class="c" style="width:52px;">Score</th>
          <th class="c" style="width:42px;">Image</th>
          <th class="r" style="width:66px;">Proto BOM</th>
        </tr>
      </thead>
      <tbody>{''.join(idx_rows)}</tbody>
    </table>
    <div class="callout-amber" style="margin-top:5px;">
      <strong>গুরুত্বপূর্ণ সততা নোট (BOM *):</strong> <code>*</code> চিহ্নিত প্রজেক্টগুলোতে রিএজেন্ট বা বিদ্যমান ফোন/ট্যাবলেট আলাদা কোটযোগ্য।
      এবং <strong>সকল BD চাষি/ক্রেতার সর্বোচ্চ WTP = <code>DATA_GAP</code></strong> — কোনো অনুমান করা সংখ্যা বসানো হয়নি!
    </div>
  </section>

  <!-- PAGE 3: ULTRA STRESS-TEST CHANGELOG -->
  <section class="page-break" id="sec-stress">
    <div class="sec-hdr">
      <h1>আল্ট্রা স্ট্রেস-টেস্ট রিপোর্ট: V1-এ কী ভুল ছিল ও V2-তে কী বদলেছে!</h1>
      <span class="sec-badge">STRESS TEST LOG</span>
    </div>
    <p class="lead-p">
      আপনার দেওয়া <strong>99 পৃষ্ঠার BD Problems PDF</strong> ও <strong>49 পৃষ্ঠার Global Projects PDF</strong> দিয়ে V1-এর প্রতিটি তথ্য,
      ইঞ্জিনিয়ারিং দাবি ও বিজনেস মডেল নিষ্ঠুরভাবে পরীক্ষা করা হয়েছে — এখানে সম্পূর্ণ পরিবর্তন তালিকা:
    </p>
    <table class="std-tbl" style="font-size:6.9pt;">
      <thead>
        <tr>
          <th class="c" style="width:84px;">Action</th>
          <th style="width:142px;">V1 দাবি / প্রজেক্ট</th>
          <th>স্ট্রেস-টেস্টে ধরা পড়া মারাত্মক ত্রুটি</th>
          <th>V2-এর নির্ভুল সমাধান</th>
        </tr>
      </thead>
      <tbody>{chg_rows}</tbody>
    </table>
    <div class="callout-cyan" style="margin-top:7px;">
      <strong>3D ইমেজ নীতি আপডেট (আপনার নির্দেশ অনুযায়ী!):</strong> V1-এর <strong>সমস্ত 49টি Three.js WebGL 3D CAD PNG ডিলিট করা হয়েছে!</strong>
      শুধু আসল <strong>Nano Banana 3</strong> এর 12টি (7টি সক্রিয়: <code>COVER_hero</code>, <code>G-05</code> 3/3, <code>G-06</code> 3/3 + 5টি আর্কাইভে) রাখা হয়েছে।
      বাকি <strong>{pending_shots}টি</strong> শটের নির্ভুল প্রম্পট <code>prompts/NANO_BANANA_3_V2_SHOT_MANIFEST.json</code> এ রেডি — <strong>23:59 BD Time</strong> এ কোটা রিসেট হলেই সব জেনারেট হবে!
    </div>
  </section>

  <!-- PAGE 4: VERIFIED DASHBOARD & CONFLICTS -->
  <section class="page-break" id="sec-dash">
    <div class="sec-hdr">
      <h1>যাচাইকৃত বাংলাদেশ ড্যাশবোর্ড (T1-T4) ও Retracted / Typo ফায়ারওয়াল</h1>
      <span class="sec-badge">VERIFIED DATA</span>
    </div>
    <table class="std-tbl" style="font-size:6.6pt;">
      <thead>
        <tr>
          <th style="width:125px;">ইনডিকেটর</th>
          <th>যাচাইকৃত মান ও একক</th>
          <th class="c" style="width:58px;">Year / FY</th>
          <th style="width:130px;">Tier ও উৎস</th>
        </tr>
      </thead>
      <tbody>{dash_rows}</tbody>
    </table>

    <div class="sub-h">সতর্কতা: যে ভুল তথ্য ও Retracted পেপার কখনোই পিচে বলবেন না!</div>
    <div class="conf-grid">{conf_cards}</div>
  </section>

  <!-- PAGE 5: FAILURE POST-MORTEMS & BD ECOSYSTEM -->
  <section class="page-break" id="sec-failures">
    <div class="sec-hdr">
      <h1>12টি ব্যর্থতার পোস্ট-মর্টেম (eFishery সহ!) ও বাংলাদেশ ইকোসিস্টেম অডিট</h1>
      <span class="sec-badge">COMPETITIVE INTEL</span>
    </div>
    <table class="std-tbl" style="font-size:6.25pt;">
      <thead>
        <tr>
          <th style="width:128px;">কোম্পানি / প্রজেক্ট ও ধরন</th>
          <th>কী হয়েছিল (Verified Facts)</th>
          <th style="width:155px;">আমাদের V2-এর শিক্ষা</th>
        </tr>
      </thead>
      <tbody>{fail_rows}</tbody>
    </table>

    <div class="sub-h">বাংলাদেশের বর্তমান ইকোসিস্টেম (6টি যাচাইকৃত এন্টিটি)</div>
    <table class="std-tbl" style="font-size:6.2pt;">
      <thead>
        <tr>
          <th style="width:132px;">প্রতিষ্ঠান ও অবস্থান</th>
          <th class="c" style="width:74px;">Status / TRL</th>
          <th>সক্ষমতা ও মূল্য</th>
          <th style="width:138px;">ফাঁকা জায়গা / সীমা</th>
        </tr>
      </thead>
      <tbody>{bd_eco_rows}</tbody>
    </table>
  </section>

  <!-- PAGE 6: BEGINNER GUIDE 1/3 -->
  <section class="page-break" id="sec-primer-1">
    <div class="sec-hdr">
      <h1>জিরো-টু-হিরো গাইড (1/3): Hult Prize, SDG 14 ও আসল BD চিত্র</h1>
      <span class="sec-badge">BEGINNER GUIDE</span>
    </div>
    <p class="lead-p">
      <strong>Hult Prize</strong> হলো শিক্ষার্থীদের 'নোবেল প্রাইজ' — <strong>US$ 1,000,000</strong> সীড ফান্ড! তবে মনে রাখুন:
      এটি দান/NGO প্রতিযোগিতা নয় — এমন বিজনেস বানাতে হবে যা <strong>সমুদ্র ও মাছ বাঁচিয়ে নিজেও লাভজনক ও অডিট-প্রুফ (Anti-eFishery!)</strong> হয়।
    </p>
    {build_bd_fisheries_chart_svg()}
    <div class="sub-h">ওপেন-সোর্স ব্লুপ্রিন্ট ও পেটেন্ট (FTO) ভল্ট — যা আমরা ব্যবহার/এড়িয়ে চলব!</div>
    <table class="std-tbl" style="font-size:6.85pt;">
      <thead>
        <tr>
          <th style="width:140px;">রেপো / পেটেন্ট</th>
          <th class="c" style="width:110px;">ম্যাপিং</th>
          <th class="c" style="width:102px;">লাইসেন্স / FTO</th>
          <th>কী শিখব / কী এড়াবো</th>
        </tr>
      </thead>
      <tbody>{oss_rows}</tbody>
    </table>
    <div class="callout-cyan" style="margin-top:6px;">
      <strong>একদম সৎ নোট (50.18L MT বুমের আড়ালের সংকট!):</strong> মাছ উৎপাদন বাড়লেও আর্টিসানাল সামুদ্রিক শিকার <strong>-21%</strong>,
      ইলিশ 8 বছরের সর্বনিম্ন (<strong>5.00L MT</strong>) এবং চিংড়ি রপ্তানি <strong>$529M -&gt; &lt;$300M</strong> নেমেছে — এটাই আমাদের আসল Hult Prize সুযোগ!
    </div>
  </section>

  <!-- PAGE 7: BEGINNER GUIDE 2/3 -->
  <section class="page-break" id="sec-primer-2">
    <div class="sec-hdr">
      <h1>জিরো-টু-হিরো গাইড (2/3): 5 মিনিটে রোবোটিক্স (মানুষের শরীরের উদাহরণে!)</h1>
      <span class="sec-badge">ROBOTICS 101</span>
    </div>
    {build_robotics_body_analogy_svg()}
    <div class="sub-h">মূল 10টি সেন্সর ও 2026 BD আনুমানিক বাজারদর (সহজ ভাষায়)</div>
    <table class="std-tbl" style="font-size:6.95pt;">
      <thead>
        <tr>
          <th style="width:142px;">সেন্সরের নাম</th>
          <th style="width:105px;">ডাকনাম</th>
          <th>কী কাজ করে ও সহজ উদাহরণ</th>
          <th class="r" style="width:82px;">2026 BD দাম</th>
        </tr>
      </thead>
      <tbody>{sensor_rows}</tbody>
    </table>
  </section>

  <!-- PAGE 8: BEGINNER GUIDE 3/3 -->
  <section class="page-break" id="sec-primer-3">
    <div class="sec-hdr">
      <h1>জিরো-টু-হিরো গাইড (3/3): পানির বিজ্ঞান, ওয়াটারপ্রুফিং ও মাঠ-নিরাপত্তা</h1>
      <span class="sec-badge">WATER &amp; SAFETY</span>
    </div>
    {build_water_safe_ranges_svg()}
    <div class="sub-h">দৈনন্দিন উদাহরণে 8টি জরুরি ফিশারিজ ও সমুদ্র-বিজ্ঞানের শব্দ</div>
    <div class="an-grid">{water_cards}</div>
    {build_waterproofing_buoyancy_svg()}
    <div class="callout-amber" style="margin-top:5px;">
      <strong>ফিল্ড-সার্ভাইভাল নিয়ম (Apr-Oct মনসুন টেস্ট!):</strong> প্রতিটি পাইলটকে অবশ্যই <strong>চুরি অ্যালার্ম, প্রোব বায়োফাউলিং পরিষ্কার, নোনা-বাতাস সিলিং ও টানা মেঘলা দিনে ব্যাটারি ব্যাকআপ</strong> পরীক্ষা পাস করতে হবে!
    </div>
  </section>

  <!-- 40 PAGES: 20 GOATED PROJECTS (2 PAGES EACH) -->
  {''.join(proj_sections)}

  <!-- PAGE 49: RESERVE 5 & TOP BD PARTNERS -->
  <section class="page-break" id="sec-reserve">
    <div class="sec-hdr">
      <h1>রিজার্ভ 5টি শক্তিশালী আইডিয়া (W-26..W-35) ও সেরা বাংলাদেশ পার্টনার/ল্যাব</h1>
      <span class="sec-badge">NEXT-UP &amp; LOIs</span>
    </div>
    <p class="lead-p">টপ 20 এর বাইরেও ডিপ রিসার্চ থেকে পাওয়া 5টি দারুণ সুযোগ যা অ্যাড-অন বা ব্যাকআপ প্রজেক্ট হিসেবে ব্যবহার করা যাবে:</p>
    <table class="std-tbl" style="font-size:7pt;">
      <thead>
        <tr><th class="c" style="width:46px;">Code</th><th style="width:205px;">রিজার্ভ আইডিয়া</th><th class="c" style="width:62px;">Score</th><th>কেন গুরুত্বপূর্ণ?</th></tr>
      </thead>
      <tbody>{res_rows}</tbody>
    </table>
    <div class="sub-h" style="margin-top:9px;">পাইলট, ল্যাব ভ্যালিডেশন ও LOI-র জন্য যাচাইকৃত বাংলাদেশ গবেষক ও সংস্থা</div>
    <table class="std-tbl" style="font-size:7pt;">
      <thead>
        <tr><th style="width:175px;">সংস্থা / ল্যাব</th><th style="width:180px;">নাম / লোকেশন</th><th>কোন প্রজেক্টে সাহায্য করবেন?</th></tr>
      </thead>
      <tbody>{part_rows}</tbody>
    </table>
    <div class="callout-cyan" style="margin-top:7px;">
      <strong>Hult Prize কম্বো সুপার-প্যাক (Global $1M Winning Stacks!):</strong>
      (1) <strong>Clear Gill Stack:</strong> <code>G-01 + G-04 + G-05 + G-17</code> (Shrimp Biosecurity OS) •
      (2) <strong>Majhi Stack:</strong> <code>G-02 + G-10 + G-12</code> (Fisher Safety + Digital VGF + Legal Hilsa) •
      (3) <strong>Shellwork Stack:</strong> <code>G-19 + W-31 + G-06</code> (Enzymatic Chitosan + Anti-CH4 Feed)!
    </div>
  </section>

  <!-- PAGES 50-51: 32 NON-SLOP BRAND NAMES -->
  <section class="page-break" id="sec-names">
    <div class="sec-hdr">
      <h1>32টি রিয়েল নন-স্লপ ব্র্যান্ড নেম (Zero AI-Slop, Founder-Crafted!)</h1>
      <span class="sec-badge">32 REAL NAMES</span>
    </div>
    <p class="lead-p">
      V1-এর AI-slop নামগুলো (<code>AquaNova</code>, <code>HydroHive</code>, <code>OceaNix</code>, <code>PaniX</code>, <code>MatsyaAI</code>) <strong>সম্পূর্ণ বাদ দেওয়া হয়েছে!</strong>
      এখানে <strong>Stripe, Patagonia, Bureo, Chaldal</strong>-এর মতো সাদামাটা, আত্মবিশ্বাসী, মানুষের মুখে ঘোরা <strong>32টি</strong> আসল নাম:
    </p>
    {''.join(team_blocks[:2])}
  </section>

  <section class="page-break">
    {''.join(team_blocks[2:])}
    <div class="sub-h">জাজদের সামনে সবচেয়ে মনে রাখার মতো Top 5 Finalist Picks</div>
    <div class="top5-grid">{top5_html}</div>
  </section>

  <!-- PAGE 52: V2 PITCH PLAYBOOK & FUNDING -->
  <section class="page-break" id="sec-pitch">
    <div class="sec-hdr">
      <h1>Hult Prize 4-মিনিট পিচ প্লেবুক (V2 Anti-eFishery!) ও ফান্ডিং পথ</h1>
      <span class="sec-badge">WINNING PITCH</span>
    </div>
    {build_hult_pitch_timeline_svg()}
    <div class="sub-h">মিনিট-বাই-মিনিট V2 স্ক্রিপ্ট টেমপ্লেট (সৎ ডেটা + প্রমাণিত পাইলট!)</div>
    <table class="std-tbl" style="font-size:6.9pt;">
      <thead><tr><th class="c" style="width:74px;">Time</th><th style="width:128px;">Beat</th><th>কী বলবেন</th></tr></thead>
      <tbody>{pitch_rows}</tbody>
    </table>
    <div class="sub-h">বাংলাদেশে ফান্ডিং ও পাইলটের 5টি যাচাইকৃত পথ</div>
    <table class="std-tbl" style="font-size:6.9pt;">
      <thead><tr><th style="width:168px;">প্রোগ্রাম</th><th style="width:132px;">ফান্ড/সুবিধা</th><th>কীভাবে পাবেন?</th></tr></thead>
      <tbody>{funding_rows}</tbody>
    </table>
  </section>

  <!-- PAGE 53: BD HARDWARE DIRECTORY & GLOSSARY -->
  <section class="page-break" id="sec-gloss">
    <div class="sec-hdr">
      <h1>BD হার্ডওয়্যার মার্কেট ডিরেক্টরি ও V2 টেকনিক্যাল ডিকশনারি (Glossary)</h1>
      <span class="sec-badge">BD GUIDE &amp; GLOSSARY</span>
    </div>
    <table class="std-tbl" style="font-size:7pt;">
      <thead><tr><th style="width:162px;">মার্কেট / অনলাইন শপ</th><th>কী পাওয়া যায় ও 2026 দাম</th><th style="width:140px;">কেন সেরা?</th></tr></thead>
      <tbody>{market_rows}</tbody>
    </table>
    <div class="sub-h">সব নতুন টেকনিক্যাল ও বিজনেস শব্দের সহজ বাংলা অর্থ</div>
    <div class="gloss-grid">{gloss_cards}</div>
    <div class="card" style="margin-top:8px;background:linear-gradient(125deg,#041C2C,#0B3C5D);color:#FFFFFF;border:none;padding:9px 13px;">
      <div style="font-size:10pt;font-weight:700;color:#5EEAD4;margin-bottom:2px;">শেষ কথা — সততাই আপনার সবচেয়ে বড় সুপারপাওয়ার!</div>
      <p style="font-size:7.6pt;color:#E2E8F0;line-height:1.45;">
        বেশিরভাগ টিম বানানো সংখ্যা বলে ধরা পড়ে যায়। আপনি <strong>সৎ <code>DATA_GAP</code>, আসল <code>T1-T4</code> উৎস, eFishery-এর শিক্ষা,
        ও পরিষ্কার <code>Pilot-First</code> পরিকল্পনা</strong> নিয়ে মঞ্চে উঠবেন — জাজরা তখনই বুঝবেন আপনারা সিরিয়াস ফাউন্ডার। Best of luck for Hult Prize 2026!
      </p>
    </div>
  </section>

</body>
</html>"""

    final_html = wrap_english_bold_numbers(raw_html)
    # Hard verification gates!
    if BN_DIGIT_RE.findall(final_html):
        raise ValueError("Leaked Bengali digit found!")
    body_only = re.sub(r"<style[\s\S]*?</style>", "", final_html)
    raw_md = re.findall(r"\*\*[^*\n]+\*\*", body_only)
    if raw_md:
        raise ValueError(f"Raw markdown ** tokens found: {raw_md[:5]}")
    dev = re.findall(r"[\u0900-\u0963\u0966-\u097F]+", body_only)
    if dev:
        raise ValueError(f"Stray Devanagari letters found: {dev[:5]}")
    return final_html


def render_pdf():
    t0 = time.time()
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    full_html = build_html()

    marker = "<!-- PAGE 2: MASTER V2 INDEX -->"
    head_part = full_html.split("<body>")[0] + "<body>"
    cover_part = full_html.split("<body>")[1].split(marker)[0]
    body_part = marker + full_html.split(marker)[1]

    cov_h = TMP_DIR / "_v2_cov.html"
    bod_h = TMP_DIR / "_v2_bod.html"
    cov_p = TMP_DIR / "_v2_cov.pdf"
    bod_p = TMP_DIR / "_v2_bod.pdf"

    cov_h.write_text(head_part + cover_part + "\n</body></html>", encoding="utf-8")
    bod_h.write_text(head_part + '<div style="height:10mm;page-break-after:always;">&nbsp;</div>\n' + body_part, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.goto(cov_h.as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.pdf(path=str(cov_p), format="A4", print_background=True, prefer_css_page_size=True, display_header_footer=False)

        page.goto(bod_h.as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        hdr = (
            '<div style="width:100%;font-family:\'Plus Jakarta Sans\',sans-serif;font-size:6.1pt;'
            'color:#0B3C5D;padding:0 9.5mm;border-bottom:0.6pt solid #CBD5E1;padding-bottom:2px;'
            'display:flex;justify-content:space-between;">'
            '<span><strong>HULT PRIZE 2026 — V2 GOATED</strong> • Life Below Water (Stress-Tested w/ <strong>148</strong> pp Deep Research)</span>'
            '<span style="color:#BE123C;font-weight:800;">Zero AI-Slop • Simplified Bangla</span></div>'
        )
        ftr = (
            '<div style="width:100%;font-family:\'Plus Jakarta Sans\',sans-serif;font-size:6.1pt;'
            'color:#64748B;padding:0 9.5mm;border-top:0.6pt solid #CBD5E1;padding-top:2px;'
            'display:flex;justify-content:space-between;">'
            '<span>Verified <strong>T1-T4</strong> • <strong>12</strong> Post-Mortems • <strong>32</strong> Real Brand Names • Nano Banana <strong>3</strong> Architecture</span>'
            '<span style="color:#0B3C5D;font-weight:800;">Page <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'
        )
        page.pdf(path=str(bod_p), format="A4", print_background=True, prefer_css_page_size=True, display_header_footer=True, header_template=hdr, footer_template=ftr)
        browser.close()

    cov_h.unlink(missing_ok=True)
    bod_h.unlink(missing_ok=True)

    cov_doc = fitz.open(str(cov_p))
    doc = fitz.open(str(bod_p))
    doc.delete_page(0)
    doc.insert_pdf(cov_doc, from_page=0, to_page=0, start_at=0)
    cov_doc.close()
    cov_p.unlink(missing_ok=True)

    total_pages = len(doc)
    bn_leaks = 0
    targets = {}
    for pno in range(total_pages):
        txt = doc[pno].get_text("text")
        bn_leaks += len(BN_DIGIT_RE.findall(txt))
        norm = " ".join(txt.split())
        if "মাস্টার V2 ইনডেক্স:" in norm and "index" not in targets:
            targets["index"] = pno + 1
        if "আল্ট্রা স্ট্রেস-টেস্ট রিপোর্ট:" in norm and "stress" not in targets:
            targets["stress"] = pno + 1
        if "যাচাইকৃত বাংলাদেশ ড্যাশবোর্ড" in norm and "dash" not in targets:
            targets["dash"] = pno + 1
        if "12টি ব্যর্থতার পোস্ট-মর্টেম" in norm and "fail" not in targets:
            targets["fail"] = pno + 1
        if "জিরো-টু-হিরো গাইড (1/3)" in norm and "primer1" not in targets:
            targets["primer1"] = pno + 1
        if "রিজার্ভ 5টি শক্তিশালী আইডিয়া" in norm and "reserve" not in targets:
            targets["reserve"] = pno + 1
        if "32টি রিয়েল নন-স্লপ ব্র্যান্ড নেম" in norm and "names" not in targets:
            targets["names"] = pno + 1
        if "Hult Prize 4-মিনিট পিচ প্লেবুক" in norm and "pitch" not in targets:
            targets["pitch"] = pno + 1
        if "BD হার্ডওয়্যার মার্কেট ডিরেক্টরি" in norm and "gloss" not in targets:
            targets["gloss"] = pno + 1
        for pr in ALL_PROJECTS:
            pk = f"proj_{pr['code']}"
            if pk not in targets and "1. একদম সহজ ভাষায় এটা কী? (Zero-Jargon Bangla" in norm and pr["title_en"][:28] in norm:
                targets[pk] = pno + 1

    proj_pages = [(pr["code"], targets.get(f"proj_{pr['code']}")) for pr in ALL_PROJECTS]
    spills = []
    for i, (code, pg) in enumerate(proj_pages):
        if pg is None:
            spills.append((code, "NOT_FOUND"))
            continue
        nxt = proj_pages[i + 1][1] if i + 1 < len(proj_pages) else targets.get("reserve")
        if nxt and nxt - pg != 2:
            spills.append((code, f"start={pg}, next={nxt}, diff={nxt-pg}"))

    print(f"V2 Total pages: {total_pages} | Bengali digits leaked: {bn_leaks}")
    print(f"Projects mapped: {sum(1 for _, pg in proj_pages if pg)} / 20 | Page-fit spills: {spills}")

    toc = [[1, "Cover — V2 GOATED Stress-Tested Blueprint", 1]]
    for key, lbl in [
        ("index", "Master V2 Index (G-01 to G-20)"),
        ("stress", "Ultra Stress-Test Changelog (Cuts & Fixes)"),
        ("dash", "Verified BD Dashboard & Retracted Firewall"),
        ("fail", "12 Failure Post-Mortems & BD Ecosystem"),
        ("primer1", "Zero-to-Hero Beginner Guide (1-3)"),
    ]:
        if key in targets:
            toc.append([1, lbl, targets[key]])
    seen_pil = set()
    for pr in ALL_PROJECTS:
        ppg = targets.get(f"proj_{pr['code']}", 1)
        if pr["pillar"] not in seen_pil:
            seen_pil.add(pr["pillar"])
            toc.append([1, pr["pillar"], ppg])
        toc.append([2, f"{pr['code']}: {pr['title_en']}", ppg])
    for key, lbl in [
        ("reserve", "Reserve 5 Ideas & Top BD Partners"),
        ("names", "32 Non-Slop Real Brand Names"),
        ("pitch", "4-Min Pitch Playbook & Funding"),
        ("gloss", "BD Hardware Directory & Glossary"),
    ]:
        if key in targets:
            toc.append([1, lbl, targets[key]])

    doc.set_toc(toc)
    doc.subset_fonts()
    doc.save(str(PDF_OUT), garbage=4, deflate=True)
    doc.close()
    bod_p.unlink(missing_ok=True)
    print(f"[SUCCESS] Saved {PDF_OUT} ({total_pages} pp, {PDF_OUT.stat().st_size/1024/1024:.2f} MB) in {time.time()-t0:.2f}s")


if __name__ == "__main__":
    render_pdf()
