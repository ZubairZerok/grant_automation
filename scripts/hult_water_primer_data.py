"""
scripts/hult_water_primer_data.py
=================================
Beginner-friendly Bangla primer data, verified BD crisis statistics,
30+ Hult Prize Team Names, BD Hardware Market Directory,
Hult Prize 4-Minute Pitch Playbook, Funding Pathways, and Glossary.

CRITICAL: ALL numbers MUST be in English digits (0-9). ZERO Bengali digits.
"""

BD_CRISIS_ROWS = [
    (
        "পুকুর ও ঘেরে অক্সিজেন-স্বল্পতা ও মাছ মড়ক",
        "মাছের খামারে 60%-70% খরচ খাবারে যায়; ভোররাতের হঠাৎ তাপমাত্রা/pH/DO ধসে এক রাতেই পুরো পুকুরের মাছ মারা যায় (Mymensingh, Jessore, Satkhira)।",
        "W-01, W-02, W-03, W-05"
    ),
    (
        "উপকূলের লবণাক্ততা আগ্রাসন (Salinity Intrusion)",
        "SRDI 2024 ম্যাপ অনুযায়ী 18টি উপকূলীয় জেলার 1.15 million ha (প্রায় দুই-তৃতীয়াংশ) আবাদি জমি লবণাক্ত; বছরে ক্ষতি US$ 352 million+ (প্রায় 4,445 কোটি টাকা)।",
        "W-04, W-14"
    ),
    (
        "নদী ও বঙ্গোপসাগরে প্লাস্টিক ও মাইক্রোপ্লাস্টিক",
        "World Bank (2021) অনুযায়ী বাংলাদেশে বছরে 977,000 tons প্লাস্টিক বর্জ্য তৈরি হয় (~70% অব্যবস্থাপিত)। সুন্দরবনের পরীক্ষিত 100% মাছে ও 93% চিংড়িতে মাইক্রোপ্লাস্টিক মিলেছে!",
        "W-11, W-13, W-14"
    ),
    (
        "ইলিশ ও জাটকা হ্রাস (National Fish Crisis)",
        "বিশ্বের 80%+ ইলিশ বাংলাদেশে হয়, তবে 2022-23 এর 5.71 lakh MT থেকে কমে 2024-25 এ ~5.00 lakh MT এ নেমেছে—কারণ জাটকা ধরা (<25 cm), নদী ভরাট ও দূষণ।",
        "W-07, W-09, W-10"
    ),
    (
        "ঘূর্ণিঝড়, ট্রলারডুবি ও ঘোস্ট নেট (Ghost Nets)",
        "প্রায় 0.5 million সামুদ্রিক জেলে ছোট কাঠের ট্রলারে সাগরে যান—হঠাৎ ঝড়ে প্রতি বছর ডজন থেকে শত শত জেলে নিখোঁজ হন; হারানো জাল (Ghost Net) অজান্তেই কচ্ছপ, ডলফিন ও মাছ মারে।",
        "W-08, W-09, W-12"
    ),
    (
        "তেল নিঃসরণ, শুঁটকি বিষক্রিয়া ও চিংড়ির খোসা অপচয়",
        "বন্দর ও লঞ্চঘাটে তেল পড়ে মাছের ফুলকা বন্ধ হয়; খোলা চরে মাছি-কীটনাশক মিশিয়ে শুঁটকি তৈরি হয়; 15%-25% মাছ নষ্ট হয় ও টন টন চিংড়ির খোসা ফেলে দেওয়া হয় ($4.2B বৈশ্বিক কাইটোসান বাজার!)।",
        "W-15, W-16, W-17, W-18, W-19, W-20"
    ),
]

BEGINNER_SENSORS_TABLE = [
    (
        "DS18B20 Temperature Probe",
        "পানির থার্মোমিটার",
        "স্টেইনলেস স্টিলের চিকন লাঠির মতো সেন্সর। পানিতে চুবিয়ে রাখলে ডিজিটালভাবে তাপমাত্রা মাপে (-55°C থেকে +125°C)। জ্বরের থার্মোমিটারের মতো, তবে 100% ওয়াটারপ্রুফ!",
        "150 - 210 BDT"
    ),
    (
        "pH Sensor Kit (BNC Glass Probe)",
        "পানির টক-ক্ষার মাপক",
        "মাছের পুকুরের পানি লেবুর রসের মতো টক (Acidic) নাকি সাবানের মতো ক্ষারীয় (Alkaline) তা বলে দেয়। মাছের জন্য সেরা: 6.5 থেকে 8.5।",
        "1,550 - 2,650 BDT"
    ),
    (
        "TDS / EC Sensor",
        "পানির লবণ ও খনিজ মাপক",
        "দুটি ছোট ধাতব কাঁটা পানির ভেতর দিয়ে অতি সামান্য কারেন্ট পাঠায়—লবণ বেশি থাকলে কারেন্ট দ্রুত যায়! উপকূলের লবণাক্ততা ও বায়োফ্লকের খনিজ মাপে।",
        "650 - 2,340 BDT"
    ),
    (
        "Turbidity Sensor",
        "পানির ঘোলাটে ভাব মাপক",
        "এক পাশ থেকে আলো মেরে অন্য পাশে কতটুকু আলো পৌঁছালো তা দেখে। চায়ে দুধ বেশি দিলে যেমন আলো কমে, পুকুরে শ্যাওলা-কাদা বাড়লেও আলো কমে!",
        "820 - 1,999 BDT"
    ),
    (
        "Dissolved Oxygen (DO) Sensor",
        "পানির অক্সিজেন মাপক",
        "পানিতে মাছ কতটুকু শ্বাস নেওয়ার অক্সিজেন পাচ্ছে তা সরাসরি মাপে। দাম বেশি (তাই কম বাজেটে pH + Temp + Turbidity দিয়ে অনুমান করা হয়, আর প্রিমিয়াম মডেলে DO যোগ হয়)।",
        "24,480 BDT (Gravity)"
    ),
    (
        "JSN-SR04T / A02YYUW Sonar",
        "বাদুড়ের মতো দূরত্ব মাপক",
        "আল্ট্রাসনিক শব্দ ছুড়ে প্রতিধ্বনি ফিরে আসার সময় মাপে—জানা যায় পানির উচ্চতা কত, সামনে বাধা আছে কি না বা নৌকা থেকে তলদেশ কত গভীরে!",
        "580 - 2,950 BDT"
    ),
    (
        "MQ-135 / MQ-4 / MQ-136 Gas",
        "নাকের মতো গ্যাস শোঁকার সেন্সর",
        "পচা মাছ বা পুকুরের কাদা থেকে বের হওয়া বিষাক্ত অ্যামোনিয়া (NH3), মিথেন (CH4) ও পচা ডিমের গন্ধ (H2S) ধরে ফেলে!",
        "175 - 450 BDT"
    ),
    (
        "TCS34725 RGB Color Sensor",
        "রঙ চেনার ডিজিটাল চোখ",
        "মাছের ফুলকা টকটকে লাল নাকি ফ্যাকাশে ধূসর, বা চোখ পরিষ্কার নাকি ঘোলা—তা সাদা LED আলো ফেলে সংখ্যায় (Red/Green/Blue) মাপে।",
        "390 BDT"
    ),
    (
        "ESP32-CAM & Piezo Hydrophone",
        "ক্যামেরা ও পানির নিচের কান",
        "ESP32-CAM দিয়ে মাছের ছবি তোলে (AI বিশ্লেষণের জন্য), আর পানির নিচে বসানো Piezo ডিস্ক দিয়ে মাছের খাবার খাওয়ার 'চপ-চপ' শব্দ শোনে!",
        "150 - 1,370 BDT"
    ),
    (
        "NEO-6M GPS & BMP280 Barometer",
        "লোকেশন ও ঝড়ের পূর্বাভাস",
        "GPS স্যাটেলাইট থেকে ট্রলারের ঠিক ঠিকানা বলে দেয়; আর BMP280 বাতাসের চাপ হঠাৎ কমে গেলে (ঝড় আসার 1-2 ঘণ্টা আগেই!) বিপদ সংকেত দেয়।",
        "140 - 560 BDT"
    ),
]

WATER_BASICS_ANALOGIES = [
    ("pH (পিএইচ)", "সহজ উদাহরণ: লেবুর রস = টক (pH 2), সাধারণ পানি = নিউট্রাল (pH 7), সাবান পানি = পিচ্ছিল ক্ষার (pH 11)। মাছ 6.5 - 8.5 এ আরামে বাঁচে।"),
    ("Dissolved Oxygen (DO)", "সহজ উদাহরণ: বন্ধ ঘরে 50 জন মানুষ থাকলে যেমন দম বন্ধ হয়, তেমনি ভোরবেলা পুকুরে শ্যাওলা অক্সিজেন খেয়ে ফেললে মাছ ভেসে ওঠে! নিরাপদ মাত্রা > 5 mg/L।"),
    ("Ammonia (NH3)", "সহজ উদাহরণ: রান্নাঘরে পচা ডিম/মাছ থাকলে যে তীব্র গন্ধ হয়, পুকুরের তলদেশে অতিরিক্ত খাবার পচে ঠিক তেমনই অদৃশ্য বিষ তৈরি করে মাছের ফুলকা পুড়িয়ে দেয়!"),
    ("Biofloc (বায়োফ্লক)", "সহজ উদাহরণ: দইয়ে যেমন উপকারী ব্যাকটেরিয়া থাকে, বায়োফ্লক ট্যাংকেও গুড় (Molasses) মিশিয়ে উপকারী জীবাণু বানানো হয় যারা মাছের বর্জ্য খেয়ে উল্টো মাছের খাবার তৈরি করে!"),
    ("Salinity & TDS", "সহজ উদাহরণ: এক গ্লাস পানিতে 1 চামচ লবণ মিশিয়ে চুমুক দিলে যেমন নোনতা লাগে, উপকূলের মাটি-পানিতে সমুদ্রের লবণ ঢুকে ফসল ও মিঠা পানির মাছ মেরে ফেলে।"),
    ("Microplastics", "সহজ উদাহরণ: 1টি প্লাস্টিকের বোতল রোদে ও ঢেউয়ে ভেঙে 5 mm-এর চেয়েও ছোট গুঁড়ো হয়ে যায়—মাছ সেটাকে খাবার ভেবে খায়, আর সেই মাছ আমরা খাই!"),
    ("Ghost Net (ভূতুড়ে জাল)", "সহজ উদাহরণ: সাগরে ছিঁড়ে বা হারিয়ে যাওয়া নাইলন জাল 400-600 বছর পচে না! মালিক ছাড়াই সেটি পানিতে ভেসে বছরের পর বছর মাছ, কচ্ছপ ও ডলফিন মারতেই থাকে।"),
    ("Chitosan (কাইটোসান)", "সহজ উদাহরণ: আমরা চিংড়ির মাথা ও খোসা ফেলে দিই। কিন্তু রাসায়নিক প্রসেসিং করলে ওই খোসা থেকে সাদা পাউডার 'কাইটোসান' বের হয়, যা ওষুধ, বায়ো-প্লাস্টিক ও ক্ষত সারানোর ব্যান্ডেজে সোনার দামে বিক্রি হয়!"),
]

# 30 Curated Hult Prize Team Names across 5 Strategic Themes
TEAM_NAME_GROUPS = [
    (
        "Theme 1: Bangla-Rooted & Global Pride (দেশীয় শেকড় + আন্তর্জাতিক ব্র্যান্ড)",
        "#0891B2",
        [
            ("JolPulse", "জল-পালস (পানির হৃৎস্পন্দন)", "W-01, W-03, W-05", "Listening to every heartbeat beneath Bangladesh's waters."),
            ("NeerBot", "নীর-বট (জলের রোবট)", "W-06, W-11, W-15", "Smart autonomous robots built for clean, thriving rivers."),
            ("MatsyaAI", "মৎস্য-এআই (মাছ ও কৃত্রিম বুদ্ধিমত্তা)", "W-02, W-10, W-16", "Turning every fish pond into an intelligent protein engine."),
            ("Bongowave", "বঙ্গ-ওয়েভ (বঙ্গোপসাগরের ঢেউ)", "W-07, W-08, W-12", "Riding blue-economy innovation from the Bay of Bengal."),
            ("MeghnaGuard", "মেঘনা-গার্ড (নদীর রক্ষক)", "W-09, W-10, W-14", "Protecting Hilsa highways from river to sea."),
            ("NodiNext", "নদী-নেক্সট (নদীর ভবিষ্যৎ)", "W-11, W-13, W-14", "Next-generation river tech for a plastic-free delta."),
        ],
    ),
    (
        "Theme 2: Ultra-Modern Ocean Deep-Tech (আধুনিক রোবোটিক্স ও AI ভাইব)",
        "#0B3C5D",
        [
            ("AbyssLoop", "অ্যাবিস-লুপ (গভীর জলের সার্কুলার লুপ)", "W-12, W-18", "Closing the loop from ocean waste to blue wealth."),
            ("AquaNova Labs", "অ্যাকুয়া-নোভা ল্যাবস", "W-01 - W-06", "Affordable deep-tech hardware for every coastal farmer."),
            ("SonarCraft", "সোনার-ক্রাফট", "W-07, W-09, W-12", "Acoustic intelligence beneath murky delta waters."),
            ("TideCircuit", "টাইড-সার্কিট", "W-04, W-14, W-08", "Engineering resilience into every rising tide."),
            ("HydroHive", "হাইড্রো-হাইভ", "W-01, W-02, W-03", "Connected swarm sensors for climate-smart aquaculture."),
            ("FinLogic", "ফিন-লজিক", "W-02, W-10, W-16", "Smart logic that saves fish, feed, and farmer margins."),
        ],
    ),
    (
        "Theme 3: Conservation & SDG 14 Heroes (পরিবেশ ও প্রাণরক্ষার গল্প)",
        "#0D9488",
        [
            ("BlueShield BD", "ব্লু-শিল্ড বিডি", "W-08, W-09, W-14", "Defending marine life and the fishers who depend on it."),
            ("CoralToDelta", "কোরাল-টু-ডেল্টা", "W-11, W-13, W-15", "From St. Martin's reefs to the Sundarbans delta."),
            ("GhostFree", "ঘোস্ট-ফ্রি", "W-12, W-09", "Ending silent killers beneath the Bay of Bengal."),
            ("SundarPulse", "সুন্দর-পালস (সুন্দরবনের স্পন্দন)", "W-04, W-13, W-14", "Keeping the world's largest mangrove nursery alive."),
            ("ReefRevive", "রিফ-রিভাইভ", "W-09, W-13, W-15", "Science-backed tech restoring marine biodiversity."),
            ("ZeroSpill", "জিরো-স্পিল", "W-15, W-11", "Rapid-response robotic cleanup for cleaner ports."),
        ],
    ),
    (
        "Theme 4: Circular Economy & Startup-Ready (বিনিয়োগকারী ও জাজদের প্রিয়)",
        "#D97706",
        [
            ("ChitoBloom", "কাইটো-ব্লুম", "W-18", "Turning discarded shrimp shells into biomedical gold."),
            ("FreshChain", "ফ্রেশ-চেইন", "W-16, W-17, W-20", "From net to plate with zero spoilage and full trust."),
            ("BlueYield", "ব্লু-ইল্ড", "W-01, W-02, W-19", "Higher fish yields with half the waste and risk."),
            ("ShutkiPure", "শুঁটকি-পিওর", "W-17", "Zero pesticides, solar-dried coastal superfood."),
            ("Kelp & Shell", "কেলপ অ্যান্ড শেল", "W-18, W-17", "Upcycling Bangladesh's coastal bio-waste for global buyers."),
            ("AquaLedger", "অ্যাকুয়া-লেজার", "W-10, W-16, W-20", "Verified sustainable seafood, traceable in one scan."),
        ],
    ),
    (
        "Theme 5: Short, Punchy & Global-Stage Memorability (4-Word Pitch Ready)",
        "#7C3AED",
        [
            ("OceaNix", "ওশান-নিক্স", "Any SDG 14", "Small hardware. Massive ocean impact."),
            ("PaniX", "পানি-এক্স (বাংলা 'পানি' + X)", "Any Water Tech", "Reinventing water intelligence from Bangladesh to the world."),
            ("GillGuard", "গিল-গার্ড", "W-01, W-05, W-16", "Protecting fish health from pond bottom to market."),
            ("WaveKind", "ওয়েভ-কাইন্ড", "W-08, W-09, W-11", "Technology that is kind to rivers, oceans, and fishers."),
            ("Pelagiq", "পেলাজিক (সমুদ্রের প্রাণমণ্ডল)", "W-06, W-07, W-13", "Precision ocean tools priced for emerging economies."),
            ("DeltaMinds", "ডেল্টা-মাইন্ডস", "Multi-Project", "Built in the world's largest delta, scaled for the planet."),
        ],
    ),
]

TOP_5_PICKS_REASON = [
    ("1. PaniX", "মাত্র 2 সিলেবল! বাংলা 'পানি' শব্দে বাংলাদেশি পরিচয়, আর 'X' এ ফিউচারিস্টিক Deep-Tech ব্র্যান্ডিং। হুল্ট প্রাইজ লন্ডন বা যেকোনো ফাইনাল স্টেজে মনে রাখা সুপার সহজ!"),
    ("2. JolPulse", "আবেগ + বিজ্ঞান! 'জল' মানে জীবন, 'Pulse' মানে সেন্সর-ডেটা। ওয়াটার মনিটরিং বা সুন্দরবন প্রজেক্টের জন্য পারফেক্ট।"),
    ("3. MatsyaAI", "এক সেকেন্ডেই বোঝা যায় মাছ + টেকনোলজি! B2B ফিড কোম্পানি, হ্যাচারি ও ইনভেস্টরদের সাথে কথা বলতে দারুণ বিশ্বাসযোগ্য।"),
    ("4. BlueYield", "ফোর-প্রফিট, ফোর-গুড! Hult Prize জাজরা 'Impact + Profit' ভালোবাসেন—নামটার ভেতরেই 'Blue Economy' আর 'Higher Yield' আছে।"),
    ("5. AbyssLoop", "ঘোস্ট নেট (W-12) বা চিংড়ির খোসা-কাইটোসান (W-18) পিচ করলে সার্কুলার ইকোনমি ও ওশান কনজারভেশন—দুটোই এক নামে ফুটে ওঠে!"),
]

BD_MARKET_DIRECTORY = [
    ("TechShopBD (Online → Courier)", "ESP32-S3 N16R8 (940-1,760 BDT), A02YYUW Waterproof Ultrasonic (2,950 BDT), pH Kit (2,650-9,820 BDT), Gravity TDS (2,305-2,340 BDT), Arduino Nano, Pi Zero 2W (4,500 BDT), BLDC/ESC।", "100% আসল বোর্ড ও DFRobot ব্র্যান্ডেড সেন্সর; সারা দেশে 2-5 দিনে কুরিয়ার।"),
    ("RoboticsBD (Online → Courier)", "ESP32 NodeMCU (480 BDT), Turbidity Kit (820 BDT), DO Sensor Gravity (24,480 BDT), RS485 DO (29,990 BDT), 1100 GPH Bilge Pump (1,700 BDT), NEO-6M GPS (480-560 BDT), SIM800L (490-750 BDT), A7670C 4G (3,995 BDT), OLED, L298N।", "বাংলাদেশের সবচেয়ে বড় অ্যাকুয়া-সেন্সর ও আন্ডারওয়াটার পাম্প স্টক!"),
    ("নবাবপুর ও পাটুয়াটুলি (পুরান ঢাকা হোলসেল)", "10W-20W 12V সোলার প্যানেল (1,300+ BDT), 12V 7.5Ah/12Ah SLA ব্যাটারি, 18650 সেল, TP4056, রিলে, 775 মোটর, সিলিকন তার, IP65 বক্স, PG7 ওয়াটারপ্রুফ গ্ল্যান্ড, সোল্ডারিং টুলস।", "হোলসেলে কিনলে 20%-35% খরচ বাঁচে—MVP এর পর বাল্ক উৎপাদনের সেরা জায়গা।"),
    ("ধোলাইখাল (পুরান ঢাকা মেকানিক্যাল হাব)", "ওয়াইপার/ওয়ার্ম-গিয়ার মোটর, স্টেইনলেস থ্রেডেড রড (Lead Screw), বিয়ারিং, অ্যালুমিনিয়াম/MS ফ্রেম, কনভেয়র রোলার, কাস্টম ওয়েল্ডিং।", "স্লুইস গেট (W-04), ট্র্যাশ বোট (W-11) ও চিংড়ি রিঅ্যাক্টর (W-18) ফ্রেমের জন্য সেরা।"),
    ("কাঁটাবন অ্যাকুরিয়াম ও লোকাল হার্ডওয়্যার", "12V DC এয়ার পাম্প, মাইক্রো-বাবল ডিফিউজার/এয়ার স্টোন, সিলিকন পাইপ, 4\" PVC পাইপ/এন্ড-ক্যাপ, ইপোক্সি/সিলিকন সিল্যান্ট, পলি-কার্বোনেট শিট, ফোম শিট।", "দ্রুত প্রোটোটাইপ, হ্যাচারি ও বায়োফ্লক এয়ারেটর পার্টসের জন্য তাৎক্ষণিক পাওয়া যায়।"),
    ("Fab Lab BAU / লোকাল 3D প্রিন্ট শপ", "PETG/TPU ওয়াটারপ্রুফ কেসিং, 3-ব্লেড প্রপেলার ও শাউড, ফ্লুরোসেন্স মাইক্রোস্কোপ ডার্ক-বক্স (W-13), স্ক্যানার কোন (W-16), স্প্রেডার ডিস্ক ও ফানেল।", "রোদ-বৃষ্টিতে PLA গলে যায়—সবসময় PETG (বক্স) ও TPU (গ্যাসকেট) প্রিন্ট করুন!"),
]

FUNDING_PATHWAYS_BD = [
    ("Hult Prize Global Journey", "US$ 1,000,000 (প্রায় 12 কোটি টাকা!)", "Campus → Nationals → Digital Incubator → Global Accelerator → Finals। 2-4 জনের স্টুডেন্ট টিম ও For-Profit, For-Good মডেল বাধ্যতামূলক।"),
    ("UIHP (University Innovation Hub)", "150,000 BDT পর্যন্ত স্টুডেন্ট গ্রান্ট", "BAU, DU, BUET, SUST, KU, RU-সহ বিভিন্ন বিশ্ববিদ্যালয়ে 12-16 সপ্তাহের মেন্টরশিপ ও প্রোটোটাইপ ফান্ড।"),
    ("iDEA Project (ICT Division)", "1,000,000 BDT (Pre-Seed Grant)", "কোনো শেয়ার/ইক্যুইটি ছাড়াই অনুদান! কাজ করা MVP + 1 মিনিটের ফিল্ড ভিডিও + পরিষ্কার বিজনেস মডেল নিয়ে idea.gov.bd-এ আবেদন করুন।"),
    ("KGF, MoST & DoF Pilot Grants", "200,000 - 5,000,000 BDT", "একজন বিশ্ববিদ্যালয় শিক্ষককে (যেমন BAU Fisheries/FPM) উপদেষ্টা রেখে গবেষণা-ভিত্তিক প্রজেক্টে আবেদন করা যায়।"),
    ("PKSF / WorldFish / Blue Economy Cell", "ফিল্ড ট্রায়াল ও স্কেলআপ ফান্ড", "উপকূলীয় চিংড়ি, ইলিশ, শুঁটকি বা প্লাস্টিক-মুক্ত নদী নিয়ে বাস্তব পাইলট রিপোর্ট থাকলে NGO ও মেরিটাইম পার্টনার পাওয়া যায়।"),
]

GLOSSARY_TERMS = [
    ("MCU / Microcontroller", "প্রজেক্টের ছোট কম্পিউটার বা মস্তিষ্ক (যেমন ESP32, Arduino Nano) যা সেন্সর পড়ে মোটর/পাম্প চালায়।"),
    ("ESP-NOW", "দুটি ESP32 বোর্ডের মধ্যে ইন্টারনেট/Wi-Fi রাউটার ছাড়াই 200 m পর্যন্ত বিনামূল্যে সিগন্যাল পাঠানোর প্রযুক্তি।"),
    ("LoRa (Long Range Radio)", "সিমকার্ড বা ইন্টারনেট ছাড়াই 3-5 km (খোলা নদী/সমুদ্রে আরও বেশি!) দূর পর্যন্ত ছোট ডেটা পাঠানোর রেডিও মডিউল।"),
    ("TinyML / Edge AI", "ইন্টারনেট বা বড় কম্পিউটার ছাড়াই মাত্র 940 BDT-এর ESP32-S3 বোর্ডের ভেতরেই ছোট AI মডেল (যেমন মাছের খাওয়ার শব্দ চেনা) চালানো।"),
    ("IP65 / IP68 Rating", "বক্স কতটুকু ধুলো ও পানি ঠেকাতে পারে তার মাপকাঠি। IP65 = বৃষ্টি/ছিটে পানি আটকায়; IP68 = পানির নিচে ডুবিয়ে রাখলেও পানি ঢোকে না!"),
    ("PG7 / PG9 Cable Gland", "রাবার রিংওয়ালা প্লাস্টিকের নাট—এটার ভেতর দিয়ে তার বক্সে ঢোকালে ছিদ্র দিয়ে এক ফোঁটা পানিও ঢুকতে পারে না।"),
    ("Epoxy Potting / Silicone", "তারের জোড়া বা মোটরের খোলা অংশে আঠার মতো জেল ঢেলে শক্ত করে দেওয়া যাতে নোনা পানি লেগে মরিচা বা শর্ট-সার্কিট না হয়।"),
    ("Neutral Buoyancy", "যন্ত্রের ওজন ও তার ওপর জলের চাপ সমান করা—যাতে সাবমেরিন পানির মাঝখানে ভেসে থাকে, নিজে নিজে ডোবেও না, ওঠেও না।"),
    ("PWM (Pulse Width Modulation)", "বিদ্যুৎ খুব দ্রুত অন-অফ করে মোটরের গতি বা LED-এর আলো কমানো-বাড়ানোর কৌশল।"),
    ("Relay / SSR", "ছোট ESP32 (3.3V) দিয়ে বড় পাম্প বা হিটার (12V/220V) চালু-বন্ধ করার ডিজিটাল সুইচ।"),
    ("Unit Economics & Payback", "1টি ডিভাইস বানাতে কত খরচ, কত দামে বিক্রি ও কত দিনে ক্রেতার (যেমন মাছচাষির) টাকা উঠে আসে—Hult Prize জাজরা এটা সবার আগে দেখেন!"),
    ("ALDFG (Ghost Gear)", "সাগরে হারিয়ে যাওয়া বা ফেলে দেওয়া কৃত্রিম নাইলন জাল/দড়ি—যা বছরের পর বছর মাছ, কচ্ছপ ও ডলফিন মারে।"),
]

PITCH_SCRIPT_SAMPLE = [
    ("0:00 - 0:35", "The Hook (বাস্তব গল্প)", "'Meet Rahim Bhai from Trishal, Mymensingh. Last monsoon, he lost 3 lakh BDT of fish in ONE night—simply because nobody noticed the pond oxygen crashing at 3:00 AM.' (অথবা সুন্দরবনের 100% মাছে মাইক্রোপ্লাস্টিকের গল্প বলুন!)"),
    ("0:35 - 1:15", "The Problem + 5 Whys", "'This isn't bad luck—it's a blind system. Bangladesh produces 5.018 million MT of fish, feeding 60%+ of our protein. Imported monitors cost 40,000+ BDT, so 95% of small farmers farm completely blind!'"),
    ("1:15 - 2:10", "The Solution + Live Demo", "হাতে ধরা আসল 3D-প্রিন্টেড প্রোটোটাইপ (অথবা 3D ভিডিও) দেখান! 'This is [Team Name]. Built in Bangladesh for just [X] BDT using solar power, off-grid LoRa, and waterproof sensors—it detects danger in 30 seconds and switches the aerator automatically.'"),
    ("2:10 - 2:55", "Business Model (Profit + Scale)", "'We don't rely on donations. Farmers pay [X] BDT once OR [Y] BDT/month Fish-as-a-Service. Gross margin is [Z]%, payback happens in 1 harvest (4 months), and our pilot with 5 farms gave us 3 signed Letters of Intent!'"),
    ("2:55 - 3:30", "Measurable SDG 14 Impact", "'Every 1,000 deployed units save [A] tons of fish / remove [B] tons of plastic / protect [C] hectares of mangrove—raising farmer income by 25%-35% by 2030.'"),
    ("3:30 - 4:00", "The Ask & Team Strength", "'We are a 4-member team combining Fisheries, Engineering, AI, and Business. With the $1,000,000 Hult Prize, we will scale to 50,000 units across Bangladesh, India, and Vietnam by 2030. Thank you!'"),
]

