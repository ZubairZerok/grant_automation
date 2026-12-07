import sqlite3

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

total_papers = cursor.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
analyzed_papers = cursor.execute("SELECT COUNT(*) FROM papers WHERE summary IS NOT NULL AND summary != '' AND summary != '[]'").fetchone()[0]
total_authors = cursor.execute("SELECT COUNT(*) FROM authors").fetchone()[0]
total_paper_authors = cursor.execute("SELECT COUNT(*) FROM paper_authors").fetchone()[0]
total_keywords = cursor.execute("SELECT COUNT(*) FROM keywords").fetchone()[0]
total_fts = cursor.execute("SELECT COUNT(*) FROM papers_fts").fetchone()[0]
total_comm = cursor.execute("SELECT COUNT(*) FROM commercialization_opps").fetchone()[0]
total_opp_papers = cursor.execute("SELECT COUNT(DISTINCT paper_id) FROM commercialization_opp_papers").fetchone()[0]

print("=== POST-INGESTION AUDIT METRICS ===")
print(f"Total Papers in DB: {total_papers:,} (formerly 31,726, added +{total_papers - 31726:,})")
print(f"Total Analyzed Papers in DB: {analyzed_papers:,} ({analyzed_papers/total_papers*100:.2f}%) (formerly 18,448, restored +{analyzed_papers - 18448:,})")
print(f"Total Authors: {total_authors:,} (spanning {total_paper_authors:,} paper-author links)")
print(f"Total Keywords / Concepts: {total_keywords:,}")
print(f"FTS5 Search Index Rows: {total_fts:,}")
print(f"Commercialization Opportunities: {total_comm:,} (across {total_opp_papers:,} papers)")

# Test search
fts_test = cursor.execute("SELECT id, title, rank FROM papers_fts WHERE papers_fts MATCH 'salinity rice drought' ORDER BY rank LIMIT 3").fetchall()
print("\nFTS5 Search Test for 'salinity rice drought':")
for r in fts_test:
    print(f"  [{r[0]}] {r[1]}")

conn.close()
