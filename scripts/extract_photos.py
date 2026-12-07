import asyncio
import httpx
from bs4 import BeautifulSoup
import sqlite3
import re

def normalize_name(name: str) -> str:
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.|Md\.|Md|Mohammed|Mohammad)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^(Dr\.|Prof\.|Professor|Mr\.|Mrs\.|Ms\.|Miss\.)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'[^\w\s]', ' ', name)
    return re.sub(r'\s+', ' ', name.lower().strip())

async def extract_photos_from_html(url, client):
    try:
        resp = await client.get(url, timeout=30.0)
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        photos = {} # name_norm -> photo_url
        
        # In Layout A, images are usually in the same container or preceding the name.
        # Let's find all text nodes containing 'Name :'
        for elem in soup.find_all(string=re.compile(r'Name\s*:', re.IGNORECASE)):
            parent = elem.parent
            # Look up a few levels to find a common container
            container = parent
            for _ in range(5):
                if container and container.name not in ['body', 'html']:
                    img = container.find('img', src=re.compile(r'employee_photo'))
                    if img:
                        # Extract the name
                        text = container.get_text(separator=' ')
                        name_match = re.search(r'Name\s*:\s*([^:]+?)(?:Designation|Department|Contact|Email|$)', text, re.IGNORECASE)
                        if name_match:
                            raw_name = name_match.group(1).strip()
                            norm = normalize_name(raw_name)
                            if norm and len(norm) > 3:
                                photos[norm] = img['src']
                        break
                if container:
                    container = container.parent
                    
        return photos
    except Exception as e:
        print(f"Failed {url}: {e}")
        return {}

async def main():
    db_path = r'database\bau_research.db'
    conn = sqlite3.connect(db_path, timeout=60.0)
    conn.execute('PRAGMA busy_timeout = 60000')
    conn.execute('PRAGMA journal_mode = WAL')
    cur = conn.cursor()
    
    # Get all acronyms for BAU faculties
    acronyms = [
        'abg', 'achem', 'ae', 'af', 'agext', 'agrof', 'agromet', 'agron', 'am', 'an', 'aq', 'as', 
        'bmb', 'brtc', 'cbot', 'csm', 'ds', 'entom', 'fbg', 'fet', 'fm', 'fpm', 'fsee', 'ft', 
        'gpb', 'hort', 'iwm', 'lan', 'mfs', 'phy', 'ppath', 'ps', 'rs', 'ss', 'sst', 'stat', 
        'vah', 'vm', 'vmh', 'vpar', 'vpath', 'vpha', 'vphy', 'vso'
    ]
    
    print("Scraping photo URLs...")
    all_photos = {}
    async with httpx.AsyncClient(verify=False, headers={'User-Agent': 'Mozilla/5.0'}) as client:
        tasks = [extract_photos_from_html(f"https://{ac}.bau.edu.bd/pages/faculty", client) for ac in acronyms]
        results = await asyncio.gather(*tasks)
        for r in results:
            all_photos.update(r)
            
    print(f"Extracted {len(all_photos)} photos from HTML.")
    
    if not all_photos:
        print("No photos extracted.")
        return

    faculty = cur.execute('''
        SELECT f.id, f.employee_name, f.author_id 
        FROM bau_faculty f
        WHERE f.author_id IS NOT NULL
    ''').fetchall()
    
    updated = 0
    for fid, name, auth_id in faculty:
        norm = normalize_name(name)
        # Try direct match
        matched_url = all_photos.get(norm)
        
        # Try fuzzy match
        if not matched_url:
            for k, url in all_photos.items():
                if norm in k or k in norm:
                    matched_url = url
                    break
                    
        if matched_url:
            cur.execute("UPDATE scholar_profiles SET photo_url = ? WHERE author_id = ?", (matched_url, auth_id))
            updated += 1
            
    conn.commit()
    print(f"Updated {updated} profile photos in the database.")

if __name__ == "__main__":
    asyncio.run(main())
