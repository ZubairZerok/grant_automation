import json
import os
import sys

sys.path.insert(0, os.path.abspath('.'))
from engine.institutions import INSTITUTIONS

PROCESSED_DIR = 'data/processed/institutes'
INTELLIGENCE_DIR = 'data/intelligence/institutes'

for inst in INSTITUTIONS:
    if inst['slug'] == 'bau': continue
    p = os.path.join(PROCESSED_DIR, f"{inst['slug']}_processed.json")
    l = os.path.join(INTELLIGENCE_DIR, f"{inst['slug']}_intelligence_log.json")
    exp = 0; an = 0
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8') as f: exp = len(json.load(f))
    if os.path.exists(l):
        with open(l, 'r', encoding='utf-8') as f: an = len(json.load(f).get('processed_ids', []))
    if exp > 0 and 0 < an < exp:
        print(f"Partial: {inst['slug']} ({an}/{exp})")
    elif exp > 0 and an == 0:
        print(f"Not started: {inst['slug']} ({an}/{exp})")
