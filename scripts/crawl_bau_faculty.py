import asyncio
import json
import urllib.parse
from playwright.async_api import async_playwright

acronyms = [
    'abg', 'achem', 'ae', 'af', 'agext', 'agrof', 'agromet', 'agron', 'am', 'an', 'aq', 'as', 
    'bmb', 'brtc', 'cbot', 'csm', 'ds', 'entom', 'fbg', 'fet', 'fm', 'fpm', 'fsee', 'ft', 
    'gpb', 'hort', 'iwm', 'lan', 'mfs', 'phy', 'ppath', 'ps', 'rs', 'ss', 'sst', 'stat', 
    'vah', 'vm', 'vmh', 'vpar', 'vpath', 'vpha', 'vphy', 'vso'
]

async def scrape_department(page, acronym):
    url = f"https://{acronym}.bau.edu.bd/pages/faculty"
    print(f"Scraping {url}...")
    try:
        await page.goto(url, timeout=30000, wait_until="networkidle")
        # Give JS a moment to render the cards
        await page.wait_for_timeout(2000)
        
        # In the DOM, faculty members are typically inside grid items or cards
        # We can look for cards that have an image and some text
        # Let's extract all the inner text of likely elements or just parse structured divs.
        
        # A robust way is to find elements containing the text "View Profile"
        faculty_data = await page.evaluate('''() => {
            const results = [];
            // Assuming Nuxt structures might vary, let's grab all links to profiles
            const profileLinks = Array.from(document.querySelectorAll('a')).filter(a => a.href.includes('/profile/'));
            
            // To avoid duplicates
            const seen = new Set();
            
            for (let a of profileLinks) {
                if (seen.has(a.href)) continue;
                seen.add(a.href);
                
                // Usually the structure is a card containing Name, Designation, Department
                // Let's traverse up to a common container
                let container = a.parentElement;
                let depth = 0;
                while (container && depth < 5) {
                    if (container.innerText.includes('Department of')) {
                        break;
                    }
                    container = container.parentElement;
                    depth++;
                }
                
                if (container) {
                    // Split the inner text by newline to guess the fields
                    const lines = container.innerText.split('\\n').map(l => l.trim()).filter(l => l.length > 0);
                    // Usually: [Designation, Name, Department, "View Profile"]
                    // Let's try to extract them based on keywords
                    let designation = '';
                    let name = '';
                    let department = '';
                    
                    for (let i = 0; i < lines.length; i++) {
                        if (lines[i].includes('Department of')) {
                            department = lines[i];
                            // Name is usually the line right before
                            if (i > 0) name = lines[i-1];
                            // Designation is usually the line before name
                            if (i > 1) designation = lines[i-2];
                            break;
                        }
                    }
                    
                    if (name && department) {
                        results.push({
                            name: name,
                            designation: designation,
                            department: department,
                            profile_url: a.href
                        });
                    }
                }
            }
            return results;
        }''')
        
        print(f"  Found {len(faculty_data)} faculty members.")
        return faculty_data
        
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return []

async def main():
    all_faculty = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        for ac in acronyms:
            faculty = await scrape_department(page, ac)
            for f in faculty:
                f['acronym'] = ac
            all_faculty.extend(faculty)
            
        await browser.close()
        
    # Deduplicate by profile_url
    unique_faculty = {}
    for f in all_faculty:
        if f['profile_url'] not in unique_faculty:
            unique_faculty[f['profile_url']] = f
            
    final_list = list(unique_faculty.values())
    print(f"Total unique faculty discovered: {len(final_list)}")
    
    import os
    os.makedirs('artifacts', exist_ok=True)
    with open('artifacts/bau_faculty_profiles.json', 'w', encoding='utf-8') as f:
        json.dump(final_list, f, indent=2, ensure_ascii=False)
        
if __name__ == "__main__":
    asyncio.run(main())
