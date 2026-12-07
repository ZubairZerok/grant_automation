"""
Extract teachers from the faculty.html (Nuxt.js rendered page from am.bau.edu.bd/pages/faculty)
The data is in application/json script tag as a Nuxt payload array.
"""
from bs4 import BeautifulSoup
import json, re

with open('faculty.html', 'r', encoding='utf-8', errors='ignore') as f:
    html = f.read()

soup = BeautifulSoup(html, 'html.parser')

# Parse the Nuxt JSON data
for script in soup.find_all('script', type='application/json'):
    data_str = script.text
    try:
        data = json.loads(data_str)
        # Flatten and look for teacher-like objects
        def find_teachers(obj, depth=0):
            if depth > 15:
                return []
            results = []
            if isinstance(obj, dict):
                # Does it look like a teacher?
                if any(k in obj for k in ['EMPLOYEE_NAME', 'employee_name', 'EMPLOYEE_ID', 'DESIGNATION', 'EMAIL']):
                    results.append(obj)
                else:
                    for v in obj.values():
                        results.extend(find_teachers(v, depth+1))
            elif isinstance(obj, list):
                for item in obj:
                    results.extend(find_teachers(item, depth+1))
            return results
        
        teachers = find_teachers(data)
        if teachers:
            print(f"Found {len(teachers)} teacher records!")
            print("Sample:", json.dumps(teachers[0], indent=2))
            break
        
        # Also look for string containing erp.bau.edu.bd in the data
        data_str_full = str(data)
        if 'erp.bau.edu.bd' in data_str_full or 'EMPLOYEE_NAME' in data_str_full:
            print("Found erp.bau or EMPLOYEE_NAME in data!")
            # Find the region
            idx = data_str_full.find('erp.bau.edu.bd')
            if idx != -1:
                print(data_str_full[max(0, idx-100):idx+200])
            idx2 = data_str_full.find('EMPLOYEE_NAME')
            if idx2 != -1:
                print(data_str_full[max(0, idx2-100):idx2+200])
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        continue

# Last resort: look for any teacher name patterns in the HTML text
print("\n--- Looking for Professor/Associate patterns in text ---")
text = soup.get_text()
lines = [l.strip() for l in text.split('\n') if l.strip()]

# Find lines that look like designations
desig_keywords = ['Professor', 'Lecturer', 'Associate Professor', 'Assistant Professor']
teacher_sections = []
for i, line in enumerate(lines):
    if any(d in line for d in desig_keywords):
        # Grab surrounding context
        ctx = lines[max(0,i-3):i+4]
        teacher_sections.append(ctx)

print(f"Found {len(teacher_sections)} potential teacher sections")
for ctx in teacher_sections[:5]:
    print("---")
    for l in ctx:
        print(f"  {repr(l)}")
