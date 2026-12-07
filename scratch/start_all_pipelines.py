import subprocess
import time
import sys
import os

ROOT = os.path.abspath('.')

# Pipeline 1: Legacy topic-based analysis
p1 = subprocess.Popen([sys.executable, "run_engine.py"], cwd=ROOT)
print(f"Pipeline 1 started (run_engine.py) PID: {p1.pid}")

api_key = os.environ.get("GEMINI_API_KEY", "")
p2 = subprocess.Popen([
    sys.executable, "run_all_institutes_analysis.py", 
    "--api-key", api_key,
    "--concurrency", "50"
], cwd=ROOT)
print(f"Pipeline 2 started (run_all_institutes_analysis.py) PID: {p2.pid}")

# Pipeline 3: The concurrent partial resume script we created earlier
p3 = subprocess.Popen([sys.executable, "scratch/resume_processes.py"], cwd=ROOT)
print(f"Pipeline 3 started (resume_processes.py) PID: {p3.pid}")

# Wait for them
p1.wait()
p2.wait()
p3.wait()
