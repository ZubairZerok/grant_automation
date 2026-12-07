import sys
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.gemini_client import GeminiClient

def test_api_key(api_key):
    print("\n=== TESTING GEMINI KEY ===")
    client = GeminiClient(api_key=api_key)
    
    system_prompt = "You are a Research analyst. Extract findings in JSON."
    user_prompt = "Please analyze this fake paper abstract: We studied the effects of temperature on fish breeding in Bangladesh. We found a 20% decrease in yield when water temperature rose by 2 degrees Celsius."
    
    try:
        response = client.analyze(system_prompt, user_prompt)
        print("API Key is WORKING. Received successful response.")
        print(f"Sample response snippet (first 150 chars):\n{response[:150]}...")
    except Exception as e:
        print(f"API Key TEST FAILED.")
        print(f"Error: {e}")

if __name__ == "__main__":
    import os
    test_api_key(os.environ.get("GEMINI_API_KEY", ""))
