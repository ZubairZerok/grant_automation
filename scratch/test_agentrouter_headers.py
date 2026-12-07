import requests

key = "sk-mqmSMWimXbS3oyaVBqws6kM69lEsUR298A2ZvgqjGDuLsFpe"

headers = {
    "Authorization": f"Bearer {key}",
    "Originator": "codex_cli_rs",
    "User-Agent": "codex_cli_rs/0.101.0 (Mac OS 26.0.1; arm64) Apple_Terminal/464",
    "Version": "0.101.0"
}

url = "https://agentrouter.org/v1/models"
try:
    r = requests.get(url, headers=headers, timeout=10)
    print("Status:", r.status_code)
    print("Response:", r.text[:500])
except Exception as e:
    print("Error:", e)
