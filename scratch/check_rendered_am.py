"""
The faculty.html seems to be an incomplete rendered page that's loading data dynamically.
The teachers_data.json has 12 teachers from the AM dept.
Let's instead use the ERP API directly to extract teacher data.

Actually, the key insight is:
- teachers_data.json: 12 teachers from AM dept with rich data (photo, email, ORCID, Google Scholar, etc.)
- bau_faculty table: 176 faculty from prior scraping with department info but no photo/email/ORCID
- authors table: 443 authors tagged as bau_faculty

Let's check what the rendered_am.html has - it's 280KB which likely has teacher data.
"""
from bs4 import BeautifulSoup
import json, re

with open('rendered_am.html', 'r', encoding='utf-8', errors='ignore') as f:
    html = f.read()

print(f"rendered_am.html size: {len(html)} bytes")

# Look for teacher data
photo_matches = re.findall(r'https://erp\.bau\.edu\.bd/public/photos/employee_photo/[^"\'<> ]+', html)
print(f"Photo URLs found: {len(photo_matches)}")
if photo_matches:
    print("Sample:", photo_matches[:3])

email_matches = re.findall(r'[a-zA-Z0-9_.+-]+@bau\.edu\.bd', html)
print(f"BAU emails found: {len(email_matches)}")
if email_matches:
    print("Sample:", email_matches[:5])

emp_name_pos = html.find('EMPLOYEE_NAME')
if emp_name_pos != -1:
    print(f"\nFound EMPLOYEE_NAME at pos {emp_name_pos}")
    print(repr(html[emp_name_pos-100:emp_name_pos+500]))

# Check for scholar.google.com links
scholar_links = re.findall(r'https://scholar\.google\.com/citations\?[^"\'<> ]+', html)
print(f"\nGoogle Scholar links: {len(scholar_links)}")

# Check for orcid
orcid_links = re.findall(r'https://orcid\.org/\d{4}-\d{4}-\d{4}-\d{4}', html)
print(f"ORCID links: {len(orcid_links)}")
