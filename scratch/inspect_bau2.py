"""
The rendered HTML files are only from the AM department (12 teachers).
The full faculty.html is a Nuxt SPA shell that loads data dynamically - no teacher data embedded.

STRATEGY:
1. We already have teachers_data.json with 12 AM dept teachers (rich data: photo, email, ORCID, Google Scholar)
2. We have bau_faculty table with 176 faculty from a prior scraping (name, designation, dept, researchgate URL)
3. We have 443 authors tagged as is_bau_faculty=1 in authors table
4. The DB has 6374 authors linked to BAU papers

The BEST approach is:
1. Upgrade schema: add photo_url, email, orcid_id, google_scholar_url, employee_id, designation, department to bau_faculty
2. Import teachers_data.json properly into bau_faculty (this has the richest data)
3. Match bau_faculty entries to authors table using fuzzy name matching
4. Upgrade scholar_profiles to include photo_url, designation, department, email, orcid_id
5. Update the API to expose all this data
6. Fix the frontend to show BAU faculty prominently with photos

Let's first check what columns bau_faculty actually has and the 176 records quality.
"""
import sqlite3

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# All columns in bau_faculty
cur.execute("PRAGMA table_info(bau_faculty)")
print("bau_faculty columns:")
for row in cur.fetchall():
    print(f"  {row[1]} ({row[2]})")

# Count total 
print(f"\nTotal bau_faculty: {cur.execute('SELECT COUNT(*) FROM bau_faculty').fetchone()[0]}")

# Sample 10
print("\nSample 10 records:")
cur.execute("SELECT * FROM bau_faculty LIMIT 10")
for row in cur.fetchall():
    print(dict(row))

# How many have non-null emails (actually storing researchgate url in email field)
cur.execute("SELECT COUNT(*) FROM bau_faculty WHERE email IS NOT NULL AND email != ''")
print(f"\nbau_faculty with email/link: {cur.fetchone()[0]}")

# Authors tagged as BAU faculty with their scholar_stats
print("\nBAU faculty authors with papers:")
cur.execute("""
    SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index
    FROM authors a
    JOIN scholar_stats ss ON a.id = ss.author_id
    WHERE a.is_bau_faculty = 1
    ORDER BY ss.total_papers DESC
    LIMIT 20
""")
for row in cur.fetchall():
    print(dict(row))

conn.close()
