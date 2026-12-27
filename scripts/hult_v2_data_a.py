"""
scripts/hult_v2_data_a.py
=========================
GOATED V2 — Top 20 Hult Prize SDG 14 Projects (G-01 to G-10).
Every metric, competitor, failure lesson, & risk is grounded in:
  - `Bangladesh Fisheries Problem Intelligence.pdf` (99 pp)
  - `Untitled document.pdf` (49 pp)
Zero fabricated WTP ceilings, zero fake savings %, zero retracted citations.
ALL numbers MUST be in English digits (0-9). ZERO Bengali digits.
"""

PROJECTS_V2_A = [
    {
        "code": "G-01",
        "origin_tag": "NEW #1 (Replaces V1 W-03 Biofloc)",
        "pillar": "Pillar 1 • Biosecurity & Governance",
        "pillar_color": "#BE123C",
        "pillar_bg": "#FFF1F2",
        "sdg_target": "SDG 14.4 & 14.7",
        "score": "9.25 / 10",
        "sev": "10.0 / 10",
        "title_bn": "অ্যাকুয়া-প্যাথো: পুকুরপাড়েই 30 মিনিটে WSSV / EHP / AHPND র‍্যাপিড টেস্ট কিট",
        "title_en": "AquaPatho Hatchery-First Rapid LAMP / LFA Multiplex Shrimp Diagnostic Kit",
        "bd_tag": "চিংড়ি রপ্তানি ধস ($529M -> <$300M) ও 70%-100% WSSV মড়ক রোধ",
        "difficulty": "মাঝারি (ল্যাব পার্টনার সহ)",
        "build_time": "3-4 সপ্তাহ (রিএজেন্ট)",
        "target_size": "14 x 10 x 9 cm পকেট হিট-ব্লক + স্ট্রিপ",
        "img_prefix": None,
        "nb3_specs": [
            "Shot 1 (Hero): Compact teal battery-powered isothermal 65°C heating block beside lateral-flow dipsticks & shrimp PL sample vial on a Satkhira hatchery table",
            "Shot 2 (Close-Up): Macro shot of sterile micro-tubes, brass/aluminum 8-well heat block, DS18B20 sensor & crisp white two-band paper LFA cassette strip",
            "Shot 3 (Engineering CAD): Exploded view — ABS shell, PTC aluminum heat block, thermistor, ESP32 PID board, 18650 pack, reagent droppers & LFA cassette",
        ],
        "simple_what": (
            "চিংড়ি পুকুরে **WSSV (হোয়াইট স্পট ভাইরাস)** ঢুকলে মাত্র **2 থেকে 10 দিনের মধ্যেই 70% থেকে 100% চিংড়ি** মরে শেষ হয়ে যায়! "
            "সমস্যা হলো—ঢাকার বা শহরের ল্যাবে PCR টেস্ট করতে সময় ও টাকা লাগে বলে হ্যাচারি ও চাষিরা **না দেখেই ভাইরাস-আক্রান্ত পোনা (PL)** কিনে ফেলেন। "
            "আমাদের এই পকেট-সাইজ **65°C মিনি হিটিং বক্স ও প্রেগন্যান্সি-টেস্টের মতো কাগজের স্ট্রিপ (LAMP/LFA)** দিয়ে পুকুরপাড়েই "
            "মাত্র **30 মিনিটে** বোঝা যাবে পোনা বা বন্য কাঁকড়ার গায়ে WSSV, EHP বা AHPND আছে কি না!"
        ),
        "everyday_example": "ঠিক যেমন জ্বর হলে বাসায় বসে **COVID বা ডেঙ্গু র‍্যাপিড স্ট্রিপে 2টি দাগ** দেখে 15 মিনিটে বোঝা যায়—এটা ঠিক তেমনি চিংড়ির পোনা ও কাঁকড়ার জন্য পকেট টেস্ট!",
        "bd_problem": (
            "বাংলাদেশের চিংড়ি রপ্তানি **USD 529M (FY 2015-16) থেকে কমে <USD 300M** এ নেমেছে; **Jul-Oct FY 2026-27 এ আরও -20.3% YoY** পতন! "
            "DU-র Jan 2026 গবেষণায় (n=200 বাগদা) **10% (20/200)** প্রচলিত VP28 PCR পজিটিভ; CU (2021-23) হ্যাচারি/ব্রিডিং এলাকায় **'35%'** শনাক্ত করেছে (ডিনোমিনেটর অস্পষ্ট — যাচাইযোগ্য)। "
            "আর কক্সবাজার-সাতক্ষীরার বন্য **কাঁকড়াতেও (Scylla olivacea)** WSSV (643 bp PCR+) পাওয়া গেছে! *এশিয়ার 2018 রেফারেন্স ক্ষতি: USD 20B (BD-র একক বার্ষিক ক্ষতি: DATA_GAP)।*"
        ),
        "how_it_works": [
            "ধাপ 1 (নমুনা নেওয়া): 10-20টি পোনা (PL) বা কাঁকড়ার পা/ফুলকা ছোট টিউবে গুঁড়ো করে লাইসিস বাফারে মেশান।",
            "ধাপ 2 (65°C মিনি হিট-ব্লক): দামি 5 লাখ টাকার PCR মেশিনের বদলে ESP32-নিয়ন্ত্রিত PTC হিটার টিউবটিকে স্থির 65°C তাপে 25-30 মিনিট রাখে (LAMP পদ্ধতি)।",
            "ধাপ 3 (স্ট্রিপ রেজাল্ট): ফোঁটাটি LFA স্ট্রিপে দিন — 1টি দাগ মানে নিরাপদ (Negative), 2টি দাগ মানে ভাইরাস আছে (Positive!)।",
            "ধাপ 4 (ইন্স্যুরেন্স আনলক): ফোনে ছবি তুলে QR ব্যাচ-লগ তৈরি করুন—যাতে ব্যাংক ও বীমা কোম্পানি **রোগজনিত মৃত্যু কভার** করতে রাজি হয়!",
        ],
        "competitors_and_moat": (
            "Global: **Forte Biotech (Singapore)** র‍্যাপিড টেস্ট বানাচ্ছে (মূল্য অপ্রকাশিত)। BD: **Fishtech (BD)** এর ISO Real-Time PCR ল্যাব আছে কিন্তু সেটা কেন্দ্রীভূত — নমুনা পাঠাতে হয়! "
            "**Failure Lesson (India NFDB/OICL 2021):** ভারতের সরকারি বীমা পাইলট **রোগের ক্ষতি বাদ দেওয়ায়** ব্যর্থ হয়! আমাদের moat: **হ্যাচারি-ফার্স্ট পন্ড-সাইড কিট + কাঁকড়া স্ক্রিনিং + বীমা লিংক!**"
        ),
        "business_model": (
            "রিপিটেবল Razor-and-Blade মডেল: (1) রি-ইউজেবল 8-ওয়েল মিনি 65°C হিট-ব্লক (হ্যাচারি/ফিড ডিলারকে এককালীন); "
            "(2) প্রতি টেস্ট স্ট্রিপ-কনজিউমেবল বিক্রি (হ্যাচারি ব্যাচ সার্টিফিকেশন + ক্রপ-ইন্স্যুরেন্স ভেরিফিকেশন)। "
            "**সততা নোট:** BD চাষিদের চূড়ান্ত সর্বোচ্চ WTP = `DATA_GAP` (সাতক্ষীরা/কক্সবাজারের 47 বাগদা হ্যাচারিতে পাইলট করে নির্ধারণযোগ্য)!"
        ),
        "impact_metrics": "47 বাগদা ও 36 গলদা হ্যাচারির PL স্টকিংয়ের আগেই ভাইরাস আটকে দিলে পুরো ঘেরের 70-100% আকস্মিক মড়ক ও অ্যান্টিবায়োটিক অপব্যবহার কমে।",
        "diagram": {
            "title": "G-01 AQUAPATHO 65°C LAMP HEATER & LFA WORKFLOW",
            "dims": "14 x 10 x 9 cm | 8-Well 65°C",
            "power": "12V 3A Adapter or 3S Li-ion Battery -> MOSFET PWM (Heater) + 5V Buck (ESP32)",
            "inputs": [
                ("DS18B20 / NTC Well Temp", "GPIO 4 (±0.3°C PID)"),
                ("Lid Close Micro-Switch", "GPIO 27 (Safe Hold)"),
                ("Assay Mode (WSSV/EHP)", "GPIO 14/15 Buttons"),
                ("Phone Camera QR Scan", "Verify Batch + GPS"),
            ],
            "mcu": ("ESP32 PID Core", "30-min Isothermal 65°C"),
            "outputs": [
                ("12V 40W PTC / Cartridge", "GPIO 25 -> MOSFET PID"),
                ("0.96\" OLED Countdown", "Temp + Min Remaining"),
                ("Green/Red Done LED", "GPIO 26 + Buzzer"),
                ("Paper LFA Dipstick", "1 Band OK / 2 Positive"),
            ],
            "comms": ("Phone QR App", "Insurance-Ready Cert"),
            "accent": "#BE123C",
        },
        "bom": [
            ("ESP32 NodeMCU + 0.96\" OLED + Buttons", "1 set", "RoboticsBD / TechShopBD", "In Stock Online", 810, 810),
            ("CNC Aluminum 8-Well Micro-Tube Block", "1 pc", "Dholaikhal Lathe Shop", "Old Dhaka Hub", 650, 650),
            ("12V 40W Cartridge/PTC Heater + MOSFET", "1 set", "Nawabpur / RoboticsBD", "Wholesale BD", 390, 390),
            ("High-Precision NTC 100K / DS18B20 Probe", "1 pc", "RoboticsBD", "In Stock Online", 180, 180),
            ("12V 3A Adapter / Portable Li-ion Pack", "1 set", "Patuatuli / RoboticsBD", "Wholesale BD", 950, 950),
            ("Insulated PETG Shell + Thermal Pad + Buzzer", "1 set", "Fab Lab / Local Shop", "DIY / 3D Print", 520, 520),
            ("LAMP Primer/Reagent + LFA Strips (Pilot Batch)", "10 tests", "Univ Lab / Import Partner", "Lab / Import", 0, 0),
        ],
        "build_steps": [
            "প্রথমে হার্ডওয়্যার ব্লক: ধোলাইখালে একটি অ্যালুমিনিয়াম ব্লকে 0.2 ml PCR টিউবের মাপের 8টি গর্ত করে নিচে 40W PTC হিটার ও পাশে DS18B20/NTC লাগান।",
            "PID কন্ট্রোল কোড: ESP32 দিয়ে 65.0°C ±0.3°C স্থির রাখুন — 30 মিনিট হলেই বাজার বেজে উঠবে!",
            "ল্যাব কোলাবোরেশন (বাধ্যতামূলক!): **Prof. Mohammad Shamsur Rahman (Univ. of Dhaka, Fisheries)** বা **BFRI Paikgachha**-র সাথে যৌথভাবে VP28 (WSSV) + EHP + AHPND প্রাইমার যাচাই করুন!",
            "ক্রস-স্পিসিস চেক: শুধু চিংড়ি PL নয়, পাশের ঘেরের বন্য কাঁকড়াও টেস্ট করুন (কারণ কাঁকড়া ভাইরাস ছড়ায়!)।",
            "পিচ প্রুফ: হিটার হার্ডওয়্যার ~3,500 BDT (রিএজেন্ট খরচ আমদানি/পার্টনার ভেদে আলাদা — সৎভাবে বলুন `Reagent BOM = Lab Quote Pending`!)।",
        ],
        "story": (
            "বাস্তব দৃশ্যপট (শ্যামনগর, সাতক্ষীরা): কোনো চাষি 1 লাখ বাগদা পোনা ছাড়ার আগে পকেটের AquaPatho দিয়ে 30 মিনিটে "
            "PL ও খালের কাঁকড়া টেস্ট করবেন — পজিটিভ এলে ওই ব্যাচ বাদ দিয়ে পরিষ্কার পোনা নেবেন! পুরো মৌসুমের মূলধন বেঁচে যাবে।"
        ),
        "economics": {
            "bulk_cost": "Hardware ~2,800 BDT (+Reagent TBD)",
            "sell_price": "Pilot-Pending (WTP = DATA_GAP)",
            "payback": "1টি WSSV ক্র্যাশ বাঁচালেই বহু গুণ!",
            "margin": "Razor + Strip Recurring Model",
        },
        "upgrade_2026": "র‍্যাপিড PCR এর পাশাপাশি একটি ছোট কাস্টম ফোম কুল-প্যাক দিয়ে মাঠ পর্যায়ে 4°C-8°C রিএজেন্ট কোল্ড-চেইন রক্ষা করুন + ল্যাব ফলাফল সরাসরি বীমা পোর্টালে যুক্ত করুন!",
        "honest_limit": "সততা নোট: রিএজেন্ট (Bst polymerase, VP28 primers, LFA strips) স্থানীয়ভাবে তৈরি হয় না — তাই DU/BFRI পার্টনার ও DGDA/DoF রেগুলেটরি অনুমোদন ছাড়া বাণিজ্যিক দাবি করা যাবে না।",
    },
    {
        "code": "G-02",
        "origin_tag": "NEW #2 (Replaces V1 W-06 Hobby ROV)",
        "pillar": "Pillar 1 • Biosecurity & Governance",
        "pillar_color": "#BE123C",
        "pillar_bg": "#FFF1F2",
        "sdg_target": "SDG 14.4 & 14.b",
        "score": "9.25 / 10",
        "sev": "9.0 / 10",
        "title_bn": "বেঙ্গল-কমনস: ডিজিটাল VGF নিষেধাজ্ঞা রিলিফ ও প্যারামেট্রিক ক্ষুদ্র বীমা লেজার",
        "title_en": "Bengal Commons Digital VGF Disbursement & Parametric Ban-Relief Ledger",
        "bd_tag": "নিষেধাজ্ঞায় দাদন-ঋণ ফাঁদ, আংশিক 12.5 kg চাল ও অবৈধ জাটকা ধরা বন্ধ",
        "difficulty": "সহজ (সফটওয়্যার + QR/NFC)",
        "build_time": "2 সপ্তাহ (MVP অ্যাপ)",
        "target_size": "অফলাইন মোবাইল অ্যাপ + NFC কার্ড + USSD",
        "img_prefix": None,
        "nb3_specs": [
            "Shot 1 (Hero): Weatherproof NFC fisher ID card, feature-phone SMS alert screen, and rugged Android QR-tally tablet on a wooden Chandpur Hilsa landing dock",
            "Shot 2 (Close-Up): Macro shot of a textured blue waterproof fisher NFC card tapping onto a rugged NFC reader module beside neatly logged biometric hash seal",
            "Shot 3 (Engineering CAD): System architecture hardware kit — solar desk dock, rugged Android tablet, USB NFC/RFID reader, thermal mini receipt printer & backup power bank",
        ],
        "simple_what": (
            "ইলিশ ও সাগরের মাছ বাঁচাতে সরকার বছরে **22 দিন মা ইলিশ, 58 দিন সামুদ্রিক ও 8 মাস জাটকা নিষেধাজ্ঞা** দেয়! "
            "কিন্তু এই সময় জেলেদের হাতে টাকা থাকে না, চালের বরাদ্দ দেরিতে/কম আসে (যেমন Apr 2026 এ কক্সবাজারে মাত্র **12.5 kg প্রাথমিক চাল!**), "
            "আর **NGO ঋণের কিস্তিও বন্ধ হয় না!** তাই পেটের দায়েই জেলেরা রাতে অবৈধ জাল ফেলেন! আমাদের সহজ **অফলাইন-ফার্স্ট QR/NFC + SMS লেজার** "
            "প্রতিটি নিবন্ধিত জেলের চাল, ক্যাশ সহায়তা, বৈধ ক্যাচ-হিস্ট্রি ও ঋণ-মরটোরিয়াম (বিরতি) সরাসরি ফোনে ও বায়োমেট্রিক/QR-এ 100% স্বচ্ছভাবে পৌঁছে দেয়!"
        ),
        "everyday_example": "যেমন মোবাইলে **bKash/Nagad** এ সরাসরি টাকা এলে কেউ মাঝখানে কেটে নিতে পারে না—এটা হলো ঠিক তেমনি 1.76 million নিবন্ধিত জেলের **নিষেধাজ্ঞার সময়ের স্বচ্ছ চাল-টাকা ও বীমা সিস্টেম!**",
        "bd_problem": (
            "**FY 2024-25 এ ইলিশ 8 বছরের সর্বনিম্ন 5.00 lakh MT (-12.43%)** ও Jul-Aug 2025 এ **-38.93% YoY** পতন! "
            "কক্সবাজার (Apr 2026): **800 MT / 64,000 জেলে = 12.5 kg** প্রাথমিক চাল (78 kg বেঞ্চমার্কের মাত্র 16%!); "
            "ভোলায় (Monpura/Char Fesson) **~1/3 সম্প্রদায়** বাদ পড়া/ভোগান্তির অভিযোগ! পাশাপাশি **NGO ঋণের কিস্তি চালু থাকা** জেলেদের অবৈধ শিকারে বাধ্য করে।"
        ),
        "how_it_works": [
            "ধাপ 1 (ডিজিটাল আইডি): প্রতিটি নিবন্ধিত জেলেকে 1টি সস্তা ওয়াটারপ্রুফ NFC কার্ড + QR স্টিকার (মাছের NID-linked!) দেওয়া হয়।",
            "ধাপ 2 (অফলাইন বিতরণ): ইউনিয়ন/ঘাট এজেন্ট NFC ট্যাপ করলেই ইন্টারনেট ছাড়া ডেলিভারি রেকর্ড হয় ও SMS রসিদ যায় — কাগজের খাতায় ভুয়া নাম ঢোকানো অসম্ভব!",
            "ধাপ 3 (প্যারামেট্রিক ট্রিগার): BMD আবহাওয়া ডেটায় ঝড়/নিষেধাজ্ঞা পড়লেই স্বয়ংক্রিয়ভাবে NGO-কে 'Loan Grace Period' ও ক্ষুদ্র-বীমা পেআউট নোটিস যায়।",
            "ধাপ 4 (G-12 লিংক): বৈধ মাছ (JatkaGuard QR >25 cm) ঘাটে লগ করলে জেলে **'Bonus Loyalty Cash'** ও কম সুদের ব্যাংক ঋণের স্কোর পান!",
        ],
        "competitors_and_moat": (
            "**Global Ref:** Legit Fish (US, $1.57M raised — seafood traceability only); India NFDB/OICL (2021 — failed because disease wasn't covered). "
            "**Why this BEATS V1 Hobby ROV (W-06):** শূন্য পানির নিচে মরিচা/ঘোলা পানির সমস্যা! শূন্য বড় হার্ডওয়্যার চুরি! সরাসরি 1,764,154 নিবন্ধিত জেলে ও MoFL/DoF/NGO দের মূল সমস্যায় আঘাত!"
        ),
        "business_model": (
            "B2G / B2I (MFI + Insurer) SaaS: প্রতি নিবন্ধিত জেলে/বছর অতি-সামান্য প্ল্যাটফর্ম ফি (NGO/বীমা/দাতা-সংস্থা বহন করবে!) + "
            "বৈধ ক্যাচ QR সার্টিফিকেশন মার্কেটপ্লেস ফি। **WTP = `DATA_GAP`** (Cox's Bazar DFO **Nazmul Huda** ও **Barishal Div. Small Fishermen's Assoc.** এর সাথে LOI পাইলট প্রয়োজন)!"
        ),
        "impact_metrics": "লিকেজ/দেরি কমিয়ে জেলেদের নিষেধাজ্ঞার সময় অবৈধ জাটকা ধরায় বাধ্যবাধকতা কমায় → 5.00L MT ইলিশ পুনরুদ্ধারে সরাসরি সামাজিক ইঞ্জিন!",
        "diagram": {
            "title": "G-02 BENGAL COMMONS DIGITAL VGF & LOAN-PAUSE LEDGER",
            "dims": "NFC Card + Offline Android + SMS",
            "power": "10W Solar Ghat Hub -> Power Bank -> Android Tablet + RC522/USB NFC + Thermal Printer",
            "inputs": [
                ("Waterproof NFC Card", "Fisher NID Hash Tap"),
                ("BMD Cyclone/Ban Feed", "Parametric Trigger API"),
                ("G-12 Legal Catch QR", "Bonus Compliance Score"),
                ("USSD / Button Phone", "No Smartphone Needed!"),
            ],
            "mcu": ("Offline-First Ledger", "Syncs on 2G/3G Later"),
            "outputs": [
                ("Signed SMS Receipt", "Exact kg / BDT Proof"),
                ("Thermal Slip Print", "58mm BT Printer"),
                ("MFI Loan-Pause Hook", "Auto Ban Moratorium"),
                ("Public Audit View", "Anti-Leakage Dashboard"),
            ],
            "comms": ("2G SMS / Sync", "Works Zero-Internet"),
            "accent": "#BE123C",
        },
        "bom": [
            ("Waterproof NTAG215 NFC Fisher Cards (50x)", "50 pcs", "Daraz / Dhaka ID Print", "Online BD", 45, 2250),
            ("USB NFC / RC522 Reader + OTG Cable", "1 set", "RoboticsBD / TechShopBD", "In Stock Online", 480, 480),
            ("58mm Bluetooth Thermal Receipt Printer", "1 pc", "Daraz / Multiplan", "Online BD", 2150, 2150),
            ("10,000mAh Solar Power Bank (Ghat Kit)", "1 pc", "Local / Daraz", "Online BD", 1250, 1250),
            ("Android Smartphone/Tablet (Use Existing / Refurb)", "1 pc", "Team / Pilot Unit", "Reuse / Local", 0, 0),
        ],
        "build_steps": [
            "কোনো নতুন জটিল হার্ডওয়্যার নয়: মাত্র ~6,130 BDT ঘাট-কিট (50 NFC কার্ড + রিডার + প্রিন্টার + সোলার ব্যাংক) বানিয়েই পাইলট শুরু!",
            "বাটন-ফোন সাপোর্ট (খুব জরুরি!): সব জেলের স্মার্টফোন নেই — তাই বাংলা ভয়েস/SMS/USSD রসিদ রাখুন!",
            "গোপনীয়তা ও সুরক্ষা: আসল NID নাম্বার প্রকাশ না করে ক্রিপ্টোগ্রাফিক হ্যাশ রাখুন।",
            "মাঠ পাইলট: কক্সবাজার বা ভোলায় **50 জন জেলের** সাথে 1টি 22-দিনের মা-ইলিশ নিষেধাজ্ঞায় মক-রিলিফ ডেমো চালিয়ে সময় ও লিকেজ তুলনা করুন।",
            "জাজদের পিচ: **'Zero-Biofouling, Zero-Hardware-Theft Social OS'** — যা ছাড়া G-12 (JatkaGuard) কখনোই মাঠ পর্যায়ে সফল হবে না!",
        ],
        "story": (
            "বাস্তব দৃশ্যপট (মনপুরা, ভোলা — illustrative): আগে তালিকায় নাম থাকা সত্ত্বেও 20 দিন পর অর্ধেক চাল পাওয়া ও "
            "কিস্তির চাপে জেলেকে রাতে নদীতে নামতে হতো। Bengal Commons দিয়ে 1 ট্যাপে পূর্ণ রসিদ ও স্বয়ংক্রিয় ঋণ-বিরতি পাওয়া গেলে "
            "তিনি শান্তিতে নিষেধাজ্ঞা মানবেন!"
        ),
        "economics": {
            "bulk_cost": "~4,500 BDT / Ghat Kit",
            "sell_price": "B2G / MFI SaaS (WTP = DATA_GAP)",
            "payback": "VGF লিকেজ কমলেই প্রথম মৌসুমেই!",
            "margin": "High-Margin Civic SaaS (~80%)",
        },
        "upgrade_2026": "Bangla IVR (ভয়েস কল) ফিচার যোগ করুন যেন পড়তে না জানা জেলেরাও নিজের ফোনে 'আপনার 40 কেজি চাল রেডি' শুনতে পান!",
        "honest_limit": "সততা নোট: স্থানীয় প্রভাবশালী বা দালালরা ডিজিটাল স্বচ্ছতার বিরোধিতা করতে পারেন — তাই শুরুতে দাতা-সংস্থা/NGO/CODEC পাইলট ও সমবায় সমিতির মাধ্যমে ঢুকতে হবে, সরাসরি জোর করে নয়!",
    },
    {
        "code": "G-03",
        "origin_tag": "NEW #3 (Replaces V1 W-05 Gas Sniffer)",
        "pillar": "Pillar 1 • Biosecurity & Governance",
        "pillar_color": "#BE123C",
        "pillar_bg": "#FFF1F2",
        "sdg_target": "SDG 14.2 & 13.1",
        "score": "8.25 / 10",
        "sev": "9.0 / 10",
        "title_bn": "ঘের-গার্ড: ঘূর্ণিঝড় ও জোয়ারে ঘেরের বাঁধ উপচানো অ্যালার্ট ও র‍্যাপিড ফেন্সিং কিট",
        "title_en": "GherGuard Cyclone Bund-Overtopping Alert & Rapid Mesh Containment Kit",
        "bd_tag": "এক ঘূর্ণিঝড় রেমালেই Tk 721 - 2,241.65 কোটি মৎস্য ক্ষতি!",
        "difficulty": "সহজ",
        "build_time": "2-3 দিন",
        "target_size": "পোল সেন্সর + 30 m রোল-আউট বাঁধ নেট",
        "img_prefix": None,
        "nb3_specs": [
            "Shot 1 (Hero): Earthen coastal shrimp gher embankment at dusk with a solar yellow telemetry post measuring rising surge water beside a deployed high-strength green nylon vertical bund-containment net fence",
            "Shot 2 (Close-Up): Macro shot of weatherproof ultrasonic water-level sensor head, steel embankment clamp, bamboo/PVC quick-lock stake & UV-treated tensioned containment mesh",
            "Shot 3 (Engineering CAD): Exploded view — solar top panel, IP67 ABS box, ESP32+BMP280+LoRa/SIM PCB, 18650 pack, JSN-SR04T sensor, piezo siren & rolled quick-deploy mesh kit",
        ],
        "simple_what": (
            "ঘূর্ণিঝড় বা উঁচু জোয়ারে মাটির বাঁধ (Gher Bund) একটু উপচে গেলেই **এক রাতের মধ্যে পুরো বছরের লাখ টাকার চিংড়ি ও মাছ ভেসে বেরিয়ে যায়!** "
            "ঘের-গার্ড হলো দুটি সহজ জিনিসের কম্বো: (1) বাঁধের ধারে পোঁতা একটি **সোলার জলোচ্ছ্বাস অ্যালার্ম** — যা জোয়ারের উচ্চতা (JSN-SR04T) ও বাতাসের চাপ হঠাৎ কমে যাওয়া (BMP280) দেখে **2-4 ঘণ্টা আগেই বাংলা SMS ও সাইরেন** বাজায়; "
            "(2) আগে থেকে গুটিয়ে রাখা **দ্রুত খোলার বাঁধ-নেট (Quick-Deploy Bamboo/Nylon Containment Fence)** — যা 2 জন মানুষ **15 মিনিটে** বাঁধের নিচু অংশে পুঁতে মাছ ভেসে যাওয়া ঠেকায়!"
        ),
        "everyday_example": "ঠিক যেমন বাড়িতে আগুন লাগার অ্যালার্ম বাজলেই আমরা দেয়ালের ফায়ার এক্সটিংগুইশার ব্যবহার করি — এখানে **জলোচ্ছ্বাস অ্যালার্ম বাজলেই 15 মিনিটে রোল-আউট নেট দিয়ে ঘের বেঁধে ফেলা হয়!**",
        "bd_problem": (
            "শুধু **মে 2024 সালের ঘূর্ণিঝড় রেমালেই (Cyclone Remal)** বাংলাদেশের মৎস্য খাতে **Tk 2,241.65 কোটি** ক্ষতি হয়েছে (Daily Star — ঘরবাড়ি Tk 2,051.84 cr ও রাস্তার Tk 1,012.04 cr চেয়েও বেশি! প্রারম্ভিক News24 হিসাব: **~Tk 721 cr**, 3.11× ব্যবধান — `CONFLICTING`)! "
            "পাশাপাশি প্রতি বছর **Apr-May ও Oct-Nov** ঘূর্ণিঝড়ে হাজার হাজার উপকূলীয় চাষি পুঁজি হারান।"
        ),
        "how_it_works": [
            "ধাপ 1 (চাপ + পানির উচ্চতা): BMP280 নিম্নচাপের সংকেত দেয় + JSN-SR04T দেখে বাঁধের চূড়া থেকে পানি কত cm নিচে আছে।",
            "ধাপ 2 (দুই ধাপের অ্যালার্ট): পানি বাঁধের 40 cm নিচে এলেই 'Prepare Net!' SMS; 20 cm এ এলেই 95 dB সাইরেন ও ক্লাস্টার অ্যালার্ট!",
            "ধাপ 3 (15-মিনিট নেট): রোল করা 30 m HDPE বাঁধ-নেট (1 m উঁচু, রিং-খুঁটিসহ) নিচু পাড়ে লাগিয়ে দিলে পানি উপচালেও মাছ/চিংড়ি ভেতরেই আটকে থাকে!",
            "ধাপ 4 (ক্ষতি প্রমাণ): টাইমস্ট্যাম্পড জোয়ার লগ প্যারামেট্রিক ঘূর্ণিঝড় বীমার ডিজিটাল প্রমাণ হিসেবে কাজ করে!",
        ],
        "competitors_and_moat": "সাধারণ বাঁধ-মেরামত করতে লাখ টাকা ও দিন লাগে। আমাদের হাইব্রিড লো-কস্ট অ্যালার্ট + র‍্যাপিড ফিজিক্যাল নেট — উপকূলীয় পোল্ডার সমবায়ের জন্য সরাসরি জীবন ও ফসল-রক্ষক!",
        "business_model": "ক্লাস্টার কিট (1 সেন্সর + 3×30 m নেট) ঘের সমবায়/NGO (UNDP, BRAC, Practical Action) দের কাছে বিক্রি + প্যারামেট্রিক সাইক্লোন বীমা পার্টনারশিপ! (**WTP = `DATA_GAP`**)।",
        "impact_metrics": "ঘূর্ণিঝড়ে বাঁধ উপচানো ক্ষতি কমায় ও পুনর্গঠনের সময় বাঁচায় — সাতক্ষীরা, খুলনা, বাগেরহাট, পটুয়াখালী ও ভোলার উপকূলে সরাসরি প্রযোজ্য!",
        "diagram": {
            "title": "G-03 GHERGUARD BUND-OVERTOPPING ALERT + MESH",
            "dims": "IP67 Pole Sensor + 30m Rapid Net",
            "power": "6V 5W Solar -> TP4056 -> 2x18650 (14 Days Deep Sleep During Cloudy Cyclone!)",
            "inputs": [
                ("JSN-SR04T Surge Level", "GPIO 18/19 (Bund Margin)"),
                ("BMP280 Storm Pressure", "I2C (2-4h Early Drop)"),
                ("Rain Tipping/Wet Sensor", "GPIO 34 (Heavy Rain)"),
                ("Tamper / Tilt Switch", "GPIO 27 (Theft Alert!)"),
            ],
            "mcu": ("ESP32 Low-Power", "Dual-Stage Surge Alarm"),
            "outputs": [
                ("95dB Horn Siren + LED", "GPIO 25 (Cluster Alert)"),
                ("SIM800L Bangla SMS", "GPIO 16/17 (Pre-Storm)"),
                ("LoRa SX1278 Relay", "SPI (Nearby Ghers)"),
                ("30m HDPE Roll-Out Net", "15-Min Deploy Barrier"),
            ],
            "comms": ("SMS + LoRa + Log", "Insurance Timestamp"),
            "accent": "#BE123C",
        },
        "bom": [
            ("ESP32 NodeMCU + LoRa SX1278 + SIM800L", "1 set", "RoboticsBD", "In Stock Online", 1940, 1940),
            ("JSN-SR04T Waterproof Surge Sensor", "1 pc", "RoboticsBD", "In Stock Online", 850, 850),
            ("BMP280 + Tilt Theft Sensor + Rain Pad", "1 set", "TechShopBD / RoboticsBD", "In Stock Online", 340, 340),
            ("95dB Siren + High-Flux Amber Strobe", "1 set", "Patuatuli Wholesale", "Wholesale BD", 320, 320),
            ("6V 5W Solar + TP4056 + 2x18650 Batt", "1 set", "Nawabpur / RoboticsBD", "Wholesale BD", 780, 780),
            ("IP67 Box + PG7 Glands + Pole Bracket", "1 set", "Nawabpur / Local", "Local BD", 620, 620),
            ("30m UV-HDPE Containment Net (1m) + Stakes", "1 roll", "Local Hardware / Net Shop", "Local BD", 2200, 2200),
        ],
        "build_steps": [
            "ঝড়ের আগে চুরি ও বাতাস ঠেকানো: 2 m মজবুত GI/বাঁশের খুঁটিতে 120 km/h বাতাস-সহনশীল U-ক্ল্যাম্প দিয়ে বক্স বাঁধুন + টিল্ট সুইচ থেফট-অ্যালার্ট রাখুন!",
            "নেট বানানো: 30 m HDPE জালের নিচে ভারী দড়ি/বালির থলি পকেট সেলাই করে রাখুন যেন পানির চাপে নিচ দিয়ে চিংড়ি না পালায়!",
            "দুই-সপ্তাহ ব্যাটারি ব্যাকআপ: ঝড়ের আগে 4-5 দিন রোদ থাকে না — তাই 95% সময় Deep Sleep দিয়ে ব্যাটারি বাঁচান।",
            "মাঠ টেস্ট: সাতক্ষীরার শ্যামনগর বা কয়রায় পাইলট ঘেরে 15 মিনিটের ড্রিল করে ভিডিও রেকর্ড করুন!",
        ],
        "story": (
            "বাস্তব দৃশ্যপট (কয়রা, খুলনা — illustrative): ঘূর্ণিঝড়ে মাটির বাঁধ ভাঙেনি, কিন্তু 2 ঘণ্টার উঁচু জোয়ারে পানি উপচে "
            "পাশের ঘেরগুলোর সব মাছ বেরিয়ে যায়। আগে থেকেই রোল-আউট নেট পুঁতে রাখায় পানি নামার পরও মাছ-চিংড়ি ভেতরেই থেকে যায়!"
        ),
        "economics": {
            "bulk_cost": "Sensor ~3,600 + Net ~1,800 BDT",
            "sell_price": "Co-op Bundle (WTP = DATA_GAP)",
            "payback": "1টি ঘূর্ণিঝড় মৌসুমেই!",
            "margin": "Pending Field Costing",
        },
        "upgrade_2026": "প্লাস্টিক বায়ো-চুরি ঠেকাতে পোলটির ভেতরে GPS ট্র্যাকার ও খালপাড়ে ইউনিয়ন পরিষদের সাথে SMS অটো-ব্রডকাস্ট যুক্ত করুন।",
        "honest_limit": "সততা নোট: মূল মাটির বাঁধ পুরো ধসে গেলে (Breach) নেট একা ঠেকাতে পারবে না — এটি **ওভারটপিং (উপচে পড়া)** থেকে মাছ বাঁচানোর দ্রুত প্রতিরোধ ব্যবস্থা!",
    },
    {
        "code": "G-04",
        "origin_tag": "NEW #4 (Replaces V1 W-15 Oil Boat)",
        "pillar": "Pillar 1 • Biosecurity & Governance",
        "pillar_color": "#BE123C",
        "pillar_bg": "#FFF1F2",
        "sdg_target": "SDG 14.4 & 14.7",
        "score": "8.50 / 10",
        "sev": "9.5 / 10",
        "title_bn": "ভ্যানামেই বায়োসিকিউরিটি ও এক্সপোর্ট-কমপ্লায়েন্স স্টার্টার কিট (সেন্সর + লগবুক)",
        "title_en": "Vannamei Biosecurity, Gate-Barrier & Permit-Compliance Kit",
        "bd_tag": "24x-30x উৎপাদন ব্যবধান: বাগদা ~500 kg/ha বনাম ভ্যানামেই 12-15 t/ha!",
        "difficulty": "মাঝারি",
        "build_time": "3-4 দিন",
        "target_size": "কনট্রোল প্যানেল + লাইনার/গেট মনিটর",
        "img_prefix": None,
        "nb3_specs": [
            "Shot 1 (Hero): Cleanlined modern Bangladesh Vannamei shrimp pond w/ HDPE perimeter biosecurity fence, white-teal solar monitoring gate panel, disinfectant footbath, & intake micro-screen",
            "Shot 2 (Close-Up): Tight macro of white IP65 biosecurity control box, salinity/DO/temp probe junction, green disinfectant gate sensor & waterproof QR log scanner",
            "Shot 3 (Engineering CAD): Exploded view — IP65 box, ESP32-S3, SIM/LoRa PCB, pH/EC/Temp probes, reed gate switch, intake mesh screen & QR audit printer",
        ],
        "simple_what": (
            "বাংলাদেশে ভারতের চেয়ে **2.45 গুণ বেশি চিংড়ির জমি (>250,000 ha বনাম 102,000 ha!)**, তবুও আমাদের রপ্তানি অনেক কম! "
            "কারণ আমাদের পুরোনো বাগদার ফলন মাত্র **~500 kg/ha**, যেখানে **ভ্যানামেই (Vannamei)** চিংড়ির ফলন **12 থেকে 15 টন/ha (24-30 গুণ বেশি!)**। "
            "কিন্তু ভাইরাস ছড়িয়ে পড়ার ভয়ে প্রায় **10 বছর** ধরে ভ্যানামেই অনুমোদন আটকে ছিল! আমাদের এই স্টার্টার কিটটি ঘেরের **ইনটেক-ফিল্টার, "
            "ফুট-বাথ, পানি-বদল ও বায়োসিকিউরিটি নিয়ম ডিজিটালভাবে লগ ও প্রমাণ করে** — যাতে সরকার, BFFEA ও বিদেশি ক্রেতা নিশ্চিন্তে অনুমোদন ও ভালো দাম দেন!"
        ),
        "everyday_example": "হাসপাতালের অপারেশন থিয়েটারে ঢুকতে যেমন মাস্ক-স্যানিটাইজার চেকলিস্ট মানা হয়—ভ্যানামেই ঘেরকে ভাইরাসমুক্ত রাখতে এটি ঠিক তেমনই একটি **ডিজিটাল বায়োসিকিউরিটি চেকপোস্ট!**",
        "bd_problem": (
            "দেশি চিংড়ি রপ্তানি **FY 2015-16 এর $529M থেকে কমে <$300M**; তালিকাভুক্ত এক এক্সপোর্টারের H1 FY24-25 EPS **Tk +4.28 থেকে Tk -3.94** এবং আরেকটির Q2 মুনাফা **-64%**! "
            "কারণ কাঁচামাল সংকট ও ধীর অনুমোদন (BFFEA 2025)। বাগদার বদলে ভ্যানামেই পাইলটে ~2-2.5M স্টকিংয়ে **~Tk 45 lakh** বিক্রয় দেখা গেছে [T4]।"
        ),
        "how_it_works": [
            "ধাপ 1 (বায়োসিকিউরিটি গেট): ঘেরের প্রবেশপথে ম্যাগনেটিক রিড সুইচ ও QR লগ দিয়ে প্রতিবার কে ঢুকল ও ফুট-বাথ/ডিসইনফেক্ট্যান্ট ব্যবহার হলো কি না লগ হয়।",
            "ধাপ 2 (পানি ও কাঁকড়া ব্যারিয়ার): ইনটেক পাইপে সূক্ষ্ম 200-300 µm ফিল্টার + ক্র্যাব ফেন্স চেক এবং EC/pH/Temp ক্রমাগত ট্র্যাকিং।",
            "ধাপ 3 (G-01 AquaPatho লিংক): PL ছাড়ার আগে WSSV/EHP র‍্যাপিড টেস্টের ফলাফল সরাসরি অডিট প্যাকেজে অ্যাটাচ হয়।",
            "ধাপ 4 (BFFEA/EU অডিট প্যাক): 1 ক্লিকে 90 দিনের পূর্ণ বায়োসিকিউরিটি, ওষুধ-মুক্ত (Zero Antibiotic!) ও ট্রেসিবিলিটি PDF/QR এক্সপোর্ট!",
        ],
        "competitors_and_moat": "Global: Aquaconnect ($24-32M, India) ও Jala ($19.1M, ID) পুকুর ড্যাশবোর্ড বানায় — কিন্তু **বাংলাদেশের DoF ভ্যানামেই অনুমোদন/কমপ্লায়েন্স-স্পেসিফিক** কোনো সাশ্রয়ী কিট নেই!",
        "business_model": "B2B SaaS + Starter Kit: BFFEA সদস্য ও পাইলট ভ্যানামেই ক্লাস্টারে কিট + মৌসুমি কমপ্লায়েন্স অডিট ফি। (**WTP = `DATA_GAP`** — 2-3টি BFFEA প্ল্যান্টে পাইলট প্রয়োজন)।",
        "impact_metrics": "ভাইরাস-ভীতি দূর করে নিরাপদ ভ্যানামেই রূপান্তর ত্বরান্বিত হলে বাংলাদেশের রপ্তানি আয় বহুগুণ বাড়ার পথ খোলে (BFFEA লক্ষ্য: $5B/5-yr aspirational)।",
        "diagram": {
            "title": "G-04 VANNAMEI BIOSECURITY & COMPLIANCE KIT",
            "dims": "Gate + Pond Node | Audit Ledger",
            "power": "12V 10W Solar -> 12V 7.5Ah SLA -> 5V Buck (Offline SD + Cellular Sync)",
            "inputs": [
                ("Gate Reed + Footbath Sw", "GPIO 27/26 (Entry Log)"),
                ("EC/TDS + pH + DS18B20", "GPIO 34/35/4 (Water)"),
                ("G-01 AquaPatho Result", "QR Upload (WSSV Free)"),
                ("Intake Filter Check", "Manual NFC Tap Verify"),
            ],
            "mcu": ("ESP32 + MicroSD", "Tamper-Proof Audit Log"),
            "outputs": [
                ("SIM800L / 4G Sync", "Daily Compliance Cloud"),
                ("Entry Pass/Alert LED", "GPIO 25 (Bio-Check)"),
                ("Offline CSV Backup", "DoF Inspection Ready"),
                ("1-Click EU/US PDF", "Antibiotic-Free Proof"),
            ],
            "comms": ("SD + GSM + QR", "Permit & Export Ready"),
            "accent": "#BE123C",
        },
        "bom": [
            ("ESP32 NodeMCU + MicroSD + SIM800L", "1 set", "RoboticsBD", "In Stock Online", 1180, 1180),
            ("pH Sensor + TDS/EC + DS18B20 Probes", "1 set", "RoboticsBD / TechShopBD", "In Stock Online", 3680, 3680),
            ("Gate Magnetic Reed Sw + Footbath Optical Sw", "1 set", "RoboticsBD / Local", "Local BD", 320, 320),
            ("12V 10W Solar + Charger + 7.5Ah Batt", "1 set", "Nawabpur Wholesale", "Wholesale BD", 2150, 2150),
            ("IP65 Enclosure + NFC Tags + PG7 Glands", "1 set", "Nawabpur / Daraz", "Local BD", 820, 820),
            ("250µm Intake Nylon Filter Bag (Bio-Screen)", "2 pcs", "Local Textile / Mesh", "Local BD", 450, 450),
        ],
        "build_steps": [
            "নিয়মের ছক তৈরি: DoF-এর ভ্যানামেই পাইলট গাইডলাইন অনুযায়ী 12-পয়েন্ট ডিজিটাল চেকলিস্ট বানান (ইনটেক ফিল্টার, ক্র্যাব ফেন্স, পা ধোয়া, SPF PL প্রমাণ)।",
            "ঘের গেট ও ওয়াটার লগ: ESP32 তে প্রতি প্রবেশে সময় ও সেন্সর রিডিং SD কার্ডে সেভ করুন।",
            "কাঁকড়া বেষ্টনী: নীল পলিথিন/HDPE ফেন্স (W-26 মুড ক্র্যাব রোধ) চেকলিস্টে বাধ্যতামূলক রাখুন!",
            "BFFEA পিচ: 1টি লাইসেন্সপ্রাপ্ত ভ্যানামেই ঘেরে 1 ক্রপ (90-120 দিন) চালিয়ে EU অডিট রিপোর্ট ডেমো দেখান।",
        ],
        "story": "বাস্তব দৃশ্যপট (খুলনা রপ্তানি ক্লাস্টার — illustrative): একটি প্রসেসিং প্ল্যান্ট নিজের 5টি চুক্তিবদ্ধ ভ্যানামেই ঘেরে এই কিট দিয়ে DoF অনুমোদন ও বিদেশি অডিট পাস দ্রুত করে কাঁচামাল সংকট কমাবে!",
        "economics": {
            "bulk_cost": "~6,400 BDT / Pond Node",
            "sell_price": "B2B Audit SaaS (WTP = DATA_GAP)",
            "payback": "উচ্চ ভ্যানামেই ফলন + দ্রুত অডিট পাস!",
            "margin": "Hardware + Annual Compliance SaaS",
        },
        "upgrade_2026": "একই কিটে **G-05** এর মতো অপটিক্যাল DO প্রোব ক্যাপ ও **G-01** ল্যাটারাল ফ্লো রেজাল্ট যুক্ত করে 'Export-Ready Shrimp OS' বানান।",
        "honest_limit": "সততা নোট: সরকারি অনুমতি/লাইসেন্স প্রযুক্তি একা দেয় না — আমাদের কিট শুধু **বায়োসিকিউরিটি প্রমাণ সহজ করে**, নীতিগত অনুমোদনে BFFEA ও DoF সহযোগিতা অপরিহার্য।",
    },
    {
        "code": "G-05",
        "origin_tag": "UPGRADED V1 W-01 (Anti-Aqualink/Offline)",
        "pillar": "Pillar 2 • Smart Aquaculture",
        "pillar_color": "#0891B2",
        "pillar_bg": "#ECFEFF",
        "sdg_target": "SDG 14.4 & 14.7",
        "score": "8.5 / 10 (Bundle!)",
        "sev": "8.5 / 10",
        "title_bn": "অ্যাকুয়া-গার্ড (V2): অফলাইন-ফার্স্ট পুকুর বয়া, লোডশেডিং SMS ও অটো এয়ারেটর",
        "title_en": "AquaGuard V2 Offline-First Pond Buoy + Power-Cut SMS & Auto Aerator",
        "bd_tag": "ময়মনসিংহ-যশোরের গ্রামীণ নেটওয়ার্ক-বিহীন পুকুর ও এয়ারেটর ব্যাকআপ",
        "difficulty": "সহজ - মাঝারি",
        "build_time": "3 দিন",
        "target_size": "20 x 45 cm বয়া + পাড়ের রিলে বক্স",
        "img_prefix": "W01",
        "nb3_specs": [
            "Genuine Nano Banana 3 Hero, Close-Up & Exploded CAD renders preserved from V1!",
        ],
        "simple_what": (
            "রাত 3:00 টায় পুকুরের পানি নষ্ট হলে বা কারেন্ট গেলে চাষি ঘুমিয়ে থাকেন। এই ভাসমান সোলার বয়াটি **ইন্টারনেট ছাড়াই** "
            "পানির তাপমাত্রা, pH, লবণাক্ততা (TDS) ও ঘোলাটে ভাব মাপে! বিপদ হলে বা **এয়ারেটরের কারেন্ট চলে গেলেই** সরাসরি 2G বাংলা SMS/ভয়েস "
            "পাঠায় ও পাড়ের এয়ারেটর চালু করে দেয়! **V2 বড় আপগ্রেড:** আমরা জেনে গেছি যে **শুধু পুকুর ড্যাশবোর্ড বিক্রি করে জেতা কঠিন** "
            "(বিশ্বজুড়ে Aquaconnect, Jala ও দেশে Aqualink আছে!) — তাই V2 তে এটা **G-01 AquaPatho + WSSV ঝুঁকি সতর্কতা + পাওয়ার-আউটেজ SMS** এর সাথে বান্ডিল করা হয়েছে!"
        ),
        "everyday_example": "বাসায় যেমন থার্মোমিটারের পাশাপাশি জ্বর হলে অটো ফ্যান চালু হয় — এখানে ইন্টারনেট ছাড়াই SMS যায় ও এয়ারেটর চালু হয়!",
        "bd_problem": (
            "মোট মাছের **59.34% (29.78 lakh MT)** আসে চাষকৃত পুকুর থেকে (DoF FY23-24)। তবে **সততা নোট:** BD-তে এককভাবে পুকুরের অক্সিজেন-মড়কের জাতীয় BDT ক্ষতি ও সঠিক চাষি WTP **`DATA_GAP`**! "
            "বিপদের আসল বাস্তবতা: **Aqualink BD** এর মাঠ অভিজ্ঞতায় **গ্রামীণ দুর্বল ইন্টারনেট, কৃষকের সন্দেহ ও হার্ডওয়্যার ফান্ডিং সংকট** বড় বাধা।"
        ),
        "how_it_works": [
            "ধাপ 1 (অফলাইন-ফার্স্ট): ESP-NOW (200 m, Wi-Fi ছাড়াই!) দিয়ে বয়া থেকে পাড়ের রিলে বক্সে ডেটা যায়।",
            "ধাপ 2 (WSSV + তাপ ঝুঁকি): তাপমাত্রা ও লবণাক্ততার হঠাৎ পতন ধরলে চিংড়ি ঘেরে WSSV ট্রিগার অ্যালার্ট দেয়!",
            "ধাপ 3 (কারেন্ট-কাট SMS): পাড়ের বক্সে AC সেন্সর থাকে — লোডশেডিংয়ে এয়ারেটর বন্ধ হলেই SIM800L বাংলা SMS পাঠায়।",
            "ধাপ 4 (ন্যূনতম SKU): **Libelium (Jun 2020) এর শিক্ষা:** শুরুতে অতিরিক্ত প্রোব বাদ দিয়ে শুধু সহজ ও বদলযোগ্য সেন্সর রাখুন!",
        ],
        "competitors_and_moat": (
            "Global (9/10 Crowded!): **Aquaconnect** ($24-32M, FY25 ₹313.8 Cr+), **Jala** ($19.1M), **AquaExchange** ($8M Mar 2026), **Libelium**। "
            "BD: **Aqualink BD** (90+ clients, Tejgaon) ও **Fishtech BD**। **Moat:** Standalone IoT বিক্রি বাদ -> **G-01 AquaPatho + Biologicals + Disease Insurance বান্ডিল!**"
        ),
        "business_model": "Hardware + **ডিলার-চ্যানেল বান্ডিল** (ফিড/মেডিসিন ডিলারদের মাধ্যমে বিক্রি, যাতে Aqualink-এর মতো শিক্ষা খরচ কমে!)। WTP = `DATA_GAP` (ত্রিশাল/ভালুকায় পাইলট করুন)।",
        "impact_metrics": "দ্রুত প্রাক-সতর্কতা + পাওয়ার-আউটেজ SMS → বাণিজ্যিক পুকুর ও চিংড়ি ঘেরের অকাল মৃত্যু কমাতে সহায়তা করে (পাইলটে মাপা আবশ্যক!)।",
        "diagram": {
            "title": "G-05 AQUAGUARD V2 OFFLINE BUOY & SHORE HUB",
            "dims": "20 x 45 cm Buoy | ESP-NOW + 2G",
            "power": "6V 5W Solar -> TP4056 -> 2x18650 (Shore: 220V AC Sense + Backup Li-ion)",
            "inputs": [
                ("DS18B20 + pH + TDS", "GPIO 4 / 34 / 35"),
                ("Optical Turbidity", "GPIO 32 (Algae Risk)"),
                ("220V Aerator Mains", "Opto -> Shore GPIO 33"),
                ("Tamper / Tilt Sw", "GPIO 27 (Theft Alert)"),
            ],
            "mcu": ("ESP32 (Buoy + Shore)", "Offline-First Edge Logic"),
            "outputs": [
                ("Shore 2-Ch Relay", "GPIO 23 -> Aerator"),
                ("SIM800L Bangla SMS", "UART (Power Cut / Risk)"),
                ("Local Horn + LED", "GPIO 25/26"),
                ("AquaPatho Link", "WSSV Salinity Trigger"),
            ],
            "comms": ("ESP-NOW + 2G SMS", "No Rural Wi-Fi Needed"),
            "accent": "#0891B2",
        },
        "bom": [
            ("ESP32 NodeMCU (Buoy + Shore Hub)", "2 pcs", "RoboticsBD", "In Stock Online", 480, 960),
            ("pH Sensor Kit (BNC Glass) + DS18B20", "1 set", "TechShopBD / RoboticsBD", "In Stock Online", 2330, 2330),
            ("TDS/EC Module + Optical Turbidity Kit", "1 set", "RoboticsBD", "In Stock Online", 2170, 2170),
            ("SIM800L GSM + Antenna + AC Sense Opto", "1 set", "RoboticsBD / Patuatuli", "In Stock Online", 640, 640),
            ("5V Relay + 6V 5W Solar + TP4056 + 2x18650", "1 set", "Nawabpur / RoboticsBD", "Wholesale BD", 1200, 1200),
            ("4\" PVC Hull, Foam, PG7 Glands, Tilt Sw", "1 set", "Local Hardware / DIY", "Local BD", 680, 680),
        ],
        "build_steps": [
            "OpenCTD ও Cave Pearl প্রজেক্টের ওপেন ডিজাইন দেখে সিলিং ও RTC ক্লক-ড্রিফট শিখুন (GitHub LICENSE যাচাই করে!)।",
            "নিচের ক্যাপে PG7 গ্ল্যান্ড ও সিলিকন দিয়ে 24 ঘণ্টা বালতি-টেস্ট করুন (টিস্যু শুকনো থাকলেই পুকুরে নামান!)।",
            "চুরি রোধে ভেতরে Tilt/Tamper অ্যালার্ম রাখুন যেন কেউ তুলে নিলেই SMS যায়।",
            "বৃষ্টি-শ্যাওলা রক্ষণাবেক্ষণ: মাসে 1 বার প্রোব ব্রাশ দিয়ে পরিষ্কার করার সহজ রিমাইন্ডার SMS দিন!",
        ],
        "story": "বাস্তব দৃশ্যপট (ত্রিশাল, ময়মনসিংহ — illustrative): রাতে লোডশেডিংয়ে এয়ারেটর বন্ধ হওয়ার 60 সেকেন্ডেই SMS আসে — চাষি জেনারেটর চালু করে মাছ বাঁচান!",
        "economics": {
            "bulk_cost": "~5,600 BDT (Proto 7,980)",
            "sell_price": "Bundle Only (WTP = DATA_GAP)",
            "payback": "পাইলটে FCR ও মৃত্যুহার মেপে নিশ্চিত করুন",
            "margin": "Avoid standalone SaaS trap!",
        },
        "upgrade_2026": "প্রিমিয়াম ঘেরে replaceable-cap **Optical DO sensor (RS485/Gravity 24,480 BDT)** যোগ করুন যাতে শ্যাওলা জমলেও ক্যাপ বদলানো সহজ হয়!",
        "honest_limit": "সততা নোট: প্রোবে **Biofouling (শ্যাওলা)** জমলে 3-6 মাসে রিডিং ভুল হয়, পুকুরে চুরির ঝুঁকি থাকে এবং সাধারণ কিটে সরাসরি DO নেই — **একা বিক্রি না করে G-01/SynbioFeed-এর সাথে বান্ডিল করুন!**",
    },
    {
        "code": "G-06",
        "origin_tag": "UPGRADED V1 W-02 (Anti-eFishery Stack!)",
        "pillar": "Pillar 2 • Smart Aquaculture",
        "pillar_color": "#0891B2",
        "pillar_bg": "#ECFEFF",
        "sdg_target": "SDG 14.4 & 14.2",
        "score": "8.0 / 10 (Bundle!)",
        "sev": "7.5 / 10",
        "title_bn": "অ্যাকুসেন্স (V2): অডিট-প্রুফ সোলার অ্যাকোস্টিক ফিডার + সিনবায়োফিড বান্ডিল",
        "title_en": "AcuSense V2 Sub-€150 Audit-Proof Smart Feeder + SynbioFeed Bundle",
        "bd_tag": "Avg ফিড Tk 85,000/t (+25% দাম!) — খাবারের অপচয় ও eFishery-স্ক্যাম রোধ",
        "difficulty": "মাঝারি",
        "build_time": "4 দিন",
        "target_size": "20L হপার | 4-5 m স্প্রেড",
        "img_prefix": "W02",
        "nb3_specs": [
            "Genuine Nano Banana 3 Hero, Close-Up & Exploded CAD renders preserved from V1!",
        ],
        "simple_what": (
            "বাংলাদেশে মাছের খাবারের দাম **+25% বেড়ে গড়ে Tk 85,000/ton (Tk 85/kg)**! মানুষ হাতে খাবার ছিটালে মাছ ক্ষুধার্ত না থাকলেও অতিরিক্ত খাবার পড়ে পচে যায়। "
            "AcuSense এর পানির নিচের ছোট্ট 'কান' (Piezo হাইড্রোফোন) মাছের খাওয়ার শব্দ শুনে খাবার দেয় ও পেট ভরলে বন্ধ করে! "
            "**V2 গেম-চেঞ্জার ('Anti-eFishery Stack'):** ইন্দোনেশিয়ার ইউনিকর্ন **eFishery ($1.4B)** ভুয়া ফিডার সংখ্যা দেখিয়ে ধসে গেছে! আমাদের প্রতিটি ফিডার "
            "**প্রতি ঘণ্টায় ক্রিপ্টোগ্রাফিক ডিভাইস হার্টবিট + সরাসরি মোবাইল-মানি পেমেন্ট** লগ করে — যাতে 1টিও ভুয়া ইউনিট দেখানো অসম্ভব!"
        ),
        "everyday_example": "মা যেমন বাচ্চা না খেলে জোর করে খাওয়ান না—এটি শব্দ শুনে থামে; আর ব্যাংক স্টেটমেন্টের মতো প্রতি ঘণ্টায় সত্যি-মিথ্যা অডিট প্রুফ পাঠায়!",
        "bd_problem": (
            "USDA/Daily Star (2024): গড় অ্যাকুয়া-ফিড **Tk 85,000/t (+25%)**; হ্যাচারি স্টার্টার **Tk 73-94/kg**! "
            "তুলনায় বার্মিজ/বুড়িগঙ্গার আক্রমণাত্মক সাকারমাছ (**~Tk 70/kg**!) গড় ফিডের চেয়েও সস্তা (`W-35` কাঁচামাল সুযোগ)! "
            "**সততা নোট:** BD-র প্রজাতিভিত্তিক গড় FCR অপচয় % **`DATA_GAP`** — পাইলটে আগে মাপুন!"
        ),
        "how_it_works": [
            "ধাপ 1 (টাইমার + স্টার্টার): নির্ধারিত সময়ে MG996R গেট খুলে অল্প খাবার 775 মোটরে ছিটায়।",
            "ধাপ 2 (অ্যাকোস্টিক + ব্যান্ডপাস): পানির নিচের Piezo হাইড্রোফোন 800 Hz-4 kHz ফিল্টার দিয়ে খাওয়ার শব্দ শোনে ও এয়ারেটর চললে 5 মিনিট পজ রাখে!",
            "ধাপ 3 (SynbioFeed ও ROI লেজার): প্রতিদিন ঠিক কত কেজি খাবার গেল (Tk/kg) তা লগ করে এবং প্রোবায়োটিক/সিনবায়োটিক বান্ডিলে FCR যাচাই করে।",
            "ধাপ 4 (Anti-eFishery Heartbeat): প্রতিটি ডিসপেন্স ইভেন্ট সাইনড লগ + GPS-স্ট্যাম্পসহ সার্ভারে যায় (বিনিয়োগকারী অডিট!)।",
        ],
        "competitors_and_moat": (
            "**eFishery (FAILED 2025!):** ~$315M raised, >75% fake sales (~$600M), মাত্র 6,300 আসল ফিডার (vs 400k claimed), প্রতিষ্ঠাতার 9->6 বছর জেল! "
            "**AQ1 Systems** ও **Eruvaka** (দাবি $2K-$3.5K/acre savings — self-reported, not RCT); ইউরোপের সাধারণ 12V টাইমার ফিডারই **€190-€250** ex-works! "
            "**Moat:** আমাদের প্রোটোটাইপ **~6,360 BDT (~€48-€55!)** — **sub-€150** + অ্যাকোস্টিক AI + প্রোবায়োটিক বান্ডিল + Anti-eFishery স্বচ্ছতা!"
        ),
        "business_model": "ফিডার বিক্রি/ভাড়া + **SynbioFeed প্রোবায়োটিক/বায়োলজিক্যালস** বান্ডিল (Aquaconnect-এর **$4.5M Gujarat bio** ও Fishtech BD-র মতো!). WTP = `DATA_GAP`।",
        "impact_metrics": "খাবার অপচয় কমিয়ে (মুক্তাগাছা/ত্রিশাল পাইলটে যাচাইযোগ্য!) খামারির সবচেয়ে বড় খরচ (ফিড!) ও তলদেশ দূষণ কমায়।",
        "diagram": {
            "title": "G-06 ACUSENSE V2 AUDIT-PROOF SMART FEEDER",
            "dims": "20L Drum | Sub-€150 Target",
            "power": "12V 10W Solar -> 12V 7.5Ah SLA -> Buck 5V (ESP32-S3 + Signed Telemetry)",
            "inputs": [
                ("Piezo Hydrophone + Amp", "GPIO 1 (800Hz-4kHz)"),
                ("DS3231 RTC Clock", "I2C (Feed Schedule)"),
                ("DS18B20 Water Temp", "GPIO 4 (Appetite)"),
                ("Low-Feed Ultrasonic", "GPIO 5/6 (Hopper %)"),
            ],
            "mcu": ("ESP32-S3 N16R8", "TinyML + Signed Log"),
            "outputs": [
                ("MG996R Servo Gate", "GPIO 12 (PWM Drop)"),
                ("775 Spreader Motor", "GPIO 14 -> MOSFET"),
                ("0.96\" OLED (Tk/kg)", "Daily ROI Ledger"),
                ("Crypto Heartbeat API", "Anti-eFishery Audit"),
            ],
            "comms": ("Wi-Fi / 2G Sync", "Verified Investor Data"),
            "accent": "#0891B2",
        },
        "bom": [
            ("ESP32-S3 DevKitC N16R8 (TinyML Audio)", "1 pc", "TechShopBD", "In Stock Online", 940, 940),
            ("DS3231 RTC + 0.96\" OLED + Ultrasonic", "1 set", "TechShopBD / RoboticsBD", "In Stock Online", 590, 590),
            ("Piezo Disc + MAX9814 Mic Amp + Epoxy", "1 set", "RoboticsBD / Patuatuli", "In Stock Online", 480, 480),
            ("MG996R Metal Gear Servo Motor", "1 pc", "TechShopBD", "In Stock Online", 420, 420),
            ("775 DC Motor + MOSFET + 5V Buck + Disc", "1 set", "Nawabpur / 3D Print", "Wholesale BD", 920, 920),
            ("DS18B20 Waterproof Temp Probe", "1 pc", "RoboticsBD", "In Stock Online", 180, 180),
            ("12V 7.5Ah SLA + 10W Solar Panel", "1 set", "Nawabpur / TechXzon", "Wholesale BD", 2150, 2150),
            ("20L Drum, Tripod & PETG Funnel", "1 set", "Local / Fab Lab", "Local BD", 680, 680),
        ],
        "build_steps": [
            "20L ড্রামের নিচে PETG ফানেল, স্লাইডিং সার্ভো গেট ও 775 মোটরের ফিনড ডিস্ক ফিট করুন; ঢাকনায় রাবার গ্যাসকেট দিন!",
            "Piezo ডিস্ক শিল্ডেড তারসহ ইপোক্সিতে পট করুন — এটি 1.5 m ভেতরে 30 cm গভীরে ঝুলবে।",
            "Edge Impulse দিয়ে 'খাওয়ার শব্দ' বনাম 'বাতাস/নীরবতা' ক্লাসিফাই করুন এবং কোডে **5-মিনিট এয়ারেটর পজ** রাখুন।",
            "প্রতিটি ডিসপেন্সের SHA-256 হ্যাশড লগ রাখুন — Hult Prize জাজদের **'We learned from eFishery!'** বলে দেখান!",
        ],
        "story": "বাস্তব দৃশ্যপট (মুক্তাগাছা, ময়মনসিংহ — illustrative): 1টি 20-দিনের পাইলটে হাতে ছিটানো বনাম AcuSense তুলনা করে আসল FCR ও Tk/kg খাবার সাশ্রয় মেপে প্রমাণ করুন!",
        "economics": {
            "bulk_cost": "~4,900 BDT (~€38-45!)",
            "sell_price": "Sub-€150 + SynbioFeed Bundle",
            "payback": "Measure real BD FCR in pilot!",
            "margin": "Audit-proof EBITDA (Anti-eFishery)",
        },
        "upgrade_2026": "পাশের **W-35** বুড়িগঙ্গা সাকারমাছ প্রসেসড-ফিড (ভারী ধাতু স্ক্রিনিং শেষে!) ও প্রোবায়োটিক অ্যাডিটিভ (`SynbioFeed`) এক সাথে পাইলট করুন!",
        "honest_limit": "সততা নোট: এয়ারেটর ও ভারী বৃষ্টির শব্দ হাইড্রোফোন কনফিউজ করতে পারে + BD-র কোনো স্বাধীন FCR বেঞ্চমার্ক এখনো নেই; তাই প্রথমে টাইমার+অ্যাকোস্টিক হাইব্রিড হিসেবে পাইলট করুন!",
    },
    {
        "code": "G-07",
        "origin_tag": "UPGRADED V1 W-04 (Anti-Elite-Capture!)",
        "pillar": "Pillar 2 • Smart Aquaculture",
        "pillar_color": "#0891B2",
        "pillar_bg": "#ECFEFF",
        "sdg_target": "SDG 14.2 & 14.3",
        "score": "8.5 / 10",
        "sev": "8.5 / 10",
        "title_bn": "স্লুইস-লক: উপকূলীয় অটো লবণাক্ততা গেট ও ট্যাম্পার-প্রুফ লগ (ধান বনাম চিংড়ি)",
        "title_en": "SluiceLock Automated Coastal Salinity Gate & Tamper-Proof Log",
        "bd_tag": "সাতক্ষীরা-খুলনায় নোনা পানি ঢোকার সংঘাত ও WSSV লবণ-শক রোধ",
        "difficulty": "মাঝারি",
        "build_time": "4-5 দিন",
        "target_size": "50 x 65 cm পাইলট গেট (স্কেলেবল)",
        "img_prefix": None,
        "nb3_specs": [
            "Shot 1 (Hero): Satkhira coastal canal embankment sluice frame separating olive-brown brackish water from emerald freshwater paddy field; cyan HDPE vertical gate, stainless lead screw, teal motor hood, solar pole & twin PVC stilling pipes",
            "Shot 2 (Close-Up): Macro of stainless threaded lead-screw shaft, hex bronze nut collar, EPDM rubber side-seal gaskets & waterproof 12V worm-gear coupling with water droplets",
            "Shot 3 (Engineering CAD): Exploded isometric CAD of solar panel, LoRa antenna, IP65 box w/ ESP32, worm-gear motor, lead screw, sliding HDPE plate, EPDM seals & twin EC probes",
        ],
        "simple_what": (
            "উপকূলে চিংড়ির ঘেরে নোনা পানি লাগে, কিন্তু পাশের ধানক্ষেত বা মিঠা পুকুরে নোনা পানি ঢুকলেই সব নষ্ট! "
            "SluiceLock হলো 2 পাশে লবণ-সেন্সরওয়ালা একটি অটোমেটিক স্লুইস গেট — খালের পানিতে লবণ বাড়লেই নিজে বন্ধ হয়, মিঠা এলে খুলে যায়! "
            "**V2 বড় আপগ্রেড:** আমাদের রিসার্চ বলছে হার্ডওয়্যারের চেয়ে বড় সমস্যা **সামাজিক সংঘাত ('Elite Capture')** — প্রভাবশালীরা রাতের আঁধারে জোর করে গেট খুলে দেন! "
            "তাই V2 তে যুক্ত হয়েছে **Tamper-Evident গেট-লগ (কে কখন খুলল তার SMS!) ও WSSV লবণাক্ততা-শক সতর্কতা**!"
        ),
        "everyday_example": "ঠিক যেমন এটিএম বুথের দরজা অটোমেটিক ও সিসিটিভি লগসহ থাকে — এটি হলো **গ্রামের স্লুইস গেটের স্বচ্ছ ডিজিটাল পাহারাদার!**",
        "bd_problem": (
            "SRDI 2024 রিপোর্ট রিলিজ হয়েছে তবে **জেলাওয়ারি 2024 বনাম 2009/2000 হেক্টর (2-16+ dS/m) টেবিল PDF-এ `DATA_GAP`!** "
            "তবে সাতক্ষীরা (শ্যামনগর), খুলনা (দাকোপ/কয়রা) ও বাগেরহাটে ঘের-বনাম-ধান সংঘাত এবং হঠাৎ লবণ-পতনে **WSSV প্রাদুর্ভাব (`PMC8780693`)** বাস্তব ও ভয়াবহ!"
        ),
        "how_it_works": [
            "ধাপ 1 (ডুয়াল EC): খাল ও পুকুরের ছিদ্রযুক্ত স্টিলিং পাইপে থাকা SS-316 EC প্রোব প্রতি 2 মিনিটে লবণাক্ততা ও তাপমাত্রা মাপে।",
            "ধাপ 2 (সেলফ-লকিং গেট): ওয়ার্ম-গিয়ার মোটর + লিড-স্ক্রু থাকার ফলে কারেন্ট না থাকলেও কেউ হাত দিয়ে গেট ঠেলতে পারবে না!",
            "ধাপ 3 (ট্যাম্পার অ্যালার্ট): জোর করে ওভাররাইড করলে WMCA (পানি ব্যবস্থাপনা কমিটি)-র সবার ফোনে একসাথে SMS যায়!",
            "ধাপ 4 (WSSV শক অ্যালার্ট): ভারী বৃষ্টিতে ঘেরের লবণাক্ততা হঠাৎ নেমে গেলে চাষিকে সতর্ক করে।",
        ],
        "competitors_and_moat": "Global Cat 04: `DATA_GAP` (BWDB/Deltares/Mekong Delta আরও স্ক্যান করতে হবে — Sprint 2)। BD-তে প্রচলিত গেট সম্পূর্ণ ম্যানুয়াল কাঠের পাটাতন!",
        "business_model": "B2G / WMCA / NGO (BWDB, LGED, WorldFish, BRAC) রেট্রোফিট কিট বিক্রি! (**WTP = `DATA_GAP`**)।",
        "impact_metrics": "রাতের স্লুইস-দুর্নীতি কমিয়ে ধান ও মিঠা মাছের পাশাপাশি চিংড়ির WSSV-ঝুঁকি কমায়।",
        "diagram": {
            "title": "G-07 SLUICELOCK COASTAL SALINITY & TAMPER GATE",
            "dims": "50 x 65 cm | Self-Locking Screw",
            "power": "12V 15W Solar -> Charge Ctrl -> 12V 7.5Ah SLA -> BTS7960/L298N Driver",
            "inputs": [
                ("Canal EC + Temp", "GPIO 34 / 4 (Brackish)"),
                ("Pond EC Probe", "GPIO 35 (Fresh Side)"),
                ("Top/Bot Limit Sw", "GPIO 18/19 (Auto Stop)"),
                ("Override Tamper Sw", "GPIO 33 (Elite Alert!)"),
            ],
            "mcu": ("ESP32 + LoRa Node", "EC Comp + Audit Log"),
            "outputs": [
                ("12V Worm-Gear Motor", "GPIO 25/26 -> Driver"),
                ("WMCA SMS Broadcast", "Tamper / WSSV Shock"),
                ("LoRa SX1278 Link", "SPI (3-5 km Union Hub)"),
                ("Strobe Safety LED", "GPIO 32 (Moving Gate)"),
            ],
            "comms": ("LoRa + SMS Log", "Anti-Conflict Proof"),
            "accent": "#0891B2",
        },
        "bom": [
            ("ESP32 + LoRa SX1278 + SIM800L", "1 set", "RoboticsBD", "In Stock Online", 1940, 1940),
            ("Dual EC/TDS Probes + DS18B20 Temp", "2 sets", "RoboticsBD", "In Stock Online", 2880, 2880),
            ("12V Worm-Gear Wiper Motor + Driver", "1 set", "Dholaikhal / RoboticsBD", "Old Dhaka Hub", 1830, 1830),
            ("SS Threaded Lead Screw + Brass Nut", "1 set", "Dholaikhal Mechanical", "Old Dhaka Hub", 850, 850),
            ("12V 15W Solar + Charger + 7.5Ah Batt", "1 set", "Nawabpur Wholesale", "Wholesale BD", 2450, 2450),
            ("HDPE Gate + EPDM Seal + Tamper Sw + Box", "1 set", "Local Hardware / DIY", "Local BD", 1120, 1120),
        ],
        "build_steps": [
            "OpenCTD রেফারেন্স দেখে SS-316/গ্রাফাইট প্রোব ক্যালিব্রেট করুন যাতে লবণাক্ত পানিতে মরিচা না ধরে!",
            "ধোলাইখাল থেকে গাড়ির ওয়াইপার ওয়ার্ম-গিয়ার মোটর নিন — এটা বিদ্যুৎ ছাড়াই সেলফ-লক থাকে।",
            "কোডে তাপমাত্রা ক্ষতিপূরণ দিন: `EC_25 = EC / (1 + 0.02*(T-25))`।",
            "শ্যামনগরের WMCA কমিটিকে নিয়ে টেস্ট করুন — **সামাজিক গ্রহণযোগ্যতাই আসল পরীক্ষা!**",
        ],
        "story": "বাস্তব দৃশ্যপট (শ্যামনগর, সাতক্ষীরা — illustrative): রাত 11 টায় জোয়ারে কেউ গেট খোলার চেষ্টা করলেই WMCA-র 5 জনের ফোনে SMS বাজে এবং লিড-স্ক্রু লকড থাকায় ফসল বেঁচে যায়!",
        "economics": {
            "bulk_cost": "~8,200 (Mini) / Full TBD",
            "sell_price": "B2G / WMCA (WTP = DATA_GAP)",
            "payback": "Pending SRDI 2024 field audit",
            "margin": "Retrofit-first saves civil cost",
        },
        "upgrade_2026": "SRDI 2024 এর আসল PDF জেলা ডেটা ও BWDB-র পোল্ডার গেট সাইজ সংগ্রহ করে বড় স্টেইনলেস অ্যাকচুয়েটর মাপুন!",
        "honest_limit": "সততা নোট: বাংলাদেশে স্লুইস গেটের আসল সমস্যা **সামাজিক ক্ষমতা (Elite Capture)** — তাই প্রযুক্তি ছাড়াও ইউনিয়ন/WMCA শাসনব্যবস্থা বাধ্যতামূলক!",
    },
    {
        "code": "G-08",
        "origin_tag": "UPGRADED V1 W-19 (Galda +26.1% Premium!)",
        "pillar": "Pillar 2 • Smart Aquaculture",
        "pillar_color": "#0891B2",
        "pillar_bg": "#ECFEFF",
        "sdg_target": "SDG 14.4 & 14.7",
        "score": "9.0 / 10",
        "sev": "9.0 / 10",
        "title_bn": "অ্যাকুয়া-হ্যাচ (V2): গলদা-রেনু স্মার্ট ইনকিউবেটর জার ও WSSV প্রি-স্ক্রিন হাব",
        "title_en": "AquaHatch V2 Smart Hatchery Jar (Galda Priority + Micro-Bubble O2)",
        "bd_tag": "47 বাগদা (1,035 cr PL) বনাম 36 গলদা (7.21 cr PL) = 143.6:1 ঘাটতি!",
        "difficulty": "সহজ - মাঝারি",
        "build_time": "3 দিন",
        "target_size": "25 x 55 cm অ্যাক্রিলিক জার (20L)",
        "img_prefix": None,
        "nb3_specs": [
            "Shot 1 (Hero): Crystal-clear cylindrical acrylic fish-egg hatching jar glowing under soft amber photoperiod LED ring, rising micro-bubbles, side ESP32 white OLED panel & backup battery tray in a Jessore hatchery",
            "Shot 2 (Close-Up): Macro inside cone base showing ceramic micro-bubble diffuser ring, shimmering oxygen micro-bubbles, submerged quartz heater, stainless DS18B20 & pH probe",
            "Shot 3 (Engineering CAD): Exploded CAD — LED ring, acrylic cylinder, PVC 45° cone base, ceramic diffuser, heater, pH/temp probes, ESP32 OLED box, 12V air pump & backup battery",
        ],
        "simple_what": (
            "মাছের ডিম (রেনু) ও চিংড়ির বাচ্চা (PL) নবজাতক শিশুর মতোই নাজুক — তাপ মাত্র 2-3°C বদলে গেলে বা কারেন্ট গেলে অনেক ডিম মারা যায়! "
            "AquaHatch হলো মাছের ডিমের 'ডিজিটাল ইনকিউবেটর'! এটি **±0.5°C নিখুঁত তাপ, সূক্ষ্ম মাইক্রো-বাবল অক্সিজেন, 0-সেকেন্ড ব্যাটারি ব্যাকআপ (V1 W-03 বায়োফ্লক ব্যাকআপটাকে আমরা এখানেই সরিয়ে এনেছি!)** ও কৃত্রিম দিন-রাত আলো দেয়!"
        ),
        "everyday_example": "হাসপাতালের নবজাতক ইনকিউবেটরের মতোই — ডিম ফুটে বের হওয়া পর্যন্ত নিরাপদ তাপ ও অক্সিজেনের ঘর!",
        "bd_problem": (
            "**বিস্ময়কর DoF FY 2023-24 তথ্য!** দেশের মোট স্পনের **99.88% (664,728 kg)** আসে হ্যাচারি থেকে (প্রাকৃতিক মাত্র **0.12% ~793 kg!**)। "
            "আর **47 বাগদা হ্যাচারি তৈরি করে 1,035.52 crore PL**, যেখানে **36 গলদা হ্যাচারি করে মাত্র 7.21 crore PL (143.62:1 ব্যবধান!)** — অথচ **গলদার রপ্তানি দাম বাগদার চেয়ে +26.1% বেশি (Tk 1,458.16 বনাম Tk 1,156.62/kg!)**! "
            "*(সততা নোট: একক হ্যাচারি মৃত্যুহার % = `DATA_GAP`।)*"
        ),
        "how_it_works": [
            "ধাপ 1 (মাইক্রো-বাবল): নিচের 45° শঙ্কু-বেস ও সিরামিক ডিফিউজার ডিমকে সারাক্ষণ ভাসিয়ে রাখে ও অক্সিজেন দেয়।",
            "ধাপ 2 (তাপ ±0.5°C): DS18B20 দেখে টাইটানিয়াম/কোয়ার্টজ হিটার 27.5-29.0°C স্থির রাখে।",
            "ধাপ 3 (ইমার্জেন্সি ব্যাকআপ!): কারেন্ট গেলে **10 ms এ** 12V DC এয়ার পাম্প চালু হয় — **Biofloc (W-03)** এর চেয়ে হ্যাচারি ও রেনু-পরিবহনে এই ব্যাকআপ অনেক বেশি জরুরি!",
            "ধাপ 4 (G-01 AquaPatho গেট): প্রতিটি PL ব্যাচের সাথে WSSV-মুক্ত QR ট্যাগ যুক্ত হয় (`AquaBreeder` রেডি!)।",
        ],
        "competitors_and_moat": "Global: **XpertSea** ($28-29.6M raised, est. $5.7M rev). BD: **Fishtech (BD)** ইতিমধ্যেই SPF বাগদা ও all-male গলদা PL বিক্রি করে! **Moat:** ক্ষুদ্র/মাঝারি **36 গলদা ও যশোর কার্প হ্যাচারির** জন্য সাশ্রয়ী স্মার্ট ইনকিউবেটর + `AquaPatho` সিড-ট্রেসিবিলিটি!",
        "business_model": "1-জার ও 4-জার হ্যাচারি র‍্যাক + সিড-ট্রেসিবিলিটি QR সার্ভিস। (WTP = `DATA_GAP` — কক্সবাজার ও যশোর হ্যাচারিতে পাইলট প্রয়োজন!)।",
        "impact_metrics": "উচ্চমূল্যের গলদা PL উৎপাদন বাড়ানো ও বিদ্যুৎ-বিভ্রাট/তাপ-ঝড়ে হ্যাচারি ক্ষতি কমানোর লক্ষ্য।",
        "diagram": {
            "title": "G-08 AQUAHATCH V2 (GALDA + ZERO-DELAY O2)",
            "dims": "25 x 55 cm Acrylic Jar | 20L",
            "power": "12V 5A PSU -> Auto Changeover Relay -> 12V 7.5Ah Battery (0-Delay Air!)",
            "inputs": [
                ("DS18B20 Temp Probe", "GPIO 4 (±0.5°C PID)"),
                ("pH Sensor Module", "GPIO 34 (7.0-8.2)"),
                ("220V Mains Opto Sense", "GPIO 33 (Backup Mode)"),
                ("DS3231 Photoperiod", "I2C (12h Fade Ring)"),
            ],
            "mcu": ("ESP32 NodeMCU", "Species Profile Engine"),
            "outputs": [
                ("12V Micro-Bubble Pump", "Always-On + Backup"),
                ("Quartz/Ti Heater SSR", "GPIO 25 (Salt-Safe!)"),
                ("LED Daylight Ring", "GPIO 26 (PWM Fade)"),
                ("OLED + G-01 QR Tag", "Hatch & WSSV Log"),
            ],
            "comms": ("OLED / SMS / QR", "Verified Healthy PL"),
            "accent": "#0891B2",
        },
        "bom": [
            ("ESP32 + DS3231 RTC + OLED + Changeover", "1 set", "RoboticsBD / Patuatuli", "In Stock Online", 1120, 1120),
            ("pH Sensor Kit + DS18B20 Waterproof", "1 set", "RoboticsBD", "In Stock Online", 2330, 2330),
            ("12V Air Pump + Ceramic Micro-Bubble Ring", "1 set", "Katabon Market", "Local BD", 1380, 1380),
            ("100W Quartz/Titanium Salt-Safe Heater + SSR", "1 set", "Katabon / RoboticsBD", "Local BD", 950, 950),
            ("12V LED Ring + MOSFET + 7.5Ah Backup Batt", "1 set", "Nawabpur / Patuatuli", "Wholesale BD", 1840, 1840),
            ("Clear Acrylic Jar (25x55cm) + 45° Cone Base", "1 set", "Local Plastics / Hatkhola", "Local BD", 1850, 1850),
        ],
        "build_steps": [
            "নোনা পানিতে ধাতব হিটারে মরিচা ধরে — গলদা/বাগদার জন্য অবশ্যই **কোয়ার্টজ বা টাইটানিয়াম হিটার** নিন!",
            "তলায় 45° শঙ্কু রেখে মাইক্রো-বাবল রিং দিন যেন ডিম না জমে।",
            "3টি প্রোফাইল: রুই (27.5°C), তেলাপিয়া (28.5°C), গলদা PL (29.0°C)।",
            "যশোর চাঁচড়া বা কক্সবাজার হ্যাচারির 1টি প্রচলিত জারের পাশে 72 ঘণ্টা চালিয়ে আসল হ্যাচিং রেট মাপুন!",
        ],
        "story": "বাস্তব দৃশ্যপট (কক্সবাজার / যশোর — illustrative): উচ্চমূল্যের গলদা PL ও কার্প স্পন রক্ষায় 0-সেকেন্ড ব্যাকআপ ও তাপ স্থিরতা হ্যাচারির মৌসুমি ঝুঁকি কমায়!",
        "economics": {
            "bulk_cost": "~7,200 BDT (Proto 9,470)",
            "sell_price": "Hatchery B2B (WTP = DATA_GAP)",
            "payback": "Measure real hatch rate in pilot!",
            "margin": "Bundle w/ G-01 PL QR Cert",
        },
        "upgrade_2026": "রেনু/PL পরিবহনে (অ্যালুমিনিয়াম হাঁড়ি!) ছোট 12V পোর্টেবল বাবল-কিট ভার্সন বানান যাতে রাস্তায় পোনা না মরে!",
        "honest_limit": "সততা নোট: Fishtech BD-র মতো বড় SPF হ্যাচারির সাথে সরাসরি পাল্লা নয় — ছোট হ্যাচারির সরঞ্জাম ও ফরমালিন-মুক্ত *Saprolegnia* প্রতিরোধে ফোকাস করুন।",
    },
    {
        "code": "G-09",
        "origin_tag": "UPGRADED V1 W-07 (B2G Dredge-ROI Pivot!)",
        "pillar": "Pillar 3 • Bay Safety & Legal Catch",
        "pillar_color": "#0B3C5D",
        "pillar_bg": "#EFF6FF",
        "sdg_target": "SDG 14.4 & 14.a",
        "score": "8.0 / 10",
        "sev": "8.0 / 10",
        "title_bn": "চর-সোনার: ইলিশ করিডোর ভরাট ম্যাপিং ও ড্রেজিং-ROI USV বোট",
        "title_en": "CharSonar Hilsa Corridor Siltation Bathymetry USV (DoF / BIWTA Pivot)",
        "bd_tag": "নদী-চর ভরাট -> ইলিশ 5.00L MT 8 বছরের সর্বনিম্ন!",
        "difficulty": "মাঝারি - কঠিন",
        "build_time": "5 দিন",
        "target_size": "65 x 40 cm PVC ক্যাটামারান",
        "img_prefix": None,
        "nb3_specs": [
            "Shot 1 (Hero): Sleek twin-hull white-and-orange PVC catamaran bathymetry boat cruising a misty Meghna river estuary emitting subtle glowing blue acoustic depth beams downward into murky water",
            "Shot 2 (Close-Up): Underside macro showing brass 200 kHz underwater acoustic transducer head, rubber isolation mount, twin shrouded propellers & front ultrasonic sensor",
            "Shot 3 (Engineering CAD): Exploded CAD — dual PVC pontoons, nose cones, alum deck, IP65 box, GPS puck, LoRa whip, ESP32+IMU+SD board, battery, thrusters & bottom transducer",
        ],
        "simple_what": (
            "বাদুড় যেমন শব্দ ছুড়ে অন্ধকারে রাস্তা দেখে, এই ছোট নৌকাটি নিচের **সোনার সেন্সর** দিয়ে ঘোলা নদীর তলদেশ মেপে "
            "GPS যুক্ত রঙিন 2D/3D গভীরতা ম্যাপ (Bathymetry) বানায়! **V2 বড় পিভট:** সাধারণ জেলেদের হাতে 20,000+ টাকার বোট কেনার টাকা নেই — "
            "তাই আমরা ক্রেতা বদলেছি! আমাদের আসল ক্রেতা **DoF, BIWTA ও BWDB** — যারা প্রতি বছর ড্রেজিংয়ে কোটি কোটি টাকা খরচ করেন! "
            "কোথায় ঠিক কতটুকু ডুবোচর কেটে ফেললে **ইলিশ আবার নদীতে ঢুকতে পারবে**, এই বোট সেই নিখুঁত ম্যাপ দেয়!"
        ),
        "everyday_example": "ঠিক যেমন ডাক্তার অপারেশনের আগে আল্ট্রাসাউন্ড করে দেখে নেন কোথায় সমস্যা — নদী ড্রেজিংয়ের আগে CharSonar ঠিক সেই আল্ট্রাসাউন্ড ম্যাপ দেয়!",
        "bd_problem": (
            "**ইলিশ FY 2024-25 এ 8 বছরের সর্বনিম্ন 5.00 lakh MT (-12.43% vs FY22-23!)** এবং Jul-Aug 2025 এ **-38.93% YoY**! "
            "পাশাপাশি মেঘনা-পদ্মা-তেঁতুলিয়ার চর ভরাট নৌপথ ও ইলিশের মাইগ্রেশন গলা টিপে ধরছে! *(আর্টিসানাল জেলেদের ডিজেল খরচ % = `DATA_GAP`।)*"
        ),
        "how_it_works": [
            "ধাপ 1 (ক্যাটামারান হাল): 2টি 4\" PVC পাইপ ঢেউয়ে উল্টায় না ও অগভীর চরেও নিরাপদে চলে।",
            "ধাপ 2 (সোনার + টিল্ট কারেকশন): পানিতে ডুবানো সোনার গভীরতা মাপে; MPU6050 নৌকার কাত হওয়া কোণ (`cos theta`) ঠিক করে দেয়!",
            "ধাপ 3 (GPS ট্যাগ): NEO-6M প্রতিটি গভীরতা পয়েন্টে ঠিক Lat/Lon যোগ করে SD কার্ডে CSV লেখে।",
            "ধাপ 4 (Dredge-ROI Map): Python/QGIS দিয়ে 2 মিনিটেই রঙিন কনট্যুর ও পলি-ঘনত্বের ম্যাপ তৈরি হয়!",
        ],
        "competitors_and_moat": "Global: EdgeTech (5 industrial sonar models — mega-cost!), Sofar Spotter, ArduPilot USVs। BD-তে সাশ্রয়ী ইলিশ-করিডোর ম্যাপিং সার্ভিস প্রোভাইডার নেই!",
        "business_model": "Mapping-as-a-Service (B2G/NGO): DoF/BIWTA/গবেষণা প্রজেক্টের জন্য **প্রতি জরিপে সার্ভিস ফি** (বোট বিক্রির বদলে)। *(WTP = `DATA_GAP`)*",
        "impact_metrics": "ড্রেজিং অপচয় কমিয়ে সঠিক ইলিশ চ্যানেল খোলা + নৌপথ নিরাপত্তা!",
        "diagram": {
            "title": "G-09 CHARSONAR BATHYMETRY USV (B2G SURVEY)",
            "dims": "65 x 40 cm Catamaran | 1Hz CSV",
            "power": "12V 7.5Ah SLA -> Dual 30A ESC / Drivers + 5V Buck (ESP32, GPS, IMU)",
            "inputs": [
                ("200kHz Sonar Transducer", "GPIO 16/17 (UART Depth)"),
                ("NEO-6M GPS Receiver", "GPIO 4/5 (Lat/Lon)"),
                ("MPU6050 Tilt IMU", "I2C (cos(theta) Fix)"),
                ("JSN-SR04T Avoid", "GPIO 18/19 (Obstacles)"),
            ],
            "mcu": ("ESP32 + MicroSD", "Depth + GPS Logger"),
            "outputs": [
                ("Left/Right Thrusters", "PWM GPIO 25/26"),
                ("SD CSV Bathymetry", "QGIS / Python 3D Plot"),
                ("LoRa Shore Telemetry", "SPI Live Track"),
                ("Dredge-ROI Report", "For DoF / BIWTA"),
            ],
            "comms": ("LoRa + MicroSD", "200m+ Survey Line"),
            "accent": "#0B3C5D",
        },
        "bom": [
            ("ESP32 + MicroSD + MPU6050 + NEO-6M GPS", "1 set", "RoboticsBD / TechShopBD", "In Stock Online", 1580, 1580),
            ("Waterproof Depth Transducer / A02YYUW", "1 set", "TechShopBD / Import", "Online / Import", 2950, 2950),
            ("JSN-SR04T Obstacle Avoidance Sonar", "1 pc", "RoboticsBD", "In Stock Online", 850, 850),
            ("2x BLDC/DC Thrusters + ESCs / Drivers", "2 sets", "TechShopBD / RoboticsBD", "In Stock Online", 1700, 3400),
            ("LoRa SX1278 Pair (Boat <-> Shore)", "2 pcs", "RoboticsBD", "In Stock Online", 940, 1880),
            ("12V 7.5Ah Batt + 5V Buck + PVC Catamaran", "1 set", "Nawabpur / Hardware", "Local BD", 2240, 2240),
        ],
        "build_steps": [
            "সঠিক সোনার চয়ন: সাধারণ JSN-SR04T বাতাসের জন্য — নদীর গভীরতা (10-60 m) মাপতে অবশ্যই ডেডিকেটেড **200 kHz মেরিন ট্রান্সডিউসার** (~6,000 BDT আপগ্রেড) ব্যবহার করুন!",
            "টিল্ট কারেকশন কোড: `True_Depth = Reading * cos(theta)` বসিয়ে ঢেউয়ের ভুল কমান।",
            "চাঁদপুর বা বরিশালের 1টি ছোট চ্যানেল জরিপ করে 3D পলি-ম্যাপ বানিয়ে DoF-কে দেখান!",
        ],
        "story": "বাস্তব দৃশ্যপট (চাঁদপুর / বরিশাল মোহনা — illustrative): বড় হাইড্রোগ্রাফিক জাহাজ না ঢুকেই মাত্র 2 ঘণ্টায় 5 km অগভীর চরের ম্যাপ তুলে দেওয়া যায়!",
        "economics": {
            "bulk_cost": "~10,200 (Proto 12,900 + Pro Sonar)",
            "sell_price": "Survey-as-a-Service (WTP = DATA_GAP)",
            "payback": "DoF / BIWTA পাইলট কনট্রাক্টে দ্রুত!",
            "margin": "Service > Hardware Retail",
        },
        "upgrade_2026": "ArduRover/ArduPilot অটোনোমাস গ্রিড ও 200 kHz ফিশ-ফাইন্ডার যোগ করে 'PFZ + Char Siltation' ডুয়াল ম্যাপ দিন!",
        "honest_limit": "সততা নোট: বেসিক A02YYUW আল্ট্রাসনিক ~4.5 m পুকুর/খালের জন্য ভালো — গভীর পদ্মা/মেঘনায় অবশ্যই 200 kHz মেরিন ট্রান্সডিউসার লাগবে!",
    },
    {
        "code": "G-10",
        "origin_tag": "UPGRADED V1 W-08 + W-23 (AIS/Fog Fix!)",
        "pillar": "Pillar 3 • Bay Safety & Legal Catch",
        "pillar_color": "#0B3C5D",
        "pillar_bg": "#EFF6FF",
        "sdg_target": "SDG 14.b & 14.2",
        "score": "9.5 / 10",
        "sev": "9.5 / 10",
        "title_bn": "মাঝি ব্ল্যাক-বক্স: অফশোর AIS + কুয়াশা-সংঘর্ষ অ্যালার্ম ও SOS রেসকিউ বীকন",
        "title_en": "Majhi Black Box: Artisanal AIS + Fog-Collision Alarm & Offshore SOS",
        "bd_tag": "Dec 2026 কুতিবদিয়ায় 80-90 km দূরে 10 জেলে নিখোঁজ — LoRa এখানে ব্যর্থ!",
        "difficulty": "মাঝারি",
        "build_time": "4-5 দিন",
        "target_size": "18 x 12 x 8 cm IP67 হলুদ বক্স",
        "img_prefix": None,
        "nb3_specs": [
            "Shot 1 (Hero): Rugged bright-yellow waterproof marine safety box mounted on a wooden Bangladesh fishing trawler wheelhouse in misty Bay of Bengal dawn, glowing red strobe LED, dual VHF/GPS stub antennas & big SOS mushroom switch",
            "Shot 2 (Close-Up): Macro of giant waterproof red SOS push button, barometer ePTFE pressure vent, glowing buzzer grille & rugged aluminum boat-rail bracket wet with sea spray",
            "Shot 3 (Engineering CAD): Exploded CAD — yellow IP67 case, solar lid, red SOS button, O-ring gasket, ESP32 + AIS/VHF RxTx module + BMP280 + NEO-6M GPS + 18650 pack + siren",
        ],
        "simple_what": (
            "**V1 এর সবচেয়ে বড় ভুল আমরা ধরেছি!** আমাদের আগের `W-08` শুধু LoRa দিয়ে বানানো ছিল — কিন্তু **13 Dec 2026** এ কুতিবদিয়ার জেলে নৌকা ডুবেছে তীর থেকে **80-90 km দূরে ঘন কুয়াশায় ট্রলারের ধাক্কায়!** "
            "এত দূরে সাধারণ LoRa পৌঁছায় না! তাই **Majhi Black Box (V2)** এখন **AIS রিসিভার/বোর্ড (20-40 km+ দূর থেকে বড় জাহাজের ধাক্কা আসার আগেই বাংলা ভয়েস/সাইরেন অ্যালার্ম!) + BMP280 ঝড়-চাপ অ্যালার্ম + VHF/স্যাটেলাইট-রিলে + অফলাইন GPS ব্ল্যাক-বক্স**!"
        ),
        "everyday_example": "ঠিক যেমন বিমানের **ব্ল্যাক-বক্স** ও গাড়ির **রিভার্স-পার্কিং অ্যালার্ম** একসাথে — ঘন কুয়াশায় বড় ট্রলার কাছে এলেই মাঝিকে ডেকে তুলে বাঁচায় ও ডুবলে ঠিকানা রেখে যায়!",
        "bd_problem": (
            "**দুটি ভয়াবহ যাচাইকৃত ঘটনা:** (1) **8 Aug 2025 (চট্টগ্রাম):** 19 জেলের ট্রলার দুপুর 1:30 এ ডুবে **8 নিখোঁজ** — পরদিন সকাল পর্যন্ত উদ্ধার শুরুই হয়নি! "
            "(2) **13 Dec 2026 (কুতিবদিয়া, 80-90 km দূরে):** ঘন শীতের কুয়াশায় ঘুমন্ত অবস্থায় ট্রলারের ধাক্কায় ডুবে **1 মৃত, 10 নিখোঁজ, 2 উদ্ধার** — পুলিশের কাছে **'last known whereabouts' শূন্য!** "
            "**BMD Marine Portal** ফ্রি হলেও ওয়েব-ভিত্তিক — **সাগরে নেটওয়ার্ক নেই!** (0.5M+ জেলে; 28,575-68,000 নৌকা — `CONFLICTING`!)"
        ),
        "how_it_works": [
            "ধাপ 1 (কুয়াশা-সংঘর্ষ অ্যালার্ম!): AIS রিসিভার বড় জাহাজ/ট্রলারের সিগন্যাল 20-40 km দূর থেকে পড়ে — কোনো জাহাজ 2 km এর ভেতর ধেয়ে এলেই 95 dB সাইরেন বাজায়!",
            "ধাপ 2 (ঝড়ের 1-2h পূর্বাভাস): BMP280 হঠাৎ চাপ পতন (>4 hPa/3h) ধরলে সতর্কতা দেয়।",
            "ধাপ 3 (অফশোর SOS + রিলে): কাছে (5-15 km) LoRa/VHF-DSC মেশে ও দূরে স্যাটেলাইট/উপকূলীয় AIS/Coast Guard গেটওয়েতে শেষ GPS লোকেশন পৌঁছায়!",
            "ধাপ 4 (DoF Effort Telemetry!): কোন নৌকা কখন কোথায় গেল তা সংরক্ষিত হয় — **জাতীয় মাছ ধরার effort `DATA_GAP` দূর করে!**",
        ],
        "competitors_and_moat": "Global: **iSiFish** (FR sat buoys), EPIRB/PLB, AIS Class-B (দামী)। **BD:** **BMD** শুধু ওয়েব পোর্টাল (অফশোরে কাজ করে না!)। সাশ্রয়ী বাংলা-UI কুয়াশা-সংঘর্ষ + AIS + ব্ল্যাক-বক্স BD-তে **wide open (8/10+)!**",
        "business_model": "B2B/মালিক (`mahajan`) বা মাসিক নৌকা-সাবস্ক্রিপশন + DoF/Coast Guard/মাইক্রো-ইন্স্যুরেন্স পার্টনারশিপ। *(WTP = `DATA_GAP`)*",
        "impact_metrics": "ঘন কুয়াশা ও ঘূর্ণিঝড়ে নিখোঁজ/মৃত্যু কমানো + 28k-68k নৌকার অমূল্য ট্র্যাকিং ডেটা!",
        "diagram": {
            "title": "G-10 MAJHI BLACK BOX (AIS + FOG ALARM + SOS)",
            "dims": "18 x 12 x 8 cm | IP67 Buoyant",
            "power": "6V 5W Top Solar -> TP4056 -> 3x18650 Li-ion (Deep Sleep + Always-On AIS Rx)",
            "inputs": [
                ("AIS 162MHz Rx Module", "UART (Ship Fog Alarm!)"),
                ("NEO-6M GPS Module", "GPIO 16/17 (Last Known)"),
                ("BMP280 Storm Pressure", "I2C (Pressure Drop)"),
                ("SOS Btn + Capsize Tilt", "GPIO 27 / 26 (Auto)"),
            ],
            "mcu": ("ESP32 Low-Power", "Collision + SAR Relay"),
            "outputs": [
                ("95dB Fog/Storm Siren", "GPIO 32 (<2km Vessel!)"),
                ("High-Flux Red Strobe", "GPIO 25 (2km Visible)"),
                ("VHF / LoRa / Sat Hook", "SPI/UART Offshore Hop"),
                ("Effort SD Black-Box", "Fills DoF Effort Gap"),
            ],
            "comms": ("AIS / VHF / Sat*", "Fixes 80-90km Trap!"),
            "accent": "#0B3C5D",
        },
        "bom": [
            ("ESP32 + MicroSD + BMP280 + Tilt + SOS", "1 set", "RoboticsBD / Patuatuli", "In Stock Online", 880, 880),
            ("NEO-6M GPS + External Waterproof Ant", "1 set", "RoboticsBD", "In Stock Online", 740, 740),
            ("162MHz Marine AIS Rx / SDR Dongle (Proto)", "1 set", "Online / Import", "Import Option", 2400, 2400),
            ("LoRa SX1278 (Near-Shore Mesh Demo)", "1 pc", "RoboticsBD", "In Stock Online", 940, 940),
            ("95dB Siren + High-Flux Strobe LED", "1 set", "Patuatuli Wholesale", "Wholesale BD", 320, 320),
            ("6V 5W Solar + TP4056 + 3x18650 Batt", "1 set", "Nawabpur / RoboticsBD", "Wholesale BD", 960, 960),
            ("Yellow IP67 Buoyant Box + ePTFE Vent", "1 set", "3D Print / Local", "DIY / Local BD", 680, 680),
        ],
        "build_steps": [
            "প্রথম MVP (কুয়াশা সংঘর্ষ অ্যালার্ম): **AIS 162 MHz রিসিভার** (ছোট নৌকায় ট্রান্সমিটরের চেয়ে সস্তা ও BTRC লাইসেন্স ঝামেলা কম!) দিয়ে বড় জাহাজ চেনা শুরু করুন।",
            "গুরুত্বপূর্ণ সতর্কতা (**Regulatory!**): বাংলাদেশে **VHF/AIS ট্রান্সমিটার ও স্যাটেলাইট টার্মিনালের** জন্য **BTRC লাইসেন্স ও Type Approval** বাধ্যতামূলক!",
            "ড্রিম পিচ: ডেমোতে দেখান বড় জাহাজের মক AIS সিগন্যাল 2 km ভেতরে আসতেই বক্সে লাল স্ট্রোব ও সাইরেন বাজছে!",
            "কুতিবদিয়া/মহিপুরে 5টি নৌকা মালিক (*mahajan*) ও কোস্টগার্ডের সাথে পাইলট চাহিদা যাচাই করুন।",
        ],
        "story": "বাস্তব উদাহরণ (**13 Dec 2026 কুতিবদিয়া!**): যদি ওই নৌকায় **Majhi Black Box** থাকত, বড় ট্রলারটি 2 km দূরে থাকতেই 95 dB সাইরেন ঘুমন্ত মাঝিদের জাগিয়ে দিত এবং সংঘর্ষ হলে সাথে সাথেই GPS লোকেশন মিলত!",
        "economics": {
            "bulk_cost": "Rx ~5,200 BDT (Full Sat/Tx Quote Pending)",
            "sell_price": "Mahajan / Co-op / Micro-Ins (DATA_GAP)",
            "payback": "1টি জীবন ও ট্রলার রক্ষা = অসীম মূল্য!",
            "margin": "Subscription + Insurance Bundle",
        },
        "upgrade_2026": "BTRC অনুমোদিত **AIS Class-B Transponder** বা কম-খরচের **LoRa-Satellite (Swarm/Lacuna style)** যুক্ত করলে 90 km দূরেও 100% ট্র্যাকিং সম্ভব!",
        "honest_limit": "সততা নোট: ছোট আর্টিসানাল কাঠের নৌকায় AIS না থাকায় শুধু **বড় জাহাজ/ট্রলার** দেখা যাবে — ছোট-বড় সংঘর্ষ ঠেকাতে দুর্দান্ত, তবে 80 km দূরে 2-way SOS-এ অবশ্যই **VHF/Satellite + BTRC অনুমোদন** লাগবে!",
    },
]

