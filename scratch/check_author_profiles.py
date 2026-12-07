import sqlite3

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

sp_cnt = c.execute("SELECT count(*) FROM scholar_profiles WHERE department IS NOT NULL").fetchone()[0]
print("scholar_profiles with department:", sp_cnt)

sample_sp = c.execute("SELECT author_id, designation, department, email FROM scholar_profiles WHERE department IS NOT NULL LIMIT 10").fetchall()
print("Sample scholar_profiles with dept:")
for s in sample_sp:
    print(s)

# Check author_institutions
ai_cnt = c.execute("""
    SELECT count(DISTINCT author_id) FROM author_institutions 
    WHERE raw_affiliation LIKE '%veterin%' OR raw_affiliation LIKE '%microbiology%' 
       OR raw_affiliation LIKE '%parasitology%' OR raw_affiliation LIKE '%pathology%'
       OR raw_affiliation LIKE '%anatomy%' OR raw_affiliation LIKE '%physiology%'
       OR raw_affiliation LIKE '%pharmacology%' OR raw_affiliation LIKE '%surgery%'
""").fetchone()[0]
print("author_institutions with Vet dept:", ai_cnt)

conn.close()
