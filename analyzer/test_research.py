import os
from google import genai

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY environment variable is required")

client = genai.Client(api_key=api_key)

research_text = """
Fish preservation is important.
This study examines drying methods.
The results show solar drying reduces spoilage.
"""

prompt = f"""
Analyze this research.

Research:
{research_text}

Return:
- Summary
- Business Ideas
- SaaS Ideas
"""

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt
)

print(response.text)