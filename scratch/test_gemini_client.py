import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.gemini_client import GeminiClient

client = GeminiClient()
print("API Key:", client.api_key)
print("Base URL:", client.base_url)
print("Model:", client.model)
res = client.analyze("You are a helpful assistant.", "What is 2+2?")
print("Response:", res)
