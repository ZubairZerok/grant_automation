import json
import requests
import sys
from pathlib import Path

ROOT = Path("d:/bau-research-engine")
sys.path.insert(0, str(ROOT))

from engine.prompt_builder import build_prompt
from engine.parser import parse_response

# Load a sample paper from database
import sqlite3
conn = sqlite3.connect(ROOT / "database/bau_research.db")
sample = conn.execute("SELECT id, title, year, journal FROM papers WHERE findings IS NULL OR findings = '[]' LIMIT 1").fetchone()
conn.close()

paper = {
    "id": sample[0],
    "title": sample[1],
    "year": sample[2],
    "journal": sample[3],
    "abstract": "This study evaluates sustainable agricultural intensification and soil organic matter in coastal Bangladesh.",
    "keywords": ["agriculture", "soil", "Bangladesh"],
    "authors": ["Rahman M.", "Islam S."]
}

print("Testing with paper:", paper["title"])

system_prompt, user_prompt = build_prompt(paper)

key = "sk-mqmSMWimXbS3oyaVBqws6kM69lEsUR298A2ZvgqjGDuLsFpe"
headers = {
    "Authorization": f"Bearer {key}",
    "Originator": "codex_cli_rs",
    "User-Agent": "codex_cli_rs/0.101.0 (Mac OS 26.0.1; arm64) Apple_Terminal/464",
    "Version": "0.101.0",
    "Content-Type": "application/json"
}

payload = {
    "model": "deepseek-v4-flash",
    "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ],
    "temperature": 0.1,
    "response_format": {"type": "json_object"}
}

res = requests.post("https://agentrouter.org/v1/chat/completions", headers=headers, json=payload, timeout=30)
print("AgentRouter Status:", res.status_code)
if res.status_code == 200:
    content = res.json()["choices"][0]["message"]["content"]
    print("Content preview:", content[:200])
    parsed = parse_response(content)
    print("Successfully parsed response! Keys:", list(parsed.keys()))
    print("Commercialization opps count:", len(parsed.get("commercialization_opportunities", [])))
else:
    print("Error:", res.text)
