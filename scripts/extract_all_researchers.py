import sqlite3
import json
import glob
from collections import defaultdict
import os

print("Starting extraction of all researchers...")

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

# Get tracked institutions mapping (OpenAlex ID / ROR / Display Name -> slug)
institutions = conn.execute("SELECT slug, name, ror FROM institutions").fetchall()
tracked_institutions = {}
name_to_slug = {}

for inst in institutions:
    slug = inst['slug']
    name = inst['name'].lower()
    
    # Map by Name
    name_to_slug[name] = slug
    
    # We will try to map via raw affiliation string if direct ID mapping fails

author_inst_map = {} # author_id -> {slug -> affiliation_string}
author_primary_inst = {} # author_id -> slug (most frequent)
author_inst_counts = defaultdict(lambda: defaultdict(int))

files = glob.glob('data/raw/*_raw.json')
print(f"Found {len(files)} raw JSON files.")

for f_idx, filepath in enumerate(files):
    if f_idx % 20 == 0:
        print(f"Processing file {f_idx + 1}/{len(files)}")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            papers = json.load(f)
            
        for paper in papers:
            authorships = paper.get('authorships', [])
            for authorship in authorships:
                author = authorship.get('author')
                if not author or not author.get('id'):
                    continue
                
                aid = author['id']
                inst_slug = None
                raw_affil = ""
                
                # Check raw_affiliation_strings first (most robust text)
                raw_strings = authorship.get('raw_affiliation_strings', [])
                if raw_strings:
                    raw_affil = raw_strings[0]
                
                # Identify institution
                institutions_list = authorship.get('institutions', [])
                
                # Match OpenAlex assigned institutions to our 23 tracked ones
                for inst in institutions_list:
                    dname = (inst.get('display_name') or '').lower()
                    if dname in name_to_slug:
                        inst_slug = name_to_slug[dname]
                        break
                
                # Fallback: substring match on raw affiliation
                if not inst_slug and raw_affil:
                    lower_affil = raw_affil.lower()
                    for name, slug in name_to_slug.items():
                        if name in lower_affil:
                            inst_slug = slug
                            break
                            
                if inst_slug:
                    if aid not in author_inst_map:
                        author_inst_map[aid] = {}
                    
                    if inst_slug not in author_inst_map[aid]:
                        author_inst_map[aid][inst_slug] = raw_affil
                    elif raw_affil and not author_inst_map[aid][inst_slug]:
                        # Prefer non-empty raw_affil
                        author_inst_map[aid][inst_slug] = raw_affil
                        
                    author_inst_counts[aid][inst_slug] += 1
    except Exception as e:
        print(f"Error processing {filepath}: {e}")

# Determine primary institution for each author
for aid, counts in author_inst_counts.items():
    primary_slug = max(counts.items(), key=lambda x: x[1])[0]
    author_primary_inst[aid] = primary_slug

print(f"Found mappings for {len(author_inst_map)} authors.")

print("Inserting mappings into database...")
conn.execute("BEGIN TRANSACTION")

# Clear existing to prevent duplicate conflicts if run twice
conn.execute("DELETE FROM author_institutions")

inserted = 0
for aid, mappings in author_inst_map.items():
    primary_slug = author_primary_inst[aid]
    for slug, raw_affil in mappings.items():
        is_primary = 1 if slug == primary_slug else 0
        conn.execute(
            "INSERT INTO author_institutions (author_id, institution_slug, raw_affiliation_string, is_primary) VALUES (?, ?, ?, ?)",
            (aid, slug, raw_affil, is_primary)
        )
        inserted += 1

print(f"Inserted {inserted} author-institution mapping rows.")

# Update scholar_profiles with their true primary affiliation name
print("Updating scholar_profiles...")
updates = 0
for aid, primary_slug in author_primary_inst.items():
    # Get the display name of the primary institution
    inst_name = conn.execute("SELECT name FROM institutions WHERE slug=?", (primary_slug,)).fetchone()[0]
    conn.execute("UPDATE scholar_profiles SET affiliation=? WHERE author_id=?", (inst_name, aid))
    updates += 1

print(f"Updated {updates} scholar profiles with true affiliation.")

conn.execute("COMMIT")
conn.close()

print("Extraction complete!")
