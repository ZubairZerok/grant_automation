"""
Parse faculty.html to extract all BAU teacher names, photos, emails, designations, departments.
The file is a Nuxt.js rendered page. Find the JSON payload.
"""
from bs4 import BeautifulSoup
import json, re

with open('faculty.html', 'r', encoding='utf-8', errors='ignore') as f:
    html = f.read()

soup = BeautifulSoup(html, 'html.parser')

# Strategy 1: look for erp.bau.edu.bd photo URLs - these are in teacher profile cards
photo_matches = re.findall(r'https://erp\.bau\.edu\.bd/public/photos/employee_photo/[^"\']+', html)
print(f"Photo URLs found: {len(photo_matches)}")
if photo_matches:
    print("Sample:", photo_matches[:3])

# Strategy 2: look for employee IDs like AM1006
emp_ids = re.findall(r'[A-Z]{1,5}\d{4}', html)
print(f"\nEmployee ID patterns found: {len(emp_ids)}")
if emp_ids:
    print("Sample:", emp_ids[:10])

# Strategy 3: look for email patterns with bau.edu.bd
emails = re.findall(r'[a-zA-Z0-9_.+-]+@bau\.edu\.bd', html)
print(f"\nBAU emails found: {len(emails)}")
if emails:
    print("Sample:", emails[:5])

# Strategy 4: look for __NUXT_DATA__ or similar JSON islands
nuxt_match = re.search(r'__NUXT_DATA__\s*=\s*(\[.*?\])', html, re.DOTALL)
if nuxt_match:
    print("\nFound __NUXT_DATA__!")
    print(nuxt_match.group(1)[:500])

# Strategy 5: look for application/json scripts
for script in soup.find_all('script', type='application/json'):
    print("\nFound application/json script:")
    print(script.text[:500])

# Strategy 6: look for "EMPLOYEE_NAME" pattern
emp_name_pos = html.find('EMPLOYEE_NAME')
if emp_name_pos != -1:
    print(f"\nFound EMPLOYEE_NAME at pos {emp_name_pos}")
    print(html[emp_name_pos-50:emp_name_pos+200])
