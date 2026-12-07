import requests
import json

url = "http://127.0.0.1:8000/api/lit-review/generate"
payload = {"query": "artificial intelligence in agriculture", "limit": 2}
headers = {"Content-Type": "application/json"}

print("Starting request...")
with requests.post(url, json=payload, headers=headers, stream=True) as r:
    for line in r.iter_lines():
        if line:
            print(line.decode('utf-8'))
