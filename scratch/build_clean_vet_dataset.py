import sqlite3
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
db_path = "database/bau_research.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Exact mapping dict: raw_name -> author_id
exact_mapping = {
    # Anatomy and Histology (13)
    "Dr. Abdul Awal": 6586,
    "Dr. Shonkor Kumar Das": 7087,
    "Dr. Mohammad Rafiqul Islam": 7034,
    "Dr. Mohammad Rabiul Karim": 6997,
    "Dr. Ziaul Haque": 7122,
    "Prof. Dr. Nasrin Sultana": 7352,
    "Dr. Morsheda Nasrin": 7592,
    "Dr. Marya Afrin": 14214,
    "Dr. Ummay Ayman": 7586,
    "Dr. Imam Hasan": 10582,
    "Mr. Md. Rafiqul Islam": 10839,
    "Ms. Latifa Akter": 15148,
    "Mr. MD. ALAMGIR KOBIR": 26038,

    # Microbiology and Hygiene (21)
    "Dr. Md.Bahanur Rahman": 7033,
    "Dr. Md. Shahidur Rahman Khan": 8493,
    "Dr. Md. Alimul Islam": 6886,
    "Dr. Sukumar Saha": 6559,
    "Dr. Md Tanvir Rahman": 3286,
    "Dr. Md. Ariful Islam": 4323,
    "Dr. Mst. Minara Khatun": 345,
    "Dr. S. M. Lutful Kabir": 6728,
    "Dr. Marzia Rahman": 6847,
    "Dr. KHM Nazmul Hussain Nazir": 6632,
    "Dr. Muhammad Tofazzal Hossain": 6770,
    "Dr. Mohammad Ferdousur Rahman Khan": 6844,
    "Dr. Mahbubul Pratik Siddique": 6086,
    "Dr. Md. Shafiqul Islam": 1671,
    "Dr. Jayedul Hassan": 8585,
    "Dr. Md. Golzar Hossain": 8877,
    "Dr. Saifur Rahman": 218,
    "Mrs. Amrita Pondit": 9343,
    "Mr. Mohammad Arif": 8963,
    "Mrs. Sadia Afrin Punom": 8966,
    "Mrs. Zobayda Farzana Haque": 8838,

    # Physiology (8)
    "Dr. MD. Kamrul Islam": 7167,
    "Dr. Mohammad Eliusur Rahman Bhuiyan": 8648,
    "Dr. Mohammad Alam Miah": 7323,
    "Prof. Dr. Sharmin Akter": 258,
    "Dr. Md. Iqramul Haque": 7119,
    "Mr. Khaled Mahmud Sujan": 6976,
    "Mr. Mahabub Alam": 16042,
    "Mr. Md. Eftakhar Jahan Bhuiyan": 14216,

    # Pharmacology (8)
    "Dr. Kazi Rafiqul Islam": 3933,
    "Dr. Md. Mahmudul Hasan Sikder": 7571,
    "Dr. Md. Shafiqul Islam": 1671,
    "Dr. Md. Zahorul Islam": 2383,
    "Dr. Fatema Akter": 7165,
    "Dr. Jannatul Ferdous": 5467,
    "Dr. Sabbya Sachi": 8992,
    "Ms. Popy Khatun": 36826,

    # Parasitology (14)
    "Dr. MD Hasanuzzaman TALUKDER": 7027,
    "Dr. Md. Abdul Alim": 7028,
    "Dr. Mohammad Zahangir Alam": 6614,
    "Dr. Md. Shahiduzzaman": 9489,
    "Dr. Thahsin Farjana": 25697,
    "Dr. Anisuzzaman -": 416,
    "Dr. Md. Abdullah Al Mamun": 8876,
    "Dr. Shirin Akter": 10396,
    "Dr. Sharmin Aqter Rony": 7351,
    "Dr. Babul Chandra Roy": 2228,
    "Dr. Anita Rani Dey": 6458,
    "Dr. Sharmin Shahid Labony": 25695,
    "Mr. Md. Shahadat Hossain": 8835,
    "Dr. Nusrat Nowrin Shohana": 15144,

    # Pathology (11)
    "Dr. Md. Mokbul Hossain": 5099,
    "Dr. Emdadul Haque Chowdhury": 6576,
    "Dr. Rokshana Parvin": 5117,
    "Dr. Jahan Ara Begum": 267,
    "Dr. Munmun Pervin": 10591,
    "Dr. Md. Abu Hadi Noor Ali Khan": 5,
    "Dr. Tahmina Ruba": 6753,
    "Mrs. Tanjin Tamanna Mumu": 8422,
    "Dr. Congriev Kumar Kabiraj": 6570,
    "Dr. Nazneen Sultana": 4626,
    "Dr. Ismail Hossain": 10198,

    # Medicine (13)
    "Dr. Md. Siddiqur Rahman": 6848,
    "Dr. Md. Mahbub Alam": 7575,
    "Dr. A K M Anisur Rahman": 3934,
    "Dr. Md. Taohidul Islam": 567,
    "Dr. Md. Amimul Ehsan": 7577,
    "Dr. M. Ariful Islam": 4323,
    "Dr. Md. Aminul Islam": 3288,
    "Dr. Azimun Nahar": 44422,
    "Dr. Roma Rani Sarker": 8457,
    "Dr. Mst. Sonia Parvin": 6662,
    "Dr. Farzana Yeasmin": 7709,
    "Dr. Chandra Shaker Chouhan": 8878,
    "Dr. Sayra Tasnin Sharmy": 9366,

    # Surgery and Obstetrics (17)
    "Dr. Farida Yeasmin Bari": 6890,
    "Dr. Mohammad Musharraf Uddin Bhuiyan": 7443,
    "Dr. Md. Rafiqul Alam": 7574,
    "Dr. Md. Mizanur Rahman": 7583,
    "Dr. Nasrin Sultana Juyena": 6936,
    "Dr. Md. Mahmudul Alam": 1358,
    "Dr. Rukhsana Amin Runa": 13150,
    "Dr. Jayonta Bhattacharjee": 8735,
    "Dr. Momena Khatun": 34590,
    "Dr. Raihana Nasrin Ferdousy": 8607,
    "Dr. Moinul Hasan": 6785,
    "Dr. Nazmun Naher": 2099,
    "Dr. Mohammad Raguib Munif": 10838,
    "Dr. Mst. Antora Akter": 6933,
    "Dr. Suravi Akter": 45426,
    "Dr. Amit Saha": 29836,
    "Ms. Mst. Sanjida Safawat": 49741
}

# Fetch all info for each teacher
final_teachers = []
all_matched_author_ids = list(exact_mapping.values())

for raw_name, aid in exact_mapping.items():
    fac = c.execute("SELECT id, designation, department, email FROM bau_faculty WHERE employee_name = ?", (raw_name,)).fetchone()
    desig = fac["designation"] if fac else "Teacher"
    dept = fac["department"] if fac else "Unknown"
    email = fac["email"] if fac else None
    
    auth = c.execute("SELECT id, name FROM authors WHERE id = ?", (aid,)).fetchone()
    stat = c.execute("SELECT * FROM scholar_stats WHERE author_id = ?", (aid,)).fetchone()
    
    papers = stat["total_papers"] if stat else 0
    cits = stat["total_citations"] if stat else 0
    h_idx = stat["h_index"] if stat else 0
    i10 = stat["i10_index"] if stat else 0
    vel = stat["velocity_score"] if stat else 0.0
    f_yr = stat["first_pub_year"] if stat else None
    l_yr = stat["last_pub_year"] if stat else None
    
    # top 2 papers
    top_p_rows = c.execute("""
        SELECT p.title, p.year, p.journal, p.citations
        FROM papers p
        JOIN paper_authors pa ON p.id = pa.paper_id
        WHERE pa.author_id = ?
        ORDER BY p.citations DESC
        LIMIT 2
    """, (aid,)).fetchall()
    
    top_papers = [{
        "title": pr["title"],
        "year": pr["year"],
        "journal": pr["journal"],
        "citations": pr["citations"]
    } for pr in top_p_rows]
    
    final_teachers.append({
        "name": raw_name,
        "designation": desig,
        "department": dept,
        "email": email,
        "author_id": aid,
        "author_name": auth["name"] if auth else raw_name,
        "papers": papers,
        "citations": cits,
        "h_index": h_idx,
        "i10_index": i10,
        "velocity": vel,
        "active_years": f"{f_yr or '?'}-{l_yr or '?'}",
        "top_papers": top_papers
    })

print(f"Loaded {len(final_teachers)} finalized teachers.")

# Unique papers published by these authors
qm = ",".join("?" for _ in all_matched_author_ids)
unique_papers_count = c.execute(f"SELECT count(DISTINCT paper_id) FROM paper_authors WHERE author_id IN ({qm})", all_matched_author_ids).fetchone()[0]

# Total citations accumulated across their distinct papers
unique_paper_citations = c.execute(f"""
    SELECT sum(citations) FROM papers WHERE id IN (
        SELECT DISTINCT paper_id FROM paper_authors WHERE author_id IN ({qm})
    )
""", all_matched_author_ids).fetchone()[0]

print(f"Total Unique Vet Faculty Papers: {unique_papers_count}")
print(f"Total Unique Vet Citations: {unique_paper_citations}")

# Top 15 Overall Most Cited Papers authored by Vet Faculty
top_overall_papers = c.execute(f"""
    SELECT p.id, p.title, p.year, p.journal, p.citations, p.topic_slug, p.summary
    FROM papers p
    WHERE p.id IN (SELECT DISTINCT paper_id FROM paper_authors WHERE author_id IN ({qm}))
    ORDER BY p.citations DESC
    LIMIT 15
""", all_matched_author_ids).fetchall()

top_papers_data = []
for pr in top_overall_papers:
    # get author names
    a_rows = c.execute("""
        SELECT a.name FROM authors a
        JOIN paper_authors pa ON a.id = pa.author_id
        WHERE pa.paper_id = ?
        ORDER BY pa.position ASC
    """, (pr["id"],)).fetchall()
    
    top_papers_data.append({
        "title": pr["title"],
        "year": pr["year"],
        "journal": pr["journal"],
        "citations": pr["citations"],
        "topic": pr["topic_slug"],
        "authors": [ar["name"] for ar in a_rows[:5]],
        "summary": pr["summary"]
    })

# Save finalized data
final_dataset = {
    "total_faculty": len(final_teachers),
    "unique_papers": unique_papers_count,
    "unique_citations": unique_paper_citations,
    "teachers": final_teachers,
    "top_benchmark_papers": top_papers_data
}

with open("scratch/final_vet_dataset.json", "w", encoding="utf-8") as f:
    json.dump(final_dataset, f, indent=2, ensure_ascii=False)

print("Saved final dataset to scratch/final_vet_dataset.json successfully.")
conn.close()
