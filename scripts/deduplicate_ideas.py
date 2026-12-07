import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import time

DB_PATH = 'database/bau_research.db'

def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Fetching all commercialization ideas...")
    cursor.execute("""
        SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.tech_stack, co.feasibility, co.impact, cop.paper_id 
        FROM commercialization_opps co
        LEFT JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
    """)
    rows = cursor.fetchall()
    
    # Store rows by ID for quick access
    row_dict = {r[0]: r for r in rows}
    
    ids = [r[0] for r in rows]
    ideas = [r[2] if r[2] else "" for r in rows]

    print(f"Total ideas fetched: {len(ids)}")

    if len(ids) == 0:
        print("No ideas found.")
        return

    print("Vectorizing ideas with TF-IDF...")
    start_time = time.time()
    vectorizer = TfidfVectorizer(stop_words='english', max_features=10000, ngram_range=(1, 2))
    X = vectorizer.fit_transform(ideas)
    print(f"Vectorization done in {time.time() - start_time:.2f}s. Matrix shape: {X.shape}")

    # Connected Components for Deduplication
    parent = {i: i for i in range(len(ids))}

    def find(i):
        if parent[i] == i:
            return i
        parent[i] = find(parent[i])
        return parent[i]

    def union(i, j):
        root_i = find(i)
        root_j = find(j)
        if root_i != root_j:
            parent[root_i] = root_j

    batch_size = 5000
    print("Computing cosine similarity in batches (Threshold: 0.9)...")
    start_time = time.time()
    
    for i in range(0, X.shape[0], batch_size):
        X_batch = X[i:i+batch_size]
        sim_matrix = cosine_similarity(X_batch, X)
        
        for batch_row_idx in range(sim_matrix.shape[0]):
            global_i = i + batch_row_idx
            # Find indices where similarity >= 0.9
            matches = np.where(sim_matrix[batch_row_idx] >= 0.90)[0]
            for match_j in matches:
                if match_j > global_i:
                    union(global_i, match_j)
                    
        print(f"Processed batch starting at index {i} / {X.shape[0]}")

    print(f"Similarity computation and grouping done in {time.time() - start_time:.2f}s.")

    # Group the IDs
    from collections import defaultdict
    groups = defaultdict(list)
    for i in range(len(ids)):
        groups[find(i)].append(ids[i])

    print(f"Total canonical groups formed: {len(groups)}")

    print("Building new schema and preparing data for insertion...")
    
    # We will rename the old table and create a new schema
    cursor.execute("DROP TABLE IF EXISTS commercialization_opps_old")
    cursor.execute("ALTER TABLE commercialization_opps RENAME TO commercialization_opps_old")
    
    cursor.execute("""
        CREATE TABLE commercialization_opps (
            id INTEGER PRIMARY KEY,
            type TEXT,
            idea TEXT,
            target_customers TEXT,
            revenue_model TEXT,
            tech_stack TEXT,
            feasibility TEXT,
            impact TEXT
        )
    """)
    
    cursor.execute("DROP TABLE IF EXISTS commercialization_opp_papers")
    cursor.execute("""
        CREATE TABLE commercialization_opp_papers (
            opp_id INTEGER,
            paper_id TEXT,
            FOREIGN KEY(opp_id) REFERENCES commercialization_opps(id),
            FOREIGN KEY(paper_id) REFERENCES papers(id)
        )
    """)
    
    # Process groups
    new_opps_data = []
    opp_papers_data = []
    
    for root_idx, group_ids in groups.items():
        # Find the one with the longest idea text to be the canonical representative
        canonical_id = max(group_ids, key=lambda _id: len(row_dict[_id][2] if row_dict[_id][2] else ""))
        canonical_row = row_dict[canonical_id]
        
        all_customers = set()
        all_tech = set()
        for _id in group_ids:
            cust = row_dict[_id][3]
            if cust:
                all_customers.update([c.strip() for c in cust.replace(';', ',').split(',') if c.strip()])
            tech = row_dict[_id][5]
            if tech:
                all_tech.update([t.strip() for t in tech.replace(';', ',').split(',') if t.strip()])
                
        merged_customers = ", ".join(sorted(list(all_customers))) if all_customers else canonical_row[3]
        merged_tech = ", ".join(sorted(list(all_tech))) if all_tech else canonical_row[5]
        
        # New opp data (omitting paper_id)
        # canonical_row = (id, type, idea, target_customers, revenue_model, tech_stack, feasibility, impact, paper_id)
        new_opps_data.append((
            canonical_row[0], # id
            canonical_row[1], # type
            canonical_row[2], # idea
            merged_customers, # target_customers
            canonical_row[4], # revenue_model
            merged_tech, # tech_stack
            canonical_row[6], # feasibility
            canonical_row[7]  # impact
        ))
        
        # Collect all unique paper_ids for this group
        group_paper_ids = set()
        for _id in group_ids:
            p_id = row_dict[_id][8]
            if p_id:
                group_paper_ids.add(p_id)
                
        for p_id in group_paper_ids:
            opp_papers_data.append((canonical_row[0], p_id))

    print(f"Inserting {len(new_opps_data)} merged commercialization opportunities...")
    cursor.executemany("""
        INSERT INTO commercialization_opps 
        (id, type, idea, target_customers, revenue_model, tech_stack, feasibility, impact)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, new_opps_data)
    
    print(f"Inserting {len(opp_papers_data)} mappings into commercialization_opp_papers...")
    cursor.executemany("""
        INSERT INTO commercialization_opp_papers (opp_id, paper_id)
        VALUES (?, ?)
    """, opp_papers_data)
    
    # Indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_co_type ON commercialization_opps(type)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_co_feasibility ON commercialization_opps(feasibility)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_co_impact ON commercialization_opps(impact)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cop_opp_id ON commercialization_opp_papers(opp_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cop_paper_id ON commercialization_opp_papers(paper_id)")

    conn.commit()
    conn.close()
    
    print("Deduplication and schema migration completed successfully!")

if __name__ == "__main__":
    main()
