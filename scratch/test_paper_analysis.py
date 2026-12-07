import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import json
from engine.gemini_client import GeminiClient
from engine.prompt_builder import build_prompt

with open(ROOT / "data" / "processed" / "advances_in_cucurbitaceae_rese_processed.json", "r", encoding="utf-8") as f:
    papers = json.load(f)

paper = papers[0]
print(f"Paper: {paper['title']}")

system_prompt, user_prompt = build_prompt(paper)
client = GeminiClient()

print("Sending request...")
res = client.analyze(system_prompt, user_prompt)
print("Raw Response:", repr(res))
