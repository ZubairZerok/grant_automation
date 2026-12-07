import sqlite3

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row

# Get some papers with research_to_product_pathway not null and not empty
pathway_papers = conn.execute("""
    SELECT id, title, research_to_product_pathway 
    FROM papers 
    WHERE research_to_product_pathway IS NOT NULL AND research_to_product_pathway != '' AND research_to_product_pathway != '[]'
    LIMIT 3
""").fetchall()

print(f"Found {len(pathway_papers)} papers with pathways:")
for row in pathway_papers:
    print(f"\nTitle: {row['title']}")
    print(f"Pathway: {row['research_to_product_pathway'][:300]}...")
