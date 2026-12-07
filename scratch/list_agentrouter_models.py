import requests

key = "sk-mqmSMWimXbS3oyaVBqws6kM69lEsUR298A2ZvgqjGDuLsFpe"
headers = {
    "Authorization": f"Bearer {key}",
    "Originator": "codex_cli_rs",
    "User-Agent": "codex_cli_rs/0.101.0 (Mac OS 26.0.1; arm64) Apple_Terminal/464",
    "Version": "0.101.0",
    "Content-Type": "application/json"
}

r = requests.get("https://agentrouter.org/v1/models", headers=headers)
models = [m["id"] for m in r.json()["data"]]
print("All available models:")
for m in sorted(models):
    print(" -", m)

# Test a chat completion
payload = {
    "model": "deepseek-v4-flash" if "deepseek-v4-flash" in models else models[0],
    "messages": [
        {"role": "user", "content": "Return JSON: {\"status\": \"ok\", \"hello\": \"world\"}"}
    ],
    "temperature": 0.1
}

res = requests.post("https://agentrouter.org/v1/chat/completions", headers=headers, json=payload, timeout=20)
print("\nChat completion test status:", res.status_code)
print("Chat completion response:", res.text[:300])
