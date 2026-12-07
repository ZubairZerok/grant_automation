import logging
import os
import sys
from pathlib import Path

# Load dotenv to load GEMINI_API_KEY from .env
from dotenv import load_dotenv
load_dotenv()

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.gemini_client import GeminiClient

logging.basicConfig(level=logging.INFO)

def test():
    print("Initializing GeminiClient...")
    print("API Key loaded (first 8 chars):", os.environ.get("GEMINI_API_KEY", "")[:8])
    client = GeminiClient()
    print("Is native Gemini?", client.is_native_gemini)
    print("Using model:", client.model)
    
    prompt = "Return a JSON object with a single key 'status' and value 'ok'. Nothing else."
    print("Sending request to Gemini...")
    try:
        response = client.analyze(prompt)
        print("Response received successfully:")
        print(response)
    except Exception as e:
        print("Error encountered:")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test()
