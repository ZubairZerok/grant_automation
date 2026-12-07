import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
with open('scratch/master_vet_resolved_teachers.json', 'r', encoding='utf-8') as f:
    teachers = json.load(f)

for t in teachers:
    if t['dept_code'] == 'VPHA':
        print(f"{t['raw_name']} | {t['author_name']} (ID {t['author_id']}) | {t['papers']} papers | {t['citations']} cit | h:{t['h_index']}")
