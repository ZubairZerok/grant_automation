import requests
import json
from engine.config import LLM_API_KEY
url = 'https://api.freemodel.dev/v1/chat/completions'
headers = {'Authorization': f'Bearer {LLM_API_KEY}', 'Content-Type': 'application/json'}
payload = {
    'model': 'gpt-5.5',
    'temperature': 0.1,
    'messages': [
        {'role': 'system', 'content': 'You are an analyst. You return ONLY valid JSON objects. Example: {\\"summary\\": \\"text\\"}'},
        {'role': 'user', 'content': 'Title: Test Paper'}
    ]
}
resp = requests.post(url, headers=headers, json=payload)
print(resp.text[:500])
