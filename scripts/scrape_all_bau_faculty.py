import asyncio
import json
import re
from playwright.async_api import async_playwright

acronyms = [
    'abg', 'achem', 'ae', 'af', 'agext', 'agrof', 'agromet', 'agron', 'am', 'an', 'aq', 'as', 
    'bmb', 'brtc', 'cbot', 'csm', 'ds', 'entom', 'fbg', 'fet', 'fm', 'fpm', 'fsee', 'ft', 
    'gpb', 'hort', 'iwm', 'lan', 'mfs', 'phy', 'ppath', 'ps', 'rs', 'ss', 'sst', 'stat', 
    'vah', 'vm', 'vmh', 'vpar', 'vpath', 'vpha', 'vphy', 'vso'
]

def parse_layout_a(text, ac):
    results = []
    blocks = re.split(r'Name\s*:', text)
    for block in blocks[1:]:
        lines = [l.strip() for l in block.split('\n') if l.strip()]
        if not lines: continue
        
        name = lines[0].strip()
        designation = None
        dept = None
        email = None
        phone = None
        
        for line in lines:
            if 'Designation :' in line:
                designation = line.split('Designation :')[-1].strip()
            elif 'Department :' in line:
                dept = line.split('Department :')[-1].strip()
            elif 'Email :' in line:
                email = line.split('Email :')[-1].strip()
            elif 'Contact No :' in line:
                phone = line.split('Contact No :')[-1].strip()
        
        if name and len(name) > 2:
            results.append({
                'name': name,
                'designation': designation,
                'department': dept or ac,
                'email': email,
                'mobile': phone,
                'acronym': ac
            })
    return results

def parse_layout_b(text, ac):
    results = []
    # Using case-insensitive match for "View Profile"
    blocks = re.split(r'(?i)view profile', text)
    for block in blocks[:-1]:
        lines = [l.strip() for l in block.split('\n') if l.strip()]
        if len(lines) >= 3:
            dept = ''
            name = ''
            designation = ''
            # Search from bottom up in this block
            for i in range(len(lines)-1, -1, -1):
                if 'Department of' in lines[i]:
                    dept = lines[i]
                    if i > 0: name = lines[i-1]
                    if i > 1: designation = lines[i-2]
                    break
            
            if name and dept and len(name.split()) >= 2 and len(name) < 50:
                results.append({
                    'name': name,
                    'designation': designation,
                    'department': dept,
                    'email': None,
                    'mobile': None,
                    'acronym': ac
                })
    return results

async def fetch_department(browser, ac):
    url = f"https://{ac}.bau.edu.bd/pages/faculty"
    page = await browser.new_page()
    try:
        await page.goto(url, wait_until="networkidle", timeout=30000)
        await page.wait_for_timeout(2000) # Give extra time for JS
        
        text = await page.evaluate('''() => document.body.innerText''')
        
        faculty = parse_layout_a(text, ac)
        if len(faculty) < 3:
            faculty = parse_layout_b(text, ac)
            
        print(f"[{ac}] Found {len(faculty)} faculty.")
        return faculty
        
    except Exception as e:
        print(f"[{ac}] Error: {e}")
        return []
    finally:
        await page.close()

async def main():
    print("Starting Playwright full BAU faculty scrape...")
    all_faculty = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        # We can run these concurrently in batches
        batch_size = 5
        for i in range(0, len(acronyms), batch_size):
            batch = acronyms[i:i+batch_size]
            tasks = [fetch_department(browser, ac) for ac in batch]
            results = await asyncio.gather(*tasks)
            for r in results:
                all_faculty.extend(r)
                
        await browser.close()
            
    unique = {}
    for f in all_faculty:
        key = f"{f['name'].lower().strip()}_{f['department'].lower().strip()}"
        if key not in unique:
            unique[key] = f
        else:
            if not unique[key]['email'] and f['email']:
                unique[key]['email'] = f['email']
            if not unique[key]['mobile'] and f['mobile']:
                unique[key]['mobile'] = f['mobile']
                
    final_list = list(unique.values())
    print(f"Total unique faculty scraped: {len(final_list)}")
    
    with open('artifacts/full_bau_faculty_profiles.json', 'w', encoding='utf-8') as f:
        json.dump(final_list, f, indent=2, ensure_ascii=False)

if __name__ == '__main__':
    asyncio.run(main())
