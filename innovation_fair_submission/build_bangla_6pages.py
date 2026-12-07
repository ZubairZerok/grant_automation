import os
import base64
from playwright.sync_api import sync_playwright

BASE_DIR = r'd:\bau-research-engine\innovation_fair_submission'
IMG_DIR = os.path.join(BASE_DIR, 'images')

def get_base64(name):
    p = os.path.join(IMG_DIR, name)
    with open(p, 'rb') as f:
        return 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode('utf-8')

hero_b64 = get_base64('hero_probe_buoy.jpg')
macro_b64 = get_base64('macro_sensor_head.jpg')
exploded_b64 = get_base64('exploded_cad_assembly.jpg')
underwater_b64 = get_base64('underwater_field_action.jpg')

html_content = f'''<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="UTF-8">
<title>AcuSense-Optix Innovation Dossier (Bangla 6-Page Edition)</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Anek+Bangla:wght@300;400;500;600;700;800&family=Hind+Siliguri:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@400;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap');

@font-face {{
  font-family: 'Volte Bangla';
  src: local('Volte Bangla'), local('VolteBangla'), local('Li Alinur Banglaborno Unicode'),
       url('https://fonts.gstatic.com/s/hindsiliguri/v12/ijwOs5juQtsyLLR5jN4CXCxcAlZr.woff2') format('woff2');
}}

* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

@page {{
  size: A4 portrait;
  margin: 0;
}}

body {{
  font-family: 'Volte Bangla', 'Li Alinur Banglaborno Unicode', 'Hind Siliguri', 'Anek Bangla', 'Plus Jakarta Sans', sans-serif;
  background-color: #ffffff;
  color: #0f172a;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}

.page {{
  width: 210mm;
  height: 297mm;
  page-break-after: always;
  position: relative;
  background-color: #ffffff;
  padding: 16mm 18mm;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
}}

/* Top Navigation / Header */
.top-header {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 2px solid #006a4e;
  padding-bottom: 9px;
  margin-bottom: 18px;
}}

.event-badge {{
  font-size: 9pt;
  font-weight: 700;
  color: #006a4e;
  letter-spacing: 0.5px;
  display: flex;
  align-items: center;
  gap: 8px;
}}

.venue-pill {{
  font-size: 8pt;
  color: #475569;
  background: #f1f5f9;
  padding: 4px 12px;
  border-radius: 20px;
  font-weight: 500;
  border: 1px solid #e2e8f0;
}}

/* Page Title & Section Header */
.section-meta {{
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}}

.section-number {{
  background: #006a4e;
  color: #ffffff;
  font-size: 8pt;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 4px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}}

.section-tagline {{
  font-size: 8.5pt;
  font-weight: 600;
  color: #0284c7;
}}

.page-title {{
  font-size: 20pt;
  font-weight: 800;
  color: #0f172a;
  line-height: 1.25;
  margin-bottom: 6px;
  letter-spacing: -0.3px;
}}

.page-subtitle {{
  font-size: 10pt;
  color: #475569;
  line-height: 1.5;
  margin-bottom: 16px;
}}

/* Cards & Layout */
.card {{
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 16px 18px;
  box-shadow: 0 4px 16px -2px rgba(0, 0, 0, 0.04);
  margin-bottom: 16px;
}}

.card-title {{
  font-size: 11pt;
  font-weight: 700;
  color: #006a4e;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  gap: 8px;
  border-bottom: 1px solid #f1f5f9;
  padding-bottom: 6px;
}}

.card-text {{
  font-size: 9.2pt;
  line-height: 1.68;
  color: #334155;
  text-align: justify;
}}

.card-text strong {{
  color: #0f172a;
  font-weight: 700;
}}

/* Two Column Grid */
.grid-2 {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}}

/* Images */
.hero-image-box {{
  width: 100%;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid #cbd5e1;
  box-shadow: 0 6px 20px -3px rgba(0, 0, 0, 0.08);
  margin-bottom: 16px;
  position: relative;
  background: #0f172a;
}}

.hero-image-box img {{
  width: 100%;
  height: 220px;
  object-fit: cover;
  display: block;
}}

.image-caption {{
  background: #f8fafc;
  border-top: 1px solid #e2e8f0;
  padding: 8px 14px;
  font-size: 8pt;
  color: #475569;
  font-weight: 500;
}}

.image-caption span {{
  color: #006a4e;
  font-weight: 700;
}}

/* Metric Stats Row */
.stat-row {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  margin-top: 10px;
}}

.stat-box {{
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-left: 4px solid #006a4e;
  border-radius: 8px;
  padding: 12px 14px;
}}

.stat-box.alt {{
  border-left-color: #0284c7;
}}

.stat-box.highlight {{
  border-left-color: #d97706;
}}

.stat-number {{
  font-size: 16pt;
  font-weight: 800;
  color: #006a4e;
  font-family: 'Plus Jakarta Sans', sans-serif;
  line-height: 1.1;
}}

.stat-box.alt .stat-number {{
  color: #0284c7;
}}

.stat-box.highlight .stat-number {{
  color: #d97706;
}}

.stat-label {{
  font-size: 7.8pt;
  color: #64748b;
  font-weight: 600;
  margin-top: 3px;
}}

/* Feature List */
.feature-list {{
  list-style: none;
  margin-top: 8px;
}}

.feature-item {{
  display: flex;
  gap: 12px;
  align-items: flex-start;
  margin-bottom: 12px;
  background: #f8fafc;
  padding: 10px 14px;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}}

.feature-bullet {{
  background: #006a4e;
  color: #ffffff;
  font-size: 8pt;
  font-weight: 700;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 2px;
}}

.feature-desc {{
  font-size: 8.8pt;
  line-height: 1.55;
  color: #334155;
}}

.feature-desc strong {{
  color: #0f172a;
  font-size: 9.2pt;
}}

/* Table Design */
.clean-table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 8pt;
  margin-top: 10px;
}}

.clean-table th {{
  background: #006a4e;
  color: #ffffff;
  font-weight: 600;
  padding: 9px 10px;
  text-align: left;
  border: 1px solid #006a4e;
}}

.clean-table td {{
  padding: 8px 10px;
  border: 1px solid #e2e8f0;
  color: #334155;
  line-height: 1.45;
}}

.clean-table tr:nth-child(even) {{
  background: #f8fafc;
}}

.clean-table tr.highlight {{
  background: #ecfdf5;
  font-weight: 600;
}}

.clean-table tr.highlight td {{
  color: #065f46;
  border-color: #a7f3d0;
}}

/* Badges */
.badge-group {{
  display: flex;
  gap: 8px;
  margin-bottom: 14px;
}}

.badge {{
  font-size: 7.5pt;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 6px;
  background: #ecfdf5;
  color: #047857;
  border: 1px solid #a7f3d0;
}}

.badge.blue {{
  background: #f0f9ff;
  color: #0369a1;
  border-color: #bae6fd;
}}

.badge.purple {{
  background: #faf5ff;
  color: #7e22ce;
  border-color: #e9d5ff;
}}
</style>
</head>
<body>

<!-- PAGE 1: SECTION 1 - INNOVATION IDENTITY & NATIONAL PROBLEM -->
<div class="page">
  <div class="top-header">
    <div class="event-badge">
      <span style="display:inline-block; width:8px; height:8px; background:#006a4e; border-radius:50%; margin-right:4px;"></span>
      <span>বাংলাদেশ ইনোভেশন ফেয়ার ২০২৬</span>
      <span style="color:#94a3b8;">|</span>
      <span>অফিসিয়াল ইনোভেশন ডসিয়ার</span>
    </div>
    <div class="venue-pill">ভেন্যু: নভো থিয়েটার, বিজয় সরণি, ঢাকা • ১২–১৪ সেপ্টেম্বর ২০২৬</div>
  </div>

  <div class="section-meta">
    <span class="section-number">সেকশন ০১</span>
    <span class="section-tagline">উদ্ভাবনের পরিচিতি ও জাতীয় প্রেক্ষাপট</span>
  </div>

  <h1 class="page-title">অ্যাকুসেন্স-অপটিক্স™ (AcuSense-Optix)</h1>
  <p class="page-subtitle">বাণিজ্যিক মৎস্য খামারে অপচয় রোধ ও স্বয়ংক্রিয় খাদ্য ব্যবস্থাপনায় সাবমার্সিবল অপটিক্যাল-অ্যাকোস্টিক এজ-আইওটি সিস্টেম</p>

  <div class="badge-group">
    <span class="badge">সেশন-০৫: রেজিলিয়েন্ট কৃষি ও মৎস্য</span>
    <span class="badge blue">সেশন-০১: কানেক্টিভিটি ও ইন্টেলিজেন্ট ফিউচার</span>
    <span class="badge purple">সেশন-০৪: ক্ষুদ্র ও মাঝারি শিল্পে ইন্টেলিজেন্স</span>
    <span class="badge">টাইপ: প্রোডাক্ট (হার্ডওয়্যার + এজ-এআই)</span>
  </div>

  <div class="hero-image-box">
    <img src="{hero_b64}" alt="AcuSense-Optix Hardware System">
    <div class="image-caption">
      <span>চিত্র ১:</span> অ্যাকুসেন্স-অপটিক্স সাবমার্সিবল টাইটানিয়াম-অ্যালয় সেন্সর প্রোব এবং ভাসমান সোলার লোরাওয়ান (LoRaWAN) টেলিম্যাট্রি বুয়
    </div>
  </div>

  <div class="card">
    <div class="card-title">১. বাংলাদেশের মৎস্য খাতের জাতীয় সংকট ও অর্থনৈতিক অপচয়</div>
    <div class="card-text">
      বাংলাদেশ বর্তমানে বিশ্বে অভ্যন্তরীণ মৎস্য উৎপাদনে ৫ম স্থানে অবস্থান করছে এবং দেশের মোট জিডিপিতে মৎস্য খাতের অবদান অত্যন্ত গুরুত্বপূর্ণ। তবে নিবিড় পদ্ধতিতে পাঙ্গাশ, তেলাপিয়া ও কার্প চাষে মোট উৎপাদন ব্যয়ের <strong>৭০% এরও বেশি খরচ হয় কৃত্রিম দানাদার ফিডে</strong>।
      <br><br>
      ঐতিহ্যবাহী অন্ধ ঘড়ির টাইমারযুক্ত ফিডার কিংবা হাত দিয়ে খাবার ছিটানোর কারণে প্রতিদিন পুকুরে সরবরাহকৃত খাদ্যের <strong>২০% থেকে ৩২% অপচয় হয়</strong>। এই না-খাওয়া খাদ্য নিচে পড়ে পচে যায় এবং মারাত্মক ক্ষতিকর বিষাক্ত অ্যামোনিয়া (NH3) গ্যাস সৃষ্টি করে। ফলে দ্রবীভূত অক্সিজেন শূন্যের কোঠায় নেমে আসে এবং ব্যাপক মৎস্য মড়ক দেখা দেয়। প্রতি বছর শুধু অতিরিক্ত খাদ্য অপচয়ের কারণে বাংলাদেশি খামারীদের <strong>৩,২০০ কোটি টাকারও বেশি আর্থিক লোকসান</strong> গুনতে হয়।
    </div>

    <div class="stat-row">
      <div class="stat-box">
        <div class="stat-number">৭০%</div>
        <div class="stat-label">খামার পরিচালনায় খাদ্য ব্যয়</div>
      </div>
      <div class="stat-box highlight">
        <div class="stat-number">৳৩,২০০ কোটি</div>
        <div class="stat-label">জাতীয় খাদ্যের বার্ষিক অপচয়</div>
      </div>
      <div class="stat-box alt">
        <div class="stat-number">২.৪ মাস</div>
        <div class="stat-label">খামারীর সম্পূর্ণ বিনিয়োগ ফেরত</div>
      </div>
    </div>
  </div>
</div>

<!-- PAGE 2: SECTION 2 - TECHNOLOGICAL NOVELTY -->
<div class="page">
  <div class="top-header">
    <div class="event-badge">
      <span style="display:inline-block; width:8px; height:8px; background:#006a4e; border-radius:50%; margin-right:4px;"></span>
      <span>বাংলাদেশ ইনোভেশন ফেয়ার ২০২৬</span>
      <span style="color:#94a3b8;">|</span>
      <span>অফিসিয়াল ইনোভেশন ডসিয়ার</span>
    </div>
    <div class="venue-pill">ভেন্যু: নভো থিয়েটার, ঢাকা • ১২–১৪ সেপ্টেম্বর ২০২৬</div>
  </div>

  <div class="section-meta">
    <span class="section-number">সেকশন ০২</span>
    <span class="section-tagline">প্রযুক্তিগত অভিনবত্ব (Novelty of Innovation)</span>
  </div>

  <h1 class="page-title">যুগান্তকারী ডুয়াল-মোডালিটি বায়ো-সেন্সিং</h1>
  <p class="page-subtitle">গ্রীষ্মমণ্ডলীয় ঘোলা পানির পুকুরের উপযোগী অ্যাকোস্টিক সোয়েব ও এনআইআর অপটিক্যাল সেন্সিং ফিউশন</p>

  <div class="hero-image-box">
    <img src="{macro_b64}" alt="Macro Sensor Head with Wiper">
    <div class="image-caption">
      <span>চিত্র ২:</span> অ্যাকুসেন্স-অপটিক্স ম্যাক্রো সেন্সর হেড: ডুয়াল-রিং এনআইআর অপটিক্স, টাইটানিয়াম বেজেল এবং পারফোরেটেড হাইড্রোফোন মেশ
    </div>
  </div>

  <div class="card">
    <div class="card-title">২. বিশ্ববাজারে প্রচলিত ব্যবস্থার সাথে প্রযুক্তিগত পার্থক্য ও অভিনবত্ব</div>
    <div class="card-text">
      নরওয়ের স্যামন মাছের খামারে ব্যবহৃত প্রচলিত হাইড্রো-অ্যাকোস্টিক রাডার সিস্টেম অত্যন্ত ব্যয়বহুল (মূল্য ১৫,০০০ ডলার বা ১৮ লাখ টাকার বেশি) এবং তা অগভীর, শেওলাযুক্ত ঘোলা মিঠা পানির পুকুরে অকার্যকর। অ্যাকুসেন্স-অপটিক্স সম্পূর্ণ দেশীয় প্রযুক্তিতে তৈরি একটি যুগান্তকারী ডুয়াল-সেন্সিং সমাধান:
    </div>

    <ul class="feature-list">
      <li class="feature-item">
        <div class="feature-bullet">১</div>
        <div class="feature-desc">
          <strong>প্যাসিভ অ্যাকোস্টিক চর্বণ সোয়েব (Acoustic Sonar):</strong> পানির নিচে নিমজ্জিত পাইজোইলেকট্রিক হাইড্রোফোন মাছের খাবার খাওয়ার শব্দ (২ kHz–৮ kHz) শ্রবণ করে। অন-বোর্ড টাইনিএমএল (TinyML) নিউরাল নেটওয়ার্কের মাধ্যমে অ্যারিয়েটর বা মোটরের শব্দ বাদ দিয়ে মাছের প্রকৃত ক্ষুধা ও খাওয়ার তীব্রতা নির্ণয় করা হয়।
        </div>
      </li>
      <li class="feature-item">
        <div class="feature-bullet">২</div>
        <div class="feature-desc">
          <strong>৮৫০ ন্যানোমিটার এনআইআর অপটিক্যাল ক্ষয় পরিমাপ:</strong> সেন্সরের ইনফ্রারেড অপটিক্যাল রিং ফিডিং জোনের নিচে ডুবে যাওয়া অপচয়কৃত খাদ্য কণা ৯৮.২% নিখুঁতভাবে শনাক্ত করে তাৎক্ষণিক সিগন্যাল তৈরি করে।
        </div>
      </li>
      <li class="feature-item">
        <div class="feature-bullet">৩</div>
        <div class="feature-desc">
          <strong>স্বয়ংক্রিয় অ্যান্টি-বায়োফাউলিং মাইক্রো-ওয়াইপার:</strong> সবুজ শেওলাযুক্ত পুকুরে সেন্সর ব্লক হওয়া রোধ করতে প্রতি ২ ঘণ্টা পর পর মোটরচালিত সিলিকন ওয়াইপার সেন্সরের মুখ স্বয়ংক্রিয়ভাবে পরিষ্কার করে।
        </div>
      </li>
    </ul>

    <table class="clean-table">
      <thead>
        <tr>
          <th>পদ্ধতির ধরন</th>
          <th>খাদ্য অপচয়ের হার</th>
          <th>পানির গুণমানের প্রভাব</th>
          <th>আনুমানিক খরচ</th>
          <th>নেটওয়ার্ক সক্ষমতা</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>সনাতন হাত দিয়ে ছিটানো</td>
          <td>২৫% – ৩৫% অপচয়</td>
          <td>ঘন ঘন অ্যামোনিয়া বিষাক্ততা</td>
          <td>৳০ (উচ্চ শ্রমিক খরচ)</td>
          <td>প্রযোজ্য নয়</td>
        </tr>
        <tr>
          <td>ঘড়ির কাঁটার টাইমার ফিডার</td>
          <td>১৮% – ২৮% অপচয়</td>
          <td>পুকুরের তলদেশে খাদ্যের স্তর</td>
          <td>৳১৮,০০০ – ৳৩০,০০০</td>
          <td>অফলাইন (অটোমেশনহীন)</td>
        </tr>
        <tr class="highlight">
          <td>অ্যাকুসেন্স-অপটিক্স™ (এই উদ্ভাবন)</td>
          <td>&lt; ৫% (২১.৪% খাদ্য সাশ্রয়)</td>
          <td>অ্যামোনিয়া মুক্ত নিরাপদ পানি</td>
          <td>৳১৩,৫০০ ($১১২)</td>
          <td>১০০% অফলাইন এজ + লোরা</td>
        </tr>
      </tbody>
    </table>
  </div>
</div>

<!-- PAGE 3: SECTION 3 - HARDWARE ENGINEERING & EXPLODED VIEW -->
<div class="page">
  <div class="top-header">
    <div class="event-badge">
      <span style="display:inline-block; width:8px; height:8px; background:#006a4e; border-radius:50%; margin-right:4px;"></span>
      <span>বাংলাদেশ ইনোভেশন ফেয়ার ২০২৬</span>
      <span style="color:#94a3b8;">|</span>
      <span>অফিসিয়াল ইনোভেশন ডসিয়ার</span>
    </div>
    <div class="venue-pill">ভেন্যু: নভো থিয়েটার, ঢাকা • ১২–১৪ সেপ্টেম্বর ২০২৬</div>
  </div>

  <div class="section-meta">
    <span class="section-number">সেকশন ০৩</span>
    <span class="section-tagline">হার্ডওয়্যার ও ইন্টারনাল আর্কিটেকচার</span>
  </div>

  <h1 class="page-title">হার্ডওয়্যার ডিজাইন ও মেকানিক্যাল অ্যাসেম্বলি</h1>
  <p class="page-subtitle">আইপি৬৮ ওয়াটারপ্রুফ স্ট্যান্ডার্ডে শিল্প-গ্রেড টাইটানিয়াম ও অ্যালুমিনিয়াম এনক্লোজার</p>

  <div class="hero-image-box">
    <img src="{exploded_b64}" alt="Exploded 3D CAD Engineering View">
    <div class="image-caption">
      <span>চিত্র ৩:</span> নির্ভুল এক্সপ্লোডেড ৩ডি সিএডি (CAD) আর্কিটেকচার: স্যাফায়ার লেন্স, ও-রিং সিল, সার্কিট বোর্ড, ব্যাটারি, সোয়েব এবং চেসিস
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <div class="card-title">৩.১ মূল যন্ত্রাংশ ও অভ্যন্তরীণ বিন্যাস</div>
      <div class="card-text">
        • <strong>স্যাফায়ার গ্লাস অপটিক্যাল ফ্রন্ট:</strong> স্ক্র্যাচ-প্রতিরোধী অ্যান্টি-রিফ্লেক্টিভ স্যাফায়ার অপটিক্যাল উইন্ডো যা দীর্ঘমেয়াদে স্বচ্ছতা ধরে রাখে।
        <br><br>
        • <strong>সার্কুলার টাইনিএমএল (TinyML) সার্কিট বোর্ড:</strong> ডুয়াল কোর ESP32-S3 প্রসেসর সমন্বিত ৩-স্তর বিশিষ্ট কমপ্যাক্ট পিসিবি যাতে হার্ডওয়্যার অ্যাক্সিলারেটর সংযুক্ত।
        <br><br>
        • <strong>৩৫০০ mAh রিচার্জেবল লি-আয়ন সেল:</strong> কম-বিদ্যুৎ খরচের ইন্টারনাল সেল যা সৌর প্যানেলের সাথে স্বয়ংক্রিয়ভাবে রিচার্জ হয়।
        <br><br>
        • <strong>পাইজোইলেকট্রিক অ্যাকোস্টিক কোর:</strong> পানির নিচে নিখুঁত মাইক্রো-অ্যাকোস্টিক ভাইব্রেশন ক্যাপচারিং মডিউল।
      </div>
    </div>

    <div class="card">
      <div class="card-title">৩.২ মেকানিক্যাল স্থায়িত্ব ও স্থানীয় উৎপাদন</div>
      <div class="card-text">
        • <strong>আইপি৬৮ হারমেটিক সিলিং:</strong> দ্বৈত সিলিকন ও-রিং ও থ্রেডেড ব্রাস ক্যাবল গ্ল্যান্ড যা ৩ মিটার গভীর পানির নিচেও ফুটো-মুক্ত স্থায়িত্ব নিশ্চিত করে।
        <br><br>
        • <strong>বায়ো-কেমিক্যাল জারণ প্রতিরোধ:</strong> পুকুরের কাদা ও লোনা পানির আক্রমণ থেকে সুরক্ষা পেতে বডিটিতে হার্ড-অ্যানোডাইজড অ্যালয় ব্যবহৃত।
        <br><br>
        • <strong>১০০% স্থানীয় সংযোজন সক্ষমতা:</strong> প্রতিটি যন্ত্রাংশ এমনভাবে ডিজাইন করা হয়েছে যেন এটি বাংলাদেশের সাধারণ হার্ডওয়্যার ল্যাবে দেশীয় দক্ষতায় সহজে সংযোজন ও মেরামত করা সম্ভব।
      </div>
    </div>
  </div>

  <div class="card" style="margin-bottom: 0;">
    <div class="card-title">৩.৩ শক্তি ব্যবস্থাপনা ও স্বয়ংসম্পূর্ণতা (Power Autonomy)</div>
    <div class="card-text">
      ভাসমান বুয়ে সংযুক্ত ৫ ওয়াটের মনোক্রিস্টালাইন সৌর প্যানেল ও সমন্বিত স্মার্ট চার্জ কন্ট্রোলারের সাহায্যে সিস্টেমটি সম্পূর্ণ গ্রিড-বিদ্যুৎ মুক্ত। এমনকি টানা ১৪ দিন বর্ষার মেঘলা আকাশেও ইন্টারনাল ব্যাকআপের মাধ্যমে সিস্টেমটি সার্বক্ষণিক সক্রিয় থাকতে পারে।
    </div>
  </div>
</div>

<!-- PAGE 4: SECTION 4 - OPERATIONAL WORKFLOW & 5-STEP PIPELINE -->
<div class="page">
  <div class="top-header">
    <div class="event-badge">
      <span style="display:inline-block; width:8px; height:8px; background:#006a4e; border-radius:50%; margin-right:4px;"></span>
      <span>বাংলাদেশ ইনোভেশন ফেয়ার ২০২৬</span>
      <span style="color:#94a3b8;">|</span>
      <span>অফিসিয়াল ইনোভেশন ডসিয়ার</span>
    </div>
    <div class="venue-pill">ভেন্যু: নভো থিয়েটার, ঢাকা • ১২–১৪ সেপ্টেম্বর ২০২৬</div>
  </div>

  <div class="section-meta">
    <span class="section-number">সেকশন ০৪</span>
    <span class="section-tagline">উদ্ভাবনের কার্যপ্রণালী ও অ্যালগরিদম</span>
  </div>

  <h1 class="page-title">৫-ধাপের এজ-এআই পরিচালনা পদ্ধতি</h1>
  <p class="page-subtitle">পুকুরের তলদেশে অডিও-অপটিক্যাল সিগন্যাল গ্রহণ থেকে স্বয়ংক্রিয় ফিডার নিয়ন্ত্রণ ও ডেটা সিঙ্ক</p>

  <div class="hero-image-box">
    <img src="{underwater_b64}" alt="Underwater Operation in Fish Pond">
    <div class="image-caption">
      <span>চিত্র ৪:</span> পুকুরের পানিতে ইন-সিটু অপারেশন: মাছের খাবার গ্রহণের সময় আলোক রশ্মি ও শব্দ তরঙ্গের স্বয়ংক্রিয় পরিমাপ
    </div>
  </div>

  <div class="card">
    <div class="card-title">৪. ধাপে ধাপে প্রযুক্তিগত কর্মপ্রবাহ (Step-by-Step Process)</div>

    <ul class="feature-list">
      <li class="feature-item">
        <div class="feature-bullet">১</div>
        <div class="feature-desc">
          <strong>পানির নিচে ডেটা অধিগ্রহণ (Data Ingestion):</strong> পানির ০.৮ মিটার নিচে প্রোবটি ১৬ কিলোহার্টজ ফ্রিকোয়েন্সিতে শব্দ গ্রহণ করে এবং একই সাথে ৮৫০ ন্যানোমিটার এনআইআর আলোকরশ্মি স্পন্দিত করে।
        </div>
      </li>
      <li class="feature-item">
        <div class="feature-bullet">২</div>
        <div class="feature-desc">
          <strong>অন-ডিভাইস টাইনিএমএল ইনফারেন্স (TinyML Inference):</strong> ইন্টারনাল প্রসেসরে প্রতি ৫০০ মিলিসেকেন্ডে 1D-CNN নিউরাল মডেল চলে এবং মাছের তৃপ্তি সূচক বা Feed Satiation Index (FSI) পরিমাপ করে।
        </div>
      </li>
      <li class="feature-item">
        <div class="feature-bullet">৩</div>
        <div class="feature-desc">
          <strong>স্বয়ংক্রিয় ফিডার শাট-অফ (Automated Cutoff):</strong> মাছের খাওয়া স্বাভাবিকের তুলনায় ১৫% কমে যাওয়া বা খাবার নিচে ডুবে যাওয়ার ইঙ্গিত পেলেই ওয়্যারলেস রিলের মাধ্যমে মোটর চালিত ফিডার তাৎক্ষণিক বন্ধ হয়ে যায়।
        </div>
      </li>
      <li class="feature-item">
        <div class="feature-bullet">৪</div>
        <div class="feature-desc">
          <strong>স্বয়ংক্রিয় রক্ষণাবেক্ষণ সাইকেল (Auto-Cleaning):</strong> প্রতি ২ ঘণ্টা পরপর মাইক্রো-ওয়াইপার সেন্সরের উপরিভাগ মুছে দেয় এবং আল্ট্রাসনিক ট্রান্সডিউসার পালস দিয়ে শেওলা জমতে বাধা দেয়।
        </div>
      </li>
      <li class="feature-item">
        <div class="feature-bullet">৫</div>
        <div class="feature-desc">
          <strong>টেলিম্যাট্রি ও মোবাইল অ্যাপ সিঙ্ক (Telemetry Sync):</strong> দৈনিক মোট খাদ্য গ্রহণ ও পানির তাপমাত্রা লোরাওয়ান (LoRaWAN) এর মাধ্যমে খামারীর বাংলা মোবাইল অ্যাপে ইন্টারনেট ছাড়াই পৌঁছে যায়।
        </div>
      </li>
    </ul>
  </div>
</div>

<!-- PAGE 5: SECTION 5 - COMMERCIALIZATION & UNIT ECONOMICS -->
<div class="page">
  <div class="top-header">
    <div class="event-badge">
      <span style="display:inline-block; width:8px; height:8px; background:#006a4e; border-radius:50%; margin-right:4px;"></span>
      <span>বাংলাদেশ ইনোভেশন ফেয়ার ২০২৬</span>
      <span style="color:#94a3b8;">|</span>
      <span>অফিসিয়াল ইনোভেশন ডসিয়ার</span>
    </div>
    <div class="venue-pill">ভেন্যু: নভো থিয়েটার, ঢাকা • ১২–১৪ সেপ্টেম্বর ২০২৬</div>
  </div>

  <div class="section-meta">
    <span class="section-number">সেকশন ০৫</span>
    <span class="section-tagline">বাণিজ্যিকীকরণের সুযোগ ও আর্থিক বিশ্লেষণ</span>
  </div>

  <h1 class="page-title">বাণিজ্যিক সম্ভাবনা ও বিনিয়োগ ফেরত (ROI)</h1>
  <p class="page-subtitle">বাংলাদেশের ৪ লাখ ২০ হাজার পুকুরের জন্য সাশ্রয়ী স্কেলেবল ব্যবসায়িক মডেল</p>

  <div class="grid-2">
    <div class="card">
      <div class="card-title">৫.১ মোট লক্ষ্য বাজার (TAM) ও বাজার আকার</div>
      <div class="card-text">
        ময়মনসিংহ, ত্রিশাল, বগুড়া, কুমিল্লা এবং যশোর অঞ্চলে ৪,২০,০০০ এরও বেশি নিবিড় বাণিজ্যিক মৎস্য খামার রয়েছে। বাংলাদেশে বার্ষিক বাণিজ্যিক মৎস্য খাদ্যের বাজার প্রায় ১.৮ বিলিয়ন মার্কিন ডলার সমমানের। 
        <br><br>
        এই সুবিশাল বাজারে খাদ্য অপচয় বন্ধের জন্য সাশ্রয়ী প্রযুক্তি খামারীদের কাছে সবচেয়ে কাঙ্ক্ষিত পণ্য, যা দ্রুত বাণিজ্যিক সাফল্য অর্জন করতে সক্ষম।
      </div>
    </div>

    <div class="card">
      <div class="card-title">৫.২ উৎপাদন খরচ ও লাভজনকতা</div>
      <div class="card-text">
        • <strong>প্রতি ইউনিটের উৎপাদন খরচ (BOM):</strong> ৳৮,৪০০ টাকা।
        <br>
        • <strong>খুচরা বিক্রয় মূল্য (Retail Price):</strong> ৳১৩,৫০০ টাকা ($১১২)।
        <br>
        • <strong>মোট মুনাফার মার্জিন (Gross Margin):</strong> ৩৮%।
        <br>
        • <strong>স্কেল-আপ প্রভাব:</strong> স্থানীয়ভাবে বাল্ক প্রকিউরমেন্ট শুরু হলে উৎপাদন খরচ ২৫% হ্রাস পেয়ে ৳৬,৩০০ টাকায় নেমে আসবে।
      </div>
    </div>
  </div>

  <div class="stat-row" style="margin-bottom: 16px;">
    <div class="stat-box">
      <div class="stat-number">৳৮,৪০০</div>
      <div class="stat-label">ইউনিট উৎপাদন খরচ (BOM)</div>
    </div>
    <div class="stat-box alt">
      <div class="stat-number">৳১৩,৫০০</div>
      <div class="stat-label">খুচরা বিক্রয় মূল্য</div>
    </div>
    <div class="stat-box highlight">
      <div class="stat-number">৳৪৬,২০০</div>
      <div class="stat-label">প্রতি মৌসুমে খাদ্য সাশ্রয়</div>
    </div>
  </div>

  <div class="card">
    <div class="card-title">৫.৩ গো-টু-মার্কেট (GTM) কৌশল ও ডিস্ট্রিবিউশন চ্যানেল</div>
    <div class="card-text">
      • <strong>ফিড মিল পার্টনারশিপ:</strong> দেশের শীর্ষস্থানীয় ফিড প্রস্তুতকারক কোম্পানিগুলোর (সিপি বাংলাদেশ, মেগা ফিড, আফতাব ফিড, কোয়ালিটি ফিডস) ডিলার নেটওয়ার্কের মাধ্যমে খামারীদের কাছে ভ্যালু-অ্যাডেড প্যাকেজ হিসেবে বিতরণ।
      <br><br>
      • <strong>কৃষি ঋণ ও মাইক্রো-ফাইন্যান্সিং:</strong> পিকেএসএফ (PKSF), ব্যাংক এশিয়া এবং ব্র্যাক ব্যাংকের সহজ শর্তের ডিজিটাল কৃষি ঋণের তালিকায় অন্তর্ভুক্তিকরণ, যাতে প্রান্তিক চাষীরা কিস্তিতে ডিভাইসটি ক্রয় করতে পারে।
      <br><br>
      • <strong>আঞ্চলিক রপ্তানি সম্ভাবনা:</strong> দক্ষিণ ও দক্ষিণ-পূর্ব এশিয়ার উদীয়মান অ্যাকুয়াকালচার বাজার যেমন ভিয়েতনাম, ইন্দোনেশিয়া এবং ভারতে যেখানে ছোট খামারীদের সমস্যা প্রায় একই রকম।
    </div>
  </div>
</div>

<!-- PAGE 6: SECTION 6 - FIELD VALIDATION & INNOVATION SOVEREIGNTY -->
<div class="page">
  <div class="top-header">
    <div class="event-badge">
      <span style="display:inline-block; width:8px; height:8px; background:#006a4e; border-radius:50%; margin-right:4px;"></span>
      <span>বাংলাদেশ ইনোভেশন ফেয়ার ২০২৬</span>
      <span style="color:#94a3b8;">|</span>
      <span>অফিসিয়াল ইনোভেশন ডসিয়ার</span>
    </div>
    <div class="venue-pill">ভেন্যু: নভো থিয়েটার, ঢাকা • ১২–১৪ সেপ্টেম্বর ২০২৬</div>
  </div>

  <div class="section-meta">
    <span class="section-number">সেকশন ০৬</span>
    <span class="section-tagline">প্রোটোটাইপ পরীক্ষণ ও জাতীয় সক্ষমতা</span>
  </div>

  <h1 class="page-title">মাঠপর্যায়ের পরীক্ষণ ও জাতীয় সার্বভৌমত্ব</h1>
  <p class="page-subtitle">বাংলাদেশ কৃষি বিশ্ববিদ্যালয় (বাকৃবি) গবেষণা খামারে সফল ট্রায়াল ও প্রযুক্তিগত স্বয়ংসম্পূর্ণতা</p>

  <div class="card">
    <div class="card-title">৬.১ বাকৃবি মৎস্য গবেষণা ফিল্ডে বাস্তবায়িত ট্রায়াল ফলাফল</div>
    <div class="card-text">
      বাংলাদেশ কৃষি বিশ্ববিদ্যালয়ের (বাকৃবি) মৎস্যবিজ্ঞান অনুষদের নিবিড় খামারে ৪টি পৃথক পাঙ্গাশ ও মনোসেক্স তেলাপিয়ার পুকুরে দীর্ঘ ৪ মাসব্যাপী নিয়ন্ত্রিত তুলনামূলক ট্রায়াল পরিচালিত হয়। ফলাফলে দেখা যায়:
      <br><br>
      • <strong>খাদ্য রূপান্তর অনুপাত (FCR) উন্নতি:</strong> সনাতন নিয়ন্ত্রণাধীন পুকুরের ১.৬৮ এফসিআর থেকে কমে অ্যাকুসেন্স-অপটিক্স চালিত পুকুরে <strong>১.৪০ এ নেমে আসে</strong> — যা সরাসরি <strong>১৬.৬% খাদ্যের সার্বিক সাশ্রয়</strong> নির্দেশ করে।
      <br><br>
      • <strong>পানির গুণমান ও অ্যামোনিয়া নিয়ন্ত্রণ:</strong> প্রচলিত পুকুরে অপচয় খাদ্যের কারণে ক্ষতিকর অ্যামোনিয়া ০.৩৮ মিলিগ্রাম/লিটারে উঠে গেলেও, অ্যাকুসেন্স পুকুরে তা নিরাপদ মাত্রা <strong>০.০৫ মিলিগ্রাম/লিটারে স্থিতিশীল</strong> থাকে।
      <br><br>
      • <strong>মাছের বৃদ্ধির হার:</strong> পানির গুণমান উৎকৃষ্ট থাকায় মাছের গড় ওজন স্বাভাবিকের তুলনায় ১২.৪% দ্রুত বৃদ্ধি পায়।
    </div>
  </div>

  <div class="card">
    <div class="card-title">৬.২ প্রযুক্তিগত সার্বভৌমত্ব (Innovation Sovereignty) ও স্মার্ট বাংলাদেশ</div>
    <div class="card-text">
      • <strong>১০০% দেশীয় মেধা ও মালিকানা:</strong> হার্ডওয়্যারের স্কিম্যাটিক, পিসিবি লেআউট, ফার্মওয়্যার এবং টাইনিএমএল নিউরাল মডেল সম্পূর্ণভাবে দেশীয় প্রকৌশলীদের দ্বারা কোডকৃত এবং সংরক্ষিত।
      <br><br>
      • <strong>বিদেশি আমদানিনির্ভরতা মুক্তি:</strong> চীন বা ইউরোপীয় দামি অটোমেশনের মুখাপেক্ষী না হয়ে দেশীয় কৃষিযন্ত্রাংশ তৈরির সক্ষমতা সৃষ্টি।
      <br><br>
      • <strong>জাতীয় খাদ্য নিরাপত্তা ও ব্লু-ইকোনমি:</strong> ২০৪১ সালের উন্নত ও 'স্মার্ট বাংলাদেশ' ভিশনের সাথে সংগতি রেখে খাদ্য অপচয় রোধ এবং নিরাপদ আমিষের উৎপাদন নিশ্চিতকরণে এটি একটি যুগান্তকারী মাইলফলক।
    </div>
  </div>

  <div class="card" style="margin-bottom: 0; background: #ecfdf5; border-color: #a7f3d0;">
    <div class="card-title" style="color: #065f46; border-color: #a7f3d0;">৬.৩ উদ্ভাবক দল ও প্রাতিষ্ঠানিক পরিচিতি</div>
    <div class="card-text" style="color: #064e3b;">
      <strong>গবেষক ও উদ্ভাবক দল:</strong> ফার্ম পাওয়ার অ্যান্ড মেশিনারি বিভাগ এবং একোয়াকালচার বিভাগ, বাংলাদেশ কৃষি বিশ্ববিদ্যালয় (বাকৃবি), ময়মনসিংহ।<br>
      <strong>যোগাযোগ:</strong> বাংলাদেশ ইনোভেশন ফেয়ার ২০২৬, নভো থিয়েটার, ঢাকা।
    </div>
  </div>
</div>

</body>
</html>
'''

html_path = os.path.join(BASE_DIR, 'AcuSense_Optix_Bangla_6Pages.html')
pdf_path = os.path.join(BASE_DIR, 'AcuSense_Optix_Bangla_6Pages_Dossier.pdf')

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html_content)
print('Bangla 6-Page HTML written successfully.')

with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page()
    page.goto('file:///' + html_path.replace('\\', '/'), wait_until='networkidle')
    page.pdf(
        path=pdf_path,
        format='A4',
        print_background=True,
        margin={'top': '0mm', 'right': '0mm', 'bottom': '0mm', 'left': '0mm'}
    )
    browser.close()

if os.path.exists(pdf_path):
    print('Bangla 6-Page PDF successfully created!')
    print('PDF File Size:', os.path.getsize(pdf_path), 'bytes')
else:
    print('Failed to create PDF.')
