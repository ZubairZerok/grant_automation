import sqlite3
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Check top papers in livestock topics
livestock_topics = [
    'animal_nutrition', 'livestock_mgmt', 'livestock_poultry', 'livestock_genetics',
    'meat_quality', 'repro_physiology', 'livestock_stress', 'livestock_farming',
    'animal_welfare', 'milk_quality_and_mastitis_in_d', 'animal_disease_management_and',
    'animal_virus_infections_studie', 'animal_health_and_immunology',
    'veterinary_pharmacology_and_an', 'comparative_animal_anatomy_stu',
    'veterinary_medicine_and_surger'
]

papers_summary = {}
for top in livestock_topics:
    rows = c.execute("""
        SELECT id, title, year, citations, bangladesh_context, research_to_product_pathway
        FROM papers
        WHERE topic_slug = ?
        ORDER BY citations DESC
        LIMIT 3
    """, (top,)).fetchall()
    papers_summary[top] = [dict(r) for r in rows]

# Check faculty experts in livestock / veterinary
faculty_list = c.execute("""
    SELECT name, designation, department, faculty, research_interests
    FROM bau_faculty
    WHERE faculty LIKE '%Animal Husbandry%' OR faculty LIKE '%Veterinary%'
    LIMIT 20
""").fetchall()

print(f"Top livestock topics processed. Sample faculty count: {len(faculty_list)}")

with open("scratch/livestock_summary_data.json", "w", encoding="utf-8") as f:
    json.dump({
        "topics_papers": papers_summary,
        "faculty": [dict(f) for f in faculty_list]
    }, f, indent=2, ensure_ascii=False)

print("Saved summary data to scratch/livestock_summary_data.json")
