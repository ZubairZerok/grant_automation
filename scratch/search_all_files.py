import os

def search_files(directory):
    for root, dirs, files in os.walk(directory):
        if ".venv" in root or "node_modules" in root or ".git" in root or ".claude" in root:
            continue
        for file in files:
            if file.endswith((".py", ".ts", ".tsx", ".js", ".jsx")):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                    if "/api/scholars" in content or '"/scholars"' in content or "'/scholars'" in content:
                        print(f"Found in {path}")
                except Exception:
                    pass

search_files(".")
