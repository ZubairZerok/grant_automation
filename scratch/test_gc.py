import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.gemini_client import GeminiClient
c = GeminiClient()
print("Provider:", c.provider)
print("Model:", c.model)
res = c.analyze("Return JSON: {\"status\": \"ok\", \"agent\": \"active\"}")
print("Result:", res)
