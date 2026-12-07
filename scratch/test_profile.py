import requests

url = 'https://agron.bau.edu.bd/profile/dr-md-moshiur-rahman'
headers = {'User-Agent': 'Mozilla/5.0'}
res = requests.get(url, headers=headers)
print(f"Status Code: {res.status_code}")
if 'moshiur' in res.text.lower():
    print("Name found in HTML")
if '@' in res.text:
    print("@ found in HTML")
