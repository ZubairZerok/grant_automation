import urllib.request
import json
import urllib.parse
import ssl
import time

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    'User-Agent': 'BAUResearchLogoFinder/1.0 (zubair@example.com)'
}

def get_bn_wiki_logo(title):
    safe_title = urllib.parse.quote(title)
    url = f"https://bn.wikipedia.org/w/api.php?action=query&titles={safe_title}&prop=pageimages&format=json&pithumbsize=500"
    try:
        time.sleep(1.0)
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

def search_bn_wiki(query_str):
    safe_query = urllib.parse.quote(query_str)
    url = f"https://bn.wikipedia.org/w/api.php?action=query&list=search&srsearch={safe_query}&format=json"
    try:
        time.sleep(1.0)
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=5) as response:
            res = json.loads(response.read().decode('utf-8'))
            results = res.get("query", {}).get("search", [])
            if results:
                return results[0].get("title")
    except Exception as e:
        print(f"Search error for {query_str}: {e}")
    return None

targets = {
    "cvasu": "চট্টগ্রাম ভেটেরিনারি ও অ্যানিম্যাল সায়েন্সেস বিশ্ববিদ্যালয়",
    "bsmrau": "বঙ্গবন্ধু শেখ মুজিবুর রহমান কৃষি বিশ্ববিদ্যালয়",
    "barc": "বাংলাদেশ কৃষি গবেষণা কাউন্সিল",
    "bari": "বাংলাদেশ কৃষি গবেষণা ইনস্টিটিউট",
    "brri": "বাংলাদেশ ধান গবেষণা ইনস্টিটিউট",
    "bjri": "বাংলাদেশ পাট গবেষণা ইনস্টিটিউট",
    "bina": "বাংলাদেশ পরমাণু কৃষি গবেষণা ইনস্টিটিউট",
    "bsri": "বাংলাদেশ সুগারক্রপ গবেষণা ইনস্টিটিউট",
    "srdi": "মৃত্তিকা সম্পদ উন্নয়ন ইনস্টিটিউট",
    "blri": "বাংলাদেশ প্রাণিসম্পদ গবেষণা ইনস্টিটিউট",
    "bwmri": "বাংলাদেশ গম ও ভুট্টা গবেষণা ইনস্টিটিউট",
    "bfri_fish": "বাংলাদেশ মৎস্য গবেষণা ইনস্টিটিউট",
    "btri": "বাংলাদেশ চা গবেষণা ইনস্টিটিউট",
    "bfri_forest": "বাংলাদেশ বন গবেষণা ইনস্টিটিউট",
}

results_dict = {}

# We print only ASCII in stdout to avoid console encoding crash
for slug, name in targets.items():
    print(f"Checking {slug}...")
    title = search_bn_wiki(name)
    if title:
        logo_url = get_bn_wiki_logo(title)
        if logo_url:
            results_dict[slug] = logo_url
            print(f"  -> FOUND")
        else:
            print(f"  -> NO LOGO")
    else:
        print(f"  -> NOT FOUND")

# Write output as UTF-8 encoded JSON
with open("scratch/bn_wiki_logos.json", "w", encoding="utf-8") as f:
    json.dump(results_dict, f, ensure_ascii=False, indent=2)
print("Finished! Output written to scratch/bn_wiki_logos.json")
