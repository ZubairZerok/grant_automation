import json
from collections import Counter

with open(r'D:\bau-research-engine\artifacts\bau_faculty_profiles.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total entries: {len(data)}")

dept_counts = Counter()
aers_teachers = {}

for teacher in data:
    dept = teacher.get('department', 'Unknown')
    name = teacher.get('employee_name', teacher.get('name', 'Unknown'))
    
    dept_counts[dept] += 1
    
    # Check if AERS faculty
    if 'agricultural economics' in dept.lower() or 'agribusiness' in dept.lower() or 'rural sociology' in dept.lower() or 'agricultural finance' in dept.lower() or 'agricultural and applied statistics' in dept.lower():
        if dept not in aers_teachers:
            aers_teachers[dept] = []
        aers_teachers[dept].append(name)

print("\n--- Departments ---")
for dept, count in dept_counts.most_common():
    print(f"{dept}: {count}")

print("\n--- AERS Teachers by Dept ---")
for dept, teachers in aers_teachers.items():
    print(f"\n{dept} ({len(teachers)}):")
    for t in sorted(teachers):
        print(f"  - {t}")
