import sqlite3
import json
from pathlib import Path

conn = sqlite3.connect('database/bau_research.db')
cursor = conn.cursor()

# 1. Total papers
total_papers = cursor.execute("SELECT COUNT(*) FROM papers").fetchone()[0]

# 2. Analyzed papers criteria
# Let's check different columns in papers
cursor.execute("PRAGMA table_info(papers)")
cols = [row[1] for row in cursor.fetchall()]

# Check summary, commercialization_score, key_findings, methodology, etc.
analyzed_summary = cursor.execute("SELECT COUNT(*) FROM papers WHERE summary IS NOT NULL AND summary != ''").fetchone()[0]
has_key_findings = cursor.execute("SELECT COUNT(*) FROM papers WHERE key_findings IS NOT NULL AND key_findings != ''").fetchone()[0] if 'key_findings' in cols else 0
has_methodology = cursor.execute("SELECT COUNT(*) FROM papers WHERE methodology IS NOT NULL AND methodology != ''").fetchone()[0] if 'methodology' in cols else 0

# Check commercialization_opps
total_opps = cursor.execute("SELECT COUNT(*) FROM commercialization_opps").fetchone()[0]
papers_with_opps = cursor.execute("SELECT COUNT(DISTINCT paper_id) FROM commercialization_opp_papers").fetchone()[0] if 'commercialization_opp_papers' in [r[0] for r in cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()] else 0

# Check customer_segments
total_cust = cursor.execute("SELECT COUNT(*) FROM customer_segments").fetchone()[0]
cursor.execute("PRAGMA table_info(customer_segments)")
cust_cols = [r[1] for r in cursor.fetchall()]
papers_with_cust = cursor.execute(f"SELECT COUNT(DISTINCT {cust_cols[1]}) FROM customer_segments").fetchone()[0] if len(cust_cols) > 1 else 0

# Check funding
total_fund = cursor.execute("SELECT COUNT(*) FROM funding_opportunities").fetchone()[0]
cursor.execute("PRAGMA table_info(funding_opportunities)")
fund_cols = [r[1] for r in cursor.fetchall()]
papers_with_fund = cursor.execute(f"SELECT COUNT(DISTINCT {fund_cols[1]}) FROM funding_opportunities").fetchone()[0] if len(fund_cols) > 1 else 0

# Check statistical_methods
total_meth = cursor.execute("SELECT COUNT(*) FROM statistical_methods").fetchone()[0]
cursor.execute("PRAGMA table_info(statistical_methods)")
meth_cols = [r[1] for r in cursor.fetchall()]
papers_with_meth = cursor.execute(f"SELECT COUNT(DISTINCT {meth_cols[1]}) FROM statistical_methods").fetchone()[0] if len(meth_cols) > 1 else 0

# Check topics
total_topics = cursor.execute("SELECT COUNT(*) FROM topics").fetchone()[0]

# Check institutions
total_institutions = cursor.execute("SELECT COUNT(*) FROM institutions").fetchone()[0]
paper_inst_count = cursor.execute("SELECT COUNT(*) FROM paper_institutions").fetchone()[0]
papers_with_inst = cursor.execute("SELECT COUNT(DISTINCT paper_id) FROM paper_institutions").fetchone()[0]

# Check authors
total_authors = cursor.execute("SELECT COUNT(*) FROM authors").fetchone()[0]

# Check bau_faculty
total_faculty = cursor.execute("SELECT COUNT(*) FROM bau_faculty").fetchone()[0]

print("=== DATABASE AUDIT RESULTS ===")
print(f"Total Papers in DB: {total_papers}")
print(f"Papers with Non-Empty Summary: {analyzed_summary} ({(analyzed_summary/total_papers*100):.2f}%)")
print(f"Papers with Key Findings: {has_key_findings}")
print(f"Papers with Methodology: {has_methodology}")
print(f"Commercialization Opportunities: {total_opps} (spanning {papers_with_opps} unique papers)")
print(f"Customer Segments: {total_cust} (spanning {papers_with_cust} unique papers)")
print(f"Funding Opportunities: {total_fund} (spanning {papers_with_fund} unique papers)")
print(f"Statistical Methods: {total_meth} (spanning {papers_with_meth} unique papers)")
print(f"Papers with an Institution: {papers_with_inst}")
print(f"Paper-Institution links: {paper_inst_count}")
print(f"Total Institutions: {total_institutions}")
print(f"Total Topics: {total_topics}")
print(f"Total Authors: {total_authors}")
print(f"Total Faculty: {total_faculty}")

# Check papers by institution
print("\nPapers count per institution (top 15):")
for row in cursor.execute("""
    SELECT i.slug, i.name, COUNT(pi.paper_id) as cnt,
           SUM(CASE WHEN p.summary IS NOT NULL AND p.summary != '' THEN 1 ELSE 0 END) as analyzed_cnt
    FROM institutions i
    LEFT JOIN paper_institutions pi ON i.id = pi.institution_id
    LEFT JOIN papers p ON pi.paper_id = p.id
    GROUP BY i.id
    ORDER BY cnt DESC
    LIMIT 15
""").fetchall():
    print(f"  {row[0]:<15} | total: {row[2]:<5} | analyzed: {row[3]:<5} | {row[1]}")

conn.close()
