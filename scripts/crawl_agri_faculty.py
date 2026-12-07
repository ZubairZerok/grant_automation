import asyncio
import json
import sqlite3
import re
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
OUTPUT_JSON = ROOT / "artifacts" / "agri_faculty_profiles.json"

# Known root domains for institutions (approximate mapping)
DOMAIN_MAP = {
    'sher_e_bangla': 'https://sau.edu.bd',
    'sylhet_agri': 'https://sau.ac.bd',
    'bsmrau': 'https://bsmrau.edu.bd',
    'cvasu': 'https://cvasu.ac.bd',
    'khulna_agri': 'https://kau.edu.bd',
    'habiganj_agri': 'https://hau.ac.bd',
    'pstu': 'https://pstu.ac.bd',
    'bari': 'http://www.bari.gov.bd',
    'brri': 'http://www.brri.gov.bd',
    'bjri': 'http://www.bjri.gov.bd',
    'bina': 'https://bina.gov.bd',
    'blri': 'https://blri.gov.bd',
    'bfri_fish': 'https://fri.gov.bd'
}

async def heuristic_scrape(page, url):
    """Attempt to find faculty names by looking for common academic titles."""
    try:
        print(f"    Navigating to {url} ...")
        await page.goto(url, timeout=15000, wait_until="domcontentloaded")
        await page.wait_for_timeout(2000) # Let dynamic content load
        
        # Extract text that looks like a name with a title
        # We will extract all text nodes and filter by Regex
        content = await page.evaluate('''() => {
            return document.body.innerText;
        }''')
        
        lines = content.split('\n')
        faculty = set()
        
        # Regex to match names starting with Dr., Prof., Professor, Mr., Md.
        name_regex = re.compile(r'^(?:Dr\.|Prof\.|Professor|Mr\.|Ms\.|Md\.|Assoc\.|Assist\.)\s+([A-Za-z\.\s\-]+)', re.IGNORECASE)
        
        for line in lines:
            line = line.strip()
            if len(line) < 5 or len(line) > 60:
                continue
            match = name_regex.search(line)
            if match:
                name = match.group(0).strip()
                # filter out obvious false positives
                if 'university' not in name.lower() and 'department' not in name.lower():
                    faculty.add(name)
                    
        return list(faculty)
    except Exception as e:
        print(f"    Failed to scrape {url}: {e}")
        return []

async def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    # Fetch agricultural institutions (all in this DB, excluding BAU as it's done)
    cur.execute("SELECT slug, name FROM institutions WHERE slug != 'bau'")
    institutions = cur.fetchall()
    conn.close()

    all_faculty = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
        page = await context.new_page()

        for slug, name in institutions:
            print(f"Processing: {name} ({slug})")
            domain = DOMAIN_MAP.get(slug)
            
            if not domain:
                print(f"  Skipping {slug}, no known domain mapped.")
                continue
            
            # We will try a few common paths
            paths = [
                "/faculty", "/faculties", "/teachers", "/department", 
                "/about/faculty", "/academic/faculty", ""
            ]
            
            inst_faculty = set()
            for path in paths:
                url = f"{domain}{path}"
                names = await heuristic_scrape(page, url)
                inst_faculty.update(names)
                if len(inst_faculty) > 50:
                    break # Probably found enough on this path
            
            print(f"  Found {len(inst_faculty)} potential faculty members for {slug}.")
            for f_name in inst_faculty:
                all_faculty.append({
                    "name": f_name,
                    "institution_slug": slug,
                    "institution_name": name
                })

        await browser.close()

    print(f"Total faculty discovered across Agri institutions: {len(all_faculty)}")
    
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(all_faculty, f, indent=2, ensure_ascii=False)
        
    print(f"Saved to {OUTPUT_JSON}")

if __name__ == "__main__":
    asyncio.run(main())
