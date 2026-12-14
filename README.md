# ScholarInsyt — BAU Agro-Research Intelligence & AgroTech Maker Blueprints

Repository for the **BAU Agro-Research Intelligence Engine** (`database/bau_research.db`, FastAPI backend, Next.js frontend, OpenAlex extraction pipelines) and curated AgroTech commercialization & DIY robotics catalogs.

## Downloadable PDF Compendiums

1. **[বাংলা এগ্রো-রোবোটিক্স মেকার ও স্টার্টআপ ব্লুপ্রিন্ট ২০২৬ (Bangla 42-Project DIY-to-Launch PDF — 56 Pages, 1.42 MB)](https://github.com/ZubairZerok/grant_automation/raw/main/Bangla_Agro_Robotics_DIY_to_Launch_Blueprint_2026.pdf)**
   - **৭টি সেক্টর × ৬টি করে = ৪২টি সহজ ও বাস্তবসম্মত রোবোটিক্স প্রজেক্ট** (মৎস্য/অ্যাকুয়াকালচার, পশুপালন/ডেইরি/পোল্ট্রি, ভেটেরিনারি সায়েন্স, স্মার্ট কৃষি, এগ্রো মেকানাইজেশন, ড্রোন/UAV, এবং ৩ডি প্রিন্টিং)।
   - প্রতিটি প্রজেক্টে **পার্টস তালিকা (BOM), বাংলাদেশের কোথায় পাবেন, আনুমানিক বাজেট, ধাপে ধাপে বানানোর নিয়ম, লঞ্চ-রেডি চেকলিস্ট, ফান্ডিং আবেদন গাইড ও ক্রেতা কমিউনিটি**।

2. **[AgroTech Product Ideas Master Catalog 2026 (English + Bengali Merged Ventures — 2,803 Pages, 18.87 MB)](https://github.com/ZubairZerok/grant_automation/raw/main/AgroTech_Product_Ideas_Master_Catalog_2026.pdf)**
   - **37,249 deduplicated AgroTech product blueprints** across 8 categories & 6 agricultural sectors, plus **13 Flagship Industrial Product Suites** (`VarietaGen`, `PhenoVision`, `StressMatrix`, `PhytoGuard`, `TissueForge`, `AquaBreeder`, `AquaPatho`, `VetImmuno`, `RumenOptima`, `SoilBioMetric`, `NutraMatrix`, `EcoToxScan`, `AgriStats Studio`).

## Key Generator Scripts
- `scripts/extract_agrotech_ideas.py` — Extracts, deduplicates, cleans, and exports `data/exports/agrotech_product_ideas.json.gz`.
- `scripts/build_agrotech_pdf.py` — Builds `AgroTech_Product_Ideas_Master_Catalog_2026.pdf`.
- `scripts/bangla_robotics_data_1.py`, `scripts/bangla_robotics_data_2.py`, `scripts/build_bangla_robotics_pdf.py` — Builds `Bangla_Agro_Robotics_DIY_to_Launch_Blueprint_2026.pdf`.
