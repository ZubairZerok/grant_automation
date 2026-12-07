import urllib.request
import ssl
import re

# Read typescript file and parse logos map
with open("app/src/lib/logos.ts", "r", encoding="utf-8") as f:
    content = f.read()

# Match entries like: slug: "url"
matches = re.findall(r'(\w+):\s*["\'](http[s]?://[^"\']+)["\']', content)
logos = {m[0]: m[1] for m in matches}

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

for slug, url in logos.items():
    print(f"Checking {slug}...")
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=5) as response:
            status = response.getcode()
            content_type = response.headers.get('Content-Type', '')
            print(f"  -> SUCCESS: Status {status}, Content-Type: {content_type}")
    except Exception as e:
        print(f"  -> FAILED: {e}")
