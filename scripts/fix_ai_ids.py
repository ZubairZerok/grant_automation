import sqlite3
import json
import glob
from collections import defaultdict

conn = sqlite3.connect('database/bau_research.db')

# 1. Build a mapping from OpenAlex Author ID -> Author Name
print("Scanning raw JSON for OpenAlex ID -> Name mapping...")
files = glob.glob('data/raw/*_raw.json')
openalex_to_name = {}
for filepath in files:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            papers = json.load(f)
            for paper in papers:
                for authorship in paper.get('authorships', []):
                    author = authorship.get('author')
                    if author and author.get('id') and author.get('display_name'):
                        openalex_to_name[author['id']] = author['display_name']
    except Exception as e:
        pass

print(f"Found {len(openalex_to_name)} distinct OpenAlex IDs.")

# 2. Build a mapping from Author Name -> Integer DB ID
print("Fetching authors from DB...")
authors = conn.execute("SELECT id, name FROM authors").fetchall()
name_to_db_id = {}
for r in authors:
    # Use lowercase name to increase matching
    name_to_db_id[r[1].lower()] = r[0]

print(f"Found {len(name_to_db_id)} distinct Author names in DB.")

# 3. Read current author_institutions (which have OpenAlex IDs)
ai_rows = conn.execute("SELECT author_id, institution_slug, raw_affiliation_string, is_primary FROM author_institutions").fetchall()

# 4. Map and Replace
new_ai_rows = []
mapped_count = 0
unmapped_count = 0

for row in ai_rows:
    openalex_id, slug, raw_affil, is_primary = row
    if openalex_id not in openalex_to_name:
        unmapped_count += 1
        continue
    
    author_name = openalex_to_name[openalex_id]
    author_name_lower = author_name.lower()
    
    if author_name_lower in name_to_db_id:
        db_id = name_to_db_id[author_name_lower]
        new_ai_rows.append((db_id, slug, raw_affil, is_primary))
        mapped_count += 1
    else:
        unmapped_count += 1

print(f"Mapped {mapped_count} successfully, failed to map {unmapped_count}.")

# 5. Overwrite author_institutions table
print("Updating author_institutions table...")
conn.execute("BEGIN TRANSACTION")
conn.execute("DELETE FROM author_institutions")

inserted = 0
for r in new_ai_rows:
    try:
        conn.execute("INSERT OR IGNORE INTO author_institutions (author_id, institution_slug, raw_affiliation_string, is_primary) VALUES (?, ?, ?, ?)", r)
        inserted += 1
    except:
        pass

print(f"Inserted {inserted} valid integer-ID rows.")
conn.execute("COMMIT")
conn.close()

