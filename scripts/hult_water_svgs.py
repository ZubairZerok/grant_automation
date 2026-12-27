"""
scripts/hult_water_svgs.py
==========================
100% Accurate Vector SVG Engineering Diagrams & Visual Infographics for:
  - Beginner Primer: Human-Body Analogy for Robotics, Water Chemistry Gauges,
    IP68 Waterproofing & Buoyancy Physics, BD Fisheries Crisis Chart,
    Hult Prize 4-Minute Pitch Timeline.
  - Project-Specific Engineering Wiring, Signal Flow & Dimension Diagrams
    for ALL 20 projects (W-01 through W-20), matching exact BOM pins & voltages!

NOTE: ALL digits MUST be English (0-9). Fonts: Plus Jakarta Sans + Hind Siliguri.
"""

from __future__ import annotations
import html


def _esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def build_bd_fisheries_chart_svg() -> str:
    """Verified Bangladesh Fisheries Production Mix (DoF FY 2023-24: 5.018M MT)."""
    return """
<svg viewBox="0 0 700 205" width="100%" xmlns="http://www.w3.org/2000/svg"
     style="font-family:'Plus Jakarta Sans','Hind Siliguri',sans-serif;background:#FFFFFF;border:1px solid #CBD5E1;border-radius:10px;">
  <rect x="0" y="0" width="700" height="34" rx="10" fill="#0B3C5D"/>
  <rect x="0" y="18" width="700" height="16" fill="#0B3C5D"/>
  <text x="16" y="22" font-size="11" font-weight="800" fill="#FFFFFF">Bangladesh Fisheries Production Breakdown (DoF FY 2023-24: 5.018 Million MT Total)</text>

  <!-- Stacked Horizontal Bar -->
  <rect x="20" y="54" width="392" height="34" rx="6" fill="#0891B2"/>
  <text x="216" y="75" text-anchor="middle" font-size="11" font-weight="800" fill="#FFFFFF">Inland Aquaculture: 59.34% (2.97M MT)</text>

  <rect x="415" y="54" width="186" height="34" rx="6" fill="#14B8A6"/>
  <text x="508" y="75" text-anchor="middle" font-size="10.2" font-weight="800" fill="#FFFFFF">Inland Capture: 28.13%</text>

  <rect x="604" y="54" width="76" height="34" rx="6" fill="#F59E0B"/>
  <text x="642" y="69" text-anchor="middle" font-size="7.3" font-weight="800" fill="#041C2C">Marine</text>
  <text x="642" y="81" text-anchor="middle" font-size="8.6" font-weight="800" fill="#041C2C">12.53%</text>

  <!-- 4 Mini Impact Bars Below -->
  <g transform="translate(20,108)">
    <rect x="0" y="0" width="155" height="78" rx="8" fill="#F0F9FF" stroke="#BAE6FD"/>
    <text x="12" y="22" font-size="18" font-weight="800" fill="#0B3C5D">60%+</text>
    <text x="12" y="39" font-size="8.7" font-weight="700" fill="#0369A1">Animal Protein Share</text>
    <text x="12" y="54" font-size="8" fill="#334155">বাংলাদেশের মানুষের প্রাণিজ</text>
    <text x="12" y="66" font-size="8" fill="#334155">আমিষের প্রধান উৎস মাছ</text>
  </g>
  <g transform="translate(188,108)">
    <rect x="0" y="0" width="155" height="78" rx="8" fill="#FEF2F2" stroke="#FECACA"/>
    <text x="12" y="22" font-size="18" font-weight="800" fill="#B91C1C">977,000 t</text>
    <text x="12" y="39" font-size="8.7" font-weight="700" fill="#991B1B">Plastic Waste / Year</text>
    <text x="12" y="54" font-size="8" fill="#334155">World Bank 2021 অনুযায়ী</text>
    <text x="12" y="66" font-size="7.8" fill="#334155">31% nat'l / 37.2% Dhaka recyc.</text>
  </g>
  <g transform="translate(356,108)">
    <rect x="0" y="0" width="155" height="78" rx="8" fill="#FFFBEB" stroke="#FDE68A"/>
    <text x="12" y="22" font-size="16" font-weight="800" fill="#B45309">-20.3% YoY</text>
    <text x="12" y="39" font-size="8.7" font-weight="700" fill="#92400E">Shrimp Export Slump</text>
    <text x="12" y="54" font-size="7.8" fill="#334155">BB BOP Jul-Oct FY26-27;</text>
    <text x="12" y="66" font-size="7.8" fill="#334155">$529M -&gt; &lt;$300M (vs FY16)</text>
  </g>
  <g transform="translate(524,108)">
    <rect x="0" y="0" width="156" height="78" rx="8" fill="#ECFDF5" stroke="#A7F3D0"/>
    <text x="12" y="22" font-size="16" font-weight="800" fill="#047857">5.00L MT</text>
    <text x="12" y="39" font-size="8.7" font-weight="700" fill="#065F46">Hilsa 8-Year Low</text>
    <text x="12" y="54" font-size="7.8" fill="#334155">FY24-25 (-12.43% vs 5.71L)</text>
    <text x="12" y="66" font-size="7.8" fill="#334155">Jul-Aug '25: -38.93% YoY</text>
  </g>
</svg>
"""


def build_robotics_body_analogy_svg() -> str:
    """5-part human body analogy explaining robotics for absolute beginners."""
    cards = [
        ("1. Brain (মস্তিষ্ক)", "Microcontroller", "ESP32 / S3 / Nano", "যেমন মানুষ মাথা দিয়ে ভাবে,", "তেমনি বোর্ড সিদ্ধান্ত নেয়", "#0B3C5D", "#EFF6FF"),
        ("2. Senses (চোখ/নাক)", "Sensors", "pH, TDS, MQ, Sonar", "পানির গ্যাস, তাপ, ঘোলাটে", "ভাব ও রঙ পড়ে নেয়", "#0891B2", "#ECFEFF"),
        ("3. Muscles (পেশী)", "Actuators", "Pump, Servo, Motor", "হাত-পায়ের মতো গেট খোলে,", "খাবার ছিটায়, ডুবে চলে", "#0D9488", "#F0FDFA"),
        ("4. Heart (হৃৎপিণ্ড)", "Power System", "Solar + 18650 / 12V", "রক্তের মতো পুরো সার্কিটে", "3.3V / 5V / 12V শক্তি দেয়", "#D97706", "#FFFBEB"),
        ("5. Mouth (মুখ/কণ্ঠ)", "Comms / Alert", "LoRa, GSM, Wi-Fi", "মালিকের ফোনে SMS, বট", "বা অ্যাপে খবর পাঠায়", "#7C3AED", "#F5F3FF"),
    ]
    parts = []
    x = 12
    for i, (head, en, ex, line1, line2, col, bg) in enumerate(cards):
        parts.append(
            f'<rect x="{x}" y="12" width="124" height="122" rx="9" fill="{bg}" stroke="{col}" stroke-width="1.6"/>'
            f'<rect x="{x}" y="12" width="124" height="24" rx="8" fill="{col}"/>'
            f'<rect x="{x}" y="24" width="124" height="12" fill="{col}"/>'
            f'<text x="{x+62}" y="28" text-anchor="middle" font-size="8.5" font-weight="800" fill="#FFFFFF">{head}</text>'
            f'<text x="{x+62}" y="52" text-anchor="middle" font-size="9.4" font-weight="800" fill="{col}">{en}</text>'
            f'<rect x="{x+8}" y="60" width="108" height="20" rx="4" fill="#FFFFFF" stroke="{col}55"/>'
            f'<text x="{x+62}" y="73" text-anchor="middle" font-size="7.5" font-weight="700" fill="#0F172A">{ex}</text>'
            f'<text x="{x+62}" y="98" text-anchor="middle" font-size="7.3" font-weight="600" fill="#334155">{line1}</text>'
            f'<text x="{x+62}" y="112" text-anchor="middle" font-size="7.3" font-weight="600" fill="#334155">{line2}</text>'
        )
        if i < 4:
            ax = x + 125
            parts.append(
                f'<line x1="{ax}" y1="73" x2="{ax+8}" y2="73" stroke="#64748B" stroke-width="2"/>'
                f'<polygon points="{ax+7},69 {ax+12},73 {ax+7},77" fill="#64748B"/>'
            )
        x += 137
    return (
        '<svg viewBox="0 0 700 146" width="100%" xmlns="http://www.w3.org/2000/svg" '
        'style="font-family:\'Plus Jakarta Sans\',\'Hind Siliguri\',sans-serif;background:#F8FAFC;border:1px solid #CBD5E1;border-radius:10px;">'
        + "".join(parts) + "</svg>"
    )


def build_water_safe_ranges_svg() -> str:
    """Visual safe-zone gauge bars for pH, Temp, DO, Ammonia, Salinity."""
    gauges = [
        ("pH (অম্ল-ক্ষার)", "0", "14", "Safe: 6.5 - 8.5", 46, 15, "#10B981", "লেবুর রস 2, সাবান 11, মাছের পুকুর 7.5!"),
        ("Temp (তাপমাত্রা °C)", "0°C", "45°C", "Safe: 24°C - 31°C", 53, 16, "#0EA5E9", "33°C ছাড়ালে মাছের অক্সিজেন কমে ও স্ট্রেস বাড়ে"),
        ("DO (দ্রবীভূত অক্সিজেন)", "0", "12 mg/L", "Safe: > 5.0 mg/L", 42, 58, "#06B6D4", "2 mg/L-এর নিচে নামলে মাছ ভেসে ওঠে ও মারা যায়"),
        ("NH3 (বিষাক্ত অ্যামোনিয়া)", "0", "2.0 ppm", "Safe: < 0.05 ppm", 0, 12, "#EF4444", "পচা খাবার ও মাছের বর্জ্য থেকে তৈরি নীরব বিষ!"),
        ("Turbidity (ঘোলাটে ভাব)", "0", "100 NTU", "Safe: 20 - 50 NTU", 20, 30, "#F59E0B", "একদম কাঁচের মতো বা ঘন কাদা—দুটোই ক্ষতিকর"),
    ]
    rows = []
    y = 38
    for name, mn, mx, safe_lbl, start_pct, width_pct, col, note in gauges:
        bx = 165
        bw = 265
        sx = bx + (bw * start_pct / 100)
        sw = max(14, bw * width_pct / 100)
        rows.append(
            f'<text x="14" y="{y+13}" font-size="8.6" font-weight="800" fill="#0F172A">{name}</text>'
            f'<rect x="{bx}" y="{y+2}" width="{bw}" height="14" rx="7" fill="#E2E8F0"/>'
            f'<rect x="{sx}" y="{y+2}" width="{sw}" height="14" rx="7" fill="{col}"/>'
            f'<text x="{bx+4}" y="{y+26}" font-size="6.8" font-weight="700" fill="#64748B">{mn}</text>'
            f'<text x="{bx+bw-2}" y="{y+26}" text-anchor="end" font-size="6.8" font-weight="700" fill="#64748B">{mx}</text>'
            f'<text x="{bx+bw/2}" y="{y+26}" text-anchor="middle" font-size="7.1" font-weight="800" fill="{col}">{safe_lbl}</text>'
            f'<text x="444" y="{y+13}" font-size="7.6" font-weight="600" fill="#334155">{note}</text>'
        )
        y += 37
    return (
        '<svg viewBox="0 0 700 226" width="100%" xmlns="http://www.w3.org/2000/svg" '
        'style="font-family:\'Plus Jakarta Sans\',\'Hind Siliguri\',sans-serif;background:#FFFFFF;border:1px solid #CBD5E1;border-radius:10px;">'
        '<rect x="0" y="0" width="700" height="28" rx="10" fill="#0D9488"/>'
        '<rect x="0" y="14" width="700" height="14" fill="#0D9488"/>'
        '<text x="14" y="18" font-size="10" font-weight="800" fill="#FFFFFF">মাছ ও চিংড়ি সুস্থ রাখার 5টি জাদুকরী প্যারামিটার (Safe Range Visual Gauge)</text>'
        + "".join(rows) + "</svg>"
    )


def build_waterproofing_buoyancy_svg() -> str:
    """Visual primer diagram: Neutral buoyancy + 4-layer waterproofing seal."""
    return """
<svg viewBox="0 0 700 165" width="100%" xmlns="http://www.w3.org/2000/svg"
     style="font-family:'Plus Jakarta Sans','Hind Siliguri',sans-serif;background:#F0F9FF;border:1px solid #BAE6FD;border-radius:10px;">
  <!-- Left: Neutral Buoyancy -->
  <rect x="14" y="12" width="320" height="140" rx="8" fill="#FFFFFF" stroke="#0891B2" stroke-width="1.3"/>
  <text x="174" y="29" text-anchor="middle" font-size="9.2" font-weight="800" fill="#0B3C5D">Buoyancy Physics (ডুববে না, উড়বেও না — ব্যালেন্স!)</text>
  <rect x="26" y="42" width="296" height="96" rx="6" fill="#E0F2FE"/>
  <line x1="26" y1="60" x2="322" y2="60" stroke="#0284C7" stroke-width="2" stroke-dasharray="5,3"/>

  <!-- Positive Buoyancy -->
  <circle cx="76" cy="59" r="14" fill="#F59E0B" stroke="#92400E" stroke-width="1.5"/>
  <text x="76" y="40" text-anchor="middle" font-size="7.5" font-weight="800" fill="#B45309">Positive (+)</text>
  <text x="76" y="96" text-anchor="middle" font-size="7.3" font-weight="700" fill="#334155">বয়া / নৌকার</text>
  <text x="76" y="107" text-anchor="middle" font-size="7.3" font-weight="700" fill="#334155">জন্য সেরা (ভাসে)</text>
  <text x="76" y="126" text-anchor="middle" font-size="6.9" font-weight="700" fill="#0369A1">W-01, W-08, W-11</text>

  <!-- Neutral Buoyancy -->
  <circle cx="174" cy="86" r="14" fill="#10B981" stroke="#065F46" stroke-width="1.5"/>
  <path d="M174,70 L174,56" stroke="#059669" stroke-width="1.6"/>
  <polygon points="171,59 174,53 177,59" fill="#059669"/>
  <path d="M174,102 L174,114" stroke="#059669" stroke-width="1.6"/>
  <polygon points="171,111 174,117 177,111" fill="#059669"/>
  <text x="174" y="40" text-anchor="middle" font-size="7.5" font-weight="800" fill="#047857">Neutral (0)</text>
  <text x="174" y="129" text-anchor="middle" font-size="6.9" font-weight="700" fill="#047857">ROV সাবমেরিন (W-06)</text>

  <!-- Negative Buoyancy -->
  <circle cx="272" cy="123" r="11" fill="#475569" stroke="#0F172A" stroke-width="1.5"/>
  <text x="272" y="40" text-anchor="middle" font-size="7.5" font-weight="800" fill="#334155">Negative (-)</text>
  <text x="272" y="77" text-anchor="middle" font-size="7.2" font-weight="700" fill="#334155">তলদেশে বসার</text>
  <text x="272" y="88" text-anchor="middle" font-size="7.2" font-weight="700" fill="#334155">জন্য সেরা (ডোবে)</text>
  <text x="272" y="102" text-anchor="middle" font-size="6.8" font-weight="800" fill="#0F172A">W-05 Bell, W-12</text>

  <!-- Right: 4-Layer Waterproofing Rule -->
  <rect x="350" y="12" width="336" height="140" rx="8" fill="#FFFFFF" stroke="#0B3C5D" stroke-width="1.3"/>
  <text x="518" y="29" text-anchor="middle" font-size="9.2" font-weight="800" fill="#0B3C5D">4-Layer IP68 Waterproofing (পানি 100% ঠেকানোর সূত্র)</text>

  <g transform="translate(364,42)">
    <rect x="0" y="0" width="148" height="44" rx="6" fill="#ECFEFF" stroke="#0891B2"/>
    <text x="10" y="17" font-size="8" font-weight="800" fill="#0E7490">1. Enclosure Shell</text>
    <text x="10" y="31" font-size="7.2" fill="#334155">IP65/68 ABS, 4" PVC বা PETG</text>
  </g>
  <g transform="translate(524,42)">
    <rect x="0" y="0" width="148" height="44" rx="6" fill="#F0FDFA" stroke="#0D9488"/>
    <text x="10" y="17" font-size="8" font-weight="800" fill="#0F766E">2. Rubber O-Ring</text>
    <text x="10" y="31" font-size="7.2" fill="#334155">ঢাকনায় রাবার গ্যাসকেট + 4 স্ক্রু</text>
  </g>
  <g transform="translate(364,96)">
    <rect x="0" y="0" width="148" height="44" rx="6" fill="#FFFBEB" stroke="#D97706"/>
    <text x="10" y="17" font-size="8" font-weight="800" fill="#B45309">3. PG7/PG9 Glands</text>
    <text x="10" y="31" font-size="7.2" fill="#334155">তার ঢোকার ছিদ্রে ওয়াটারপ্রুফ গ্ল্যান্ড</text>
  </g>
  <g transform="translate(524,96)">
    <rect x="0" y="0" width="148" height="44" rx="6" fill="#FEF2F2" stroke="#DC2626"/>
    <text x="10" y="17" font-size="8" font-weight="800" fill="#B91C1C">4. Silicone / Epoxy</text>
    <text x="10" y="31" font-size="7.2" fill="#334155">মোটর ও জয়েন্টে সিলিকন পটিং + 24h টেস্ট</text>
  </g>
</svg>
"""


def build_hult_pitch_timeline_svg() -> str:
    """4-minute Hult Prize Pitch structure visual timeline."""
    beats = [
        ("0:00 - 0:35", "Hook & Story", "বাস্তব গল্প দিয়ে শুরু", "#DC2626"),
        ("0:35 - 1:15", "BD Root Problem", "5 Whys + নির্ভুল ডেটা", "#D97706"),
        ("1:15 - 2:10", "Tech Solution", "3D / লাইভ ডেমো দেখান", "#0891B2"),
        ("2:10 - 2:55", "Business Model", "কীভাবে লাভজনক হবে?", "#059669"),
        ("2:55 - 3:30", "SDG 14 Impact", "কত মাছ/প্লাস্টিক/মানুষ?", "#0D9488"),
        ("3:30 - 4:00", "$1M Ask & Team", "2030 ভিশন ও স্কিলস", "#0B3C5D"),
    ]
    x = 14
    out = []
    for i, (time_r, title, sub, col) in enumerate(beats):
        out.append(
            f'<rect x="{x}" y="38" width="104" height="58" rx="7" fill="{col}14" stroke="{col}" stroke-width="1.5"/>'
            f'<rect x="{x}" y="38" width="104" height="19" rx="6" fill="{col}"/>'
            f'<text x="{x+52}" y="51" text-anchor="middle" font-size="8" font-weight="800" fill="#FFFFFF">{time_r}</text>'
            f'<text x="{x+52}" y="72" text-anchor="middle" font-size="8.2" font-weight="800" fill="{col}">{title}</text>'
            f'<text x="{x+52}" y="86" text-anchor="middle" font-size="7" font-weight="600" fill="#334155">{sub}</text>'
        )
        if i < 5:
            out.append(f'<polygon points="{x+106},64 {x+111},67 {x+106},70" fill="#64748B"/>')
        x += 113
    return (
        '<svg viewBox="0 0 700 108" width="100%" xmlns="http://www.w3.org/2000/svg" '
        'style="font-family:\'Plus Jakarta Sans\',\'Hind Siliguri\',sans-serif;background:#F8FAFC;border:1px solid #CBD5E1;border-radius:10px;">'
        '<text x="16" y="23" font-size="10.2" font-weight="800" fill="#0B3C5D">Hult Prize 4-Minute Winning Pitch Structure (6 Golden Beats)</text>'
        + "".join(out) + "</svg>"
    )


def build_project_wiring_svg(spec: dict) -> str:
    """
    Renders a crisp, 100% accurate vector engineering wiring & architecture diagram
    for any project from structured `diagram` spec:
      - title: str
      - dims: str (e.g., '20 x 45 cm Buoy | IP68 Sealed')
      - power: str (e.g., '6V 5W Solar -> TP4056 -> 2x18650 (3.7V)')
      - inputs: list[(label, pin_note)]  (up to 4)
      - mcu: (name, sub)
      - outputs: list[(label, pin_note)] (up to 4)
      - comms: (label, range_note)
      - accent: hex color
    """
    col = spec.get("accent", "#0891B2")
    dark = "#0B3C5D"
    inputs = spec["inputs"][:4]
    outputs = spec["outputs"][:4]
    mcu_name, mcu_sub = spec["mcu"]
    comms_lbl, comms_sub = spec["comms"]
    dims = spec["dims"]
    power = spec["power"]

    svg_h = 204
    parts = [
        f'<svg viewBox="0 0 700 {svg_h}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'style="font-family:\'Plus Jakarta Sans\',\'Hind Siliguri\',sans-serif;background:#F8FBFE;border:1.2px solid #CBD5E1;border-radius:8px;">',
        # Top grid bar
        f'<rect x="0" y="0" width="700" height="24" rx="8" fill="{dark}"/>',
        f'<rect x="0" y="14" width="700" height="10" fill="{dark}"/>',
        f'<text x="12" y="15.5" font-size="8.6" font-weight="800" fill="#FFFFFF">ENGINEERING WIRING &amp; SIGNAL DIAGRAM — {_esc(spec["title"])}</text>',
        f'<rect x="520" y="4" width="170" height="16" rx="4" fill="{col}"/>',
        f'<text x="605" y="14.8" text-anchor="middle" font-size="7.3" font-weight="800" fill="#FFFFFF">{_esc(dims)}</text>',
        # Subtle engineering dots
        '<g opacity="0.28" fill="#94A3B8">',
    ]
    for gx in range(25, 690, 35):
        for gy in range(42, 175, 28):
            parts.append(f'<circle cx="{gx}" cy="{gy}" r="0.7"/>')
    parts.append('</g>')

    # Column labels
    parts.append(f'<text x="92" y="39" text-anchor="middle" font-size="7.2" font-weight="800" fill="#0369A1">SENSORS / INPUTS</text>')
    parts.append(f'<text x="305" y="39" text-anchor="middle" font-size="7.2" font-weight="800" fill="{dark}">CONTROLLER (BRAIN)</text>')
    parts.append(f'<text x="502" y="39" text-anchor="middle" font-size="7.2" font-weight="800" fill="#0F766E">ACTUATORS / OUTPUTS</text>')
    parts.append(f'<text x="636" y="39" text-anchor="middle" font-size="7.2" font-weight="800" fill="#6D28D9">LINK / USER</text>')

    # MCU Center Box
    parts.append(
        f'<rect x="234" y="64" width="142" height="72" rx="8" fill="{dark}" stroke="{col}" stroke-width="2.2"/>'
        f'<text x="305" y="92" text-anchor="middle" font-size="10.2" font-weight="800" fill="#FFFFFF">{_esc(mcu_name)}</text>'
        f'<text x="305" y="109" text-anchor="middle" font-size="7.5" font-weight="600" fill="#BAE6FD">{_esc(mcu_sub)}</text>'
        f'<rect x="252" y="117" width="106" height="13" rx="3" fill="{col}"/>'
        f'<text x="305" y="126.2" text-anchor="middle" font-size="6.4" font-weight="800" fill="#FFFFFF">3.3V / 5V LOGIC CORE</text>'
    )

    # Inputs (left column)
    n_in = len(inputs)
    in_step = 112 / max(n_in, 1)
    for idx, (lbl, pin) in enumerate(inputs):
        iy = 46 + idx * in_step + (in_step - 24) / 2
        cy = iy + 12
        target_y = 78 + idx * (44 / max(n_in - 1, 1)) if n_in > 1 else 100
        parts.append(
            f'<rect x="14" y="{iy:.1f}" width="156" height="24" rx="5" fill="#ECFEFF" stroke="#0891B2" stroke-width="1.2"/>'
            f'<text x="20" y="{iy+10.5:.1f}" font-size="7.3" font-weight="800" fill="#0E7490">{_esc(lbl)}</text>'
            f'<text x="20" y="{iy+19.5:.1f}" font-size="6.5" font-weight="700" fill="#475569">{_esc(pin)}</text>'
            f'<path d="M170,{cy:.1f} C198,{cy:.1f} 204,{target_y:.1f} 231,{target_y:.1f}" fill="none" stroke="#0891B2" stroke-width="1.4"/>'
            f'<polygon points="229,{target_y-3:.1f} 235,{target_y:.1f} 229,{target_y+3:.1f}" fill="#0891B2"/>'
        )

    # Outputs (right-middle column)
    n_out = len(outputs)
    out_step = 112 / max(n_out, 1)
    for idx, (lbl, pin) in enumerate(outputs):
        oy = 46 + idx * out_step + (out_step - 24) / 2
        cy = oy + 12
        src_y = 78 + idx * (44 / max(n_out - 1, 1)) if n_out > 1 else 100
        parts.append(
            f'<rect x="424" y="{oy:.1f}" width="154" height="24" rx="5" fill="#F0FDFA" stroke="#0D9488" stroke-width="1.2"/>'
            f'<text x="430" y="{oy+10.5:.1f}" font-size="7.3" font-weight="800" fill="#0F766E">{_esc(lbl)}</text>'
            f'<text x="430" y="{oy+19.5:.1f}" font-size="6.5" font-weight="700" fill="#475569">{_esc(pin)}</text>'
            f'<path d="M376,{src_y:.1f} C398,{src_y:.1f} 402,{cy:.1f} 421,{cy:.1f}" fill="none" stroke="#0D9488" stroke-width="1.4"/>'
            f'<polygon points="419,{cy-3:.1f} 425,{cy:.1f} 419,{cy+3:.1f}" fill="#0D9488"/>'
        )

    # Comms / Output Node (far right)
    parts.append(
        f'<line x1="578" y1="100" x2="594" y2="100" stroke="#7C3AED" stroke-width="1.6" stroke-dasharray="3,2"/>'
        f'<polygon points="592,97 598,100 592,103" fill="#7C3AED"/>'
        f'<rect x="598" y="68" width="88" height="64" rx="7" fill="#F5F3FF" stroke="#7C3AED" stroke-width="1.4"/>'
        f'<text x="642" y="92" text-anchor="middle" font-size="7.5" font-weight="800" fill="#5B21B6">{_esc(comms_lbl)}</text>'
        f'<text x="642" y="106" text-anchor="middle" font-size="6.5" font-weight="700" fill="#4C1D95">{_esc(comms_sub)}</text>'
        f'<text x="642" y="121" text-anchor="middle" font-size="6.1" font-weight="700" fill="#6D28D9">LIVE / ALERT</text>'
    )

    # Bottom Power Rail Bar
    parts.append(
        f'<rect x="14" y="168" width="672" height="24" rx="5" fill="#FFFBEB" stroke="#F59E0B" stroke-width="1.2"/>'
        f'<text x="24" y="183.2" font-size="7.4" font-weight="800" fill="#92400E">POWER RAIL:</text>'
        f'<text x="88" y="183.2" font-size="7.5" font-weight="700" fill="#1E293B">{_esc(power)}</text>'
        f'<line x1="305" y1="168" x2="305" y2="139" stroke="#F59E0B" stroke-width="1.8"/>'
        f'<polygon points="302,142 305,136 308,142" fill="#F59E0B"/>'
        f'</svg>'
    )
    return "".join(parts)
