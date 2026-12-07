import os

KEY_1 = os.environ.get("GEMINI_API_KEY", "")
KEY_2 = os.environ.get("LLM_API_KEY", "")

PARTIAL = ["pstu", "exim_bank_agri", "barc"]
UNSTARTED = ["bari", "brri", "bjri", "bina", "bwmri", "bsri", "srdi", "blri", "bfri_fish", "btri", "bfri_forest"]

def run_process(slug, key):
    cmd = [
        sys.executable, "run_parallel_analysis.py",
        "--slug", slug,
        "--concurrency", "25",
        "--api-key", key
    ]
    print(f"Starting {slug}...")
    return subprocess.Popen(cmd)

procs = []

# KEY_1 (Key A) runs pstu and exim_bank_agri
procs.append(("pstu", run_process("pstu", KEY_1)))
procs.append(("exim_bank_agri", run_process("exim_bank_agri", KEY_1)))

# KEY_2 (Key B) runs barc and bari
procs.append(("barc", run_process("barc", KEY_2)))
procs.append(("bari", run_process("bari", KEY_2)))

print("Processes started:")
for slug, p in procs:
    print(f"- {slug} (PID: {p.pid})")

# Wait for them
for slug, p in procs:
    p.wait()
    print(f"Finished {slug}")
