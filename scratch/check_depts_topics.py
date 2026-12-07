import sqlite3
import json

db_path = "database/bau_research.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Check distinct departments in bau_faculty
all_depts = [row[0] for row in c.execute("SELECT DISTINCT department FROM bau_faculty").fetchall()]
print("All distinct departments in bau_faculty:")
for d in sorted(all_depts):
    print(" - ", d)

# Check topics table
print("\n--- Topics sample ---")
topics = c.execute("SELECT slug, name, group_code, expected_count FROM topics LIMIT 30").fetchall()
for t in topics:
    print(t)

# Check all topic names/slugs
all_topics = c.execute("SELECT slug, name, group_code FROM topics").fetchall()
print(f"\nTotal topics: {len(all_topics)}")
vet_keywords = ["veterin", "animal", "poultry", "cattle", "bovine", "avian", "zoonot", "pathogen", "vaccin", "parasit", "antibiotic", "antimicrobial", "ruminant", "goat", "sheep", "livestock", "mastitis", "rabies", "brucell", "salmonell", "foot-and-mouth", "fmd", "anatomy", "histology", "pharmacology", "physiology", "surgery", "obstetrics", "protozoa", "nematode", "fasciola", "tick", "vector"]

matching_topics = []
for slug, name, grp in all_topics:
    name_lower = (name + " " + slug).lower()
    if any(k in name_lower for k in vet_keywords):
        matching_topics.append((slug, name, grp))

print(f"\nFound {len(matching_topics)} matching topics to vet keywords:")
for mt in matching_topics:
    print(mt)

conn.close()
