import os
import requests

KEY_1 = os.environ.get("GEMINI_API_KEY", "")
if not KEY_1:
    print("No GEMINI_API_KEY set")
    exit(0)

url = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
headers = {"Authorization": f"Bearer {KEY_1}", "Content-Type": "application/json"}
payload = {
    "model": "gemini-1.5-flash",
    "messages": [{"role": "user", "content": "Hello"}],
    "max_tokens": 10
}

r = requests.post(url, headers=headers, json=payload)
print(f"Gemini flash: {r.status_code} {r.text}")

payload["model"] = "gemini-2.0-flash"
r2 = requests.post(url, headers=headers, json=payload)
print(f"Gemini 2.0 flash: {r2.status_code} {r2.text}")
