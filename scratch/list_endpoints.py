with open("api/main.py", "r", encoding="utf-8") as f:
    for line in f:
        if "@app.get" in line or "@app.post" in line:
            print(line.strip())
