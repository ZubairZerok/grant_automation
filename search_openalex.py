import subprocess
import json
import os

queries = [
    "poverty mapping satellite",
    "energy poverty satellite",
    "explainable AI poverty mapping",
    "Bangladesh poverty satellite"
]

results = {}

for q in queries:
    print(f"Searching OpenAlex for: {q}")
    cmd = [
        "uv", "run", "scripts/openalex_cli.py", "filter", "works",
        "--search", q,
        "--sort", "cited_by_count:desc",
        "--select", "id,title,publication_year,cited_by_count",
        "--per-page", "5"
    ]
    try:
        # Note: the openalex_cli.py is inside the plugin dir.
        # Wait, the path is C:\Users\zubai\.gemini\config\plugins\science\scripts\openalex_cli.py
        # Let's use the absolute path.
        cli_path = r"C:\Users\zubai\.gemini\config\plugins\science\scripts\openalex_cli.py"
        cmd[2] = cli_path
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        try:
            data = json.loads(result.stdout)
            results[q] = data.get('results', [])
        except json.JSONDecodeError:
            print(f"Failed to parse JSON for {q}: {result.stdout[:200]}")
    except subprocess.CalledProcessError as e:
        print(f"Command failed for {q}: {e.stderr}")

with open("openalex_test.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)
