import urllib.request
import re
import os

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

for url in [
    'https://www.fontsfree.net/volte-bangla-medium-font-download.html',
    'https://www.fontsfree.net/volte-bangla-regular-font-download.html'
]:
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=5) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
            m = re.findall(r'href=[\'"]([^\'"]+\.ttf)[\'"]', html)
            print(url, 'matches:', m)
    except Exception as e:
        print(url, 'error:', e)
