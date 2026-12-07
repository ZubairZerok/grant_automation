import requests
import json

api_key = "fe_oa_96cf110d3c4e69c9aaada9306b49582fde5354af489d513d"
url = "https://api.freemodel.dev/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}
payload = {
    "model": "gpt-5.4",
    "messages": [
        {"role": "user", "content": "Say hello!"}
    ],
    "temperature": 0.1
}

print("Testing Freemodel.dev API key...")
try:
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    print(f"Status Code: {resp.status_code}")
    print(f"Response: {resp.text}")
except Exception as e:
    print(f"ERROR: {e}")
