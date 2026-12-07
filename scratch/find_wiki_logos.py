import urllib.request
import json
import urllib.parse
import ssl
import time

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Descriptive User-Agent per Wikimedia policy
headers = {
    'User-Agent': 'BAUResearchLogoFinder/1.0 (zubair@example.com) Python-urllib/3.x'
}

def get_wiki_logo(title):
    safe_title = urllib.parse.quote(title)
    url = f"https://en.wikipedia.org/w/api.php?action=query&titles={safe_title}&prop=pageimages&format=json&pithumbsize=500"
    try:
        time.sleep(1.5) # Throttling to respect Wikipedia's rate limit
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=5) as response:
            res = json.loads(response.read().decode('utf-8'))
            pages = res.get("query", {}).get("pages", {})
            for page_id, page_info in pages.items():
                thumbnail = page_info.get("thumbnail", {})
                source = thumbnail.get("source")
                if source:
                    return source
    except Exception as e:
        print(f"Error for {title}: {e}")
    return None

targets = {
    "cvasu": "Chattogram Veterinary and Animal Sciences University",
    "bsmrau": "Bangabandhu Sheikh Mujibur Rahman Agricultural University",
    "barc": "Bangladesh Agricultural Research Council",
    "bari": "Bangladesh Agricultural Research Institute",
    "brri": "Bangladesh Rice Research Institute",
    "bjri": "Bangladesh Jute Research Institute",
    "bina": "Bangladesh Institute of Nuclear Agriculture",
    "bsri": "Bangladesh Sugarcrop Research Institute",
    "srdi": "Soil Resource Development Institute",
    "blri": "Bangladesh Livestock Research Institute",
    "bwmri": "Bangladesh Wheat and Maize Research Institute",
    "bfri_fish": "Bangladesh Fisheries Research Institute",
    "btri": "Bangladesh Tea Research Institute",
    "bfri_forest": "Bangladesh Forest Research Institute",
    "exim_bank_agri": "Exim Bank Agricultural University Bangladesh",
}

for slug, name in targets.items():
    print(f"Fetching {slug} ({name})...")
    logo_url = get_wiki_logo(name)
    if logo_url:
        print(f"RESULT: {slug}: '{logo_url}'")
    else:
        # try searching
        print(f"  NOT FOUND DIRECTLY. Searching for '{name}'...")
        time.sleep(1.5)
        search_url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(name)}&format=json"
        try:
            req = urllib.request.Request(search_url, headers=headers)
            with urllib.request.urlopen(req, context=ctx, timeout=5) as response:
                search_res = json.loads(response.read().decode('utf-8'))
                search_results = search_res.get("query", {}).get("search", [])
                if search_results:
                    top_title = search_results[0].get("title")
                    print(f"  -> Top search result: '{top_title}'")
                    logo_url = get_wiki_logo(top_title)
                    if logo_url:
                        print(f"RESULT: {slug}: '{logo_url}'")
                    else:
                        print(f"RESULT: {slug}: 'NOT_FOUND'")
                else:
                    print(f"RESULT: {slug}: 'NOT_FOUND'")
        except Exception as e:
            print(f"  -> Search error: {e}")
            print(f"RESULT: {slug}: 'NOT_FOUND'")
