import requests
import re
import json

res = requests.get('https://agron.bau.edu.bd/pages/faculty')
match = re.search(r'<script\s+id="__NUXT__"\s+type="application/json">\s*(\{.*?\})\s*</script>', res.text, re.DOTALL)
if match:
    data = json.loads(match.group(1))
    print('Found NUXT data!')
    # Just print a snippet of the JSON to see if emails are there
    json_str = json.dumps(data)
    if 'moshiur' in json_str.lower():
        idx = json_str.lower().find('moshiur')
        print(json_str[max(0, idx-100) : idx+500])
else:
    print('NUXT data not found')
