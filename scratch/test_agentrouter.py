import requests

key = "sk-mqmSMWimXbS3oyaVBqws6kM69lEsUR298A2ZvgqjGDuLsFpe"

urls = [
    "https://co.agentrouter.org/v1",
    "https://agentrouter.org/v1",
    "https://api.agentrouter.org/v1"
]

for url in urls:
    try:
        r = requests.get(f"{url}/models", headers={"Authorization": f"Bearer {key}"}, timeout=10)
        print(f"{url}/models -> Status: {r.status_code}")
        if r.status_code == 200:
            models = r.json()
            model_ids = [m.get("id") for m in models.get("data", [])]
            print(f"  Success! Found {len(model_ids)} models. Sample: {model_ids[:10]}")
            break
        else:
            print(f"  Response: {r.text[:200]}")
    except Exception as e:
        print(f"{url} -> Error: {e}")
