import glob, json, os

raw_files = glob.glob('data/raw/**/*.json', recursive=True)
raw_counts = {}
for f in raw_files:
    if not os.path.isfile(f): continue
    try:
        d = json.load(open(f, encoding='utf-8'))
        name = os.path.basename(f)
        key = name.replace('_raw.json', '').replace('.json', '')
        raw_counts[key] = len(d) if isinstance(d, list) else len(d.get('results', []))
    except Exception:
        pass

proc_files = glob.glob('data/processed/**/*.json', recursive=True)
proc_counts = {}
for f in proc_files:
    if not os.path.isfile(f): continue
    try:
        d = json.load(open(f, encoding='utf-8'))
        name = os.path.basename(f)
        key = name.replace('_processed.json', '').replace('.json', '')
        proc_counts[key] = len(d) if isinstance(d, list) else len(d.get('results', []))
    except Exception:
        pass

intel_files = glob.glob('data/intelligence/**/*.json', recursive=True)
intel_counts = {}
for f in intel_files:
    if not os.path.isfile(f): continue
    try:
        d = json.load(open(f, encoding='utf-8'))
        name = os.path.basename(f)
        key = name.replace('_intelligence.json', '').replace('.json', '')
        intel_counts[key] = len(d) if isinstance(d, list) else 0
    except Exception:
        pass

keys = set(raw_counts.keys()).union(proc_counts.keys()).union(intel_counts.keys())
keys = {k for k in keys if 'log' not in k}

diff = [(k, raw_counts.get(k, 0), proc_counts.get(k, 0), intel_counts.get(k, 0)) for k in keys]
diff.sort(key=lambda x: x[1]-x[3], reverse=True)

print(f"{'Topic':<35} | {'Raw':<5} | {'Proc':<5} | {'Intel':<5} | {'Diff':<5}")
print('-' * 65)
for d in diff:
    if d[1] - d[3] > 0:
        print(f"{d[0]:<35} | {d[1]:<5} | {d[2]:<5} | {d[3]:<5} | {d[1]-d[3]:<5}")
