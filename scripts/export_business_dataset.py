"""
scripts/export_business_dataset.py
===================================
Exports all business intelligence, research products, domains, modules,
features, and commercialization opportunities into a clean, standalone,
high-performance JSON dataset and mini SQLite database (business_core.db).

This allows the second SaaS to consume the complete business layer either
via lightweight static CDN / Object Storage, or as an embedded 15MB database,
without needing the full 1.84 GB raw dataset.
"""

import json
import sqlite3
import os
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "bau_research.db"
OUTPUT_DIR = ROOT / "data" / "exports"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def export_business_data():
    print(f"Connecting to database: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    print("1. Extracting Research Domains...")
    domains = [dict(r) for r in c.execute("SELECT * FROM research_domains ORDER BY display_order").fetchall()]

    print("2. Extracting Research Products...")
    products = [dict(r) for r in c.execute("SELECT * FROM research_products ORDER BY display_order").fetchall()]

    print("3. Extracting Research Modules...")
    modules = [dict(r) for r in c.execute("SELECT * FROM research_modules ORDER BY display_order").fetchall()]

    print("4. Extracting Research Features...")
    features = [dict(r) for r in c.execute("SELECT * FROM research_features ORDER BY display_order").fetchall()]

    print("5. Extracting Research Idea Mappings...")
    mappings = [dict(r) for r in c.execute("""
        SELECT rim.*, co.type as opp_type, co.idea as opp_idea, co.target_customers, 
               co.revenue_model, co.tech_stack, co.feasibility, co.impact,
               p.title as origin_paper_title, p.year as origin_paper_year, p.doi as origin_paper_doi,
               p.citations as origin_paper_citations, p.topic_slug as origin_topic_slug
        FROM research_idea_mappings rim
        JOIN commercialization_opps co ON rim.opp_id = co.id
        LEFT JOIN commercialization_opp_papers cop ON rim.opp_id = cop.opp_id
        LEFT JOIN papers p ON cop.paper_id = p.id
    """).fetchall()]

    print("6. Extracting Commercial Opportunities (SaaS & High-Impact)...")
    commercial_opps = [dict(r) for r in c.execute("""
        SELECT co.*, p.title as paper_title, p.year as paper_year, p.citations as paper_citations, p.topic_slug
        FROM commercialization_opps co
        LEFT JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
        LEFT JOIN papers p ON cop.paper_id = p.id
        WHERE co.type LIKE '%SaaS%' OR co.feasibility = 'High' OR co.impact = 'High'
        LIMIT 5000
    """).fetchall()]

    # Nest modules and features inside products
    features_by_mod = {}
    for f in features:
        features_by_mod.setdefault(f["module_id"], []).append(f)

    modules_by_prod = {}
    for m in modules:
        m["features"] = features_by_mod.get(m["id"], [])
        modules_by_prod.setdefault(m["product_id"], []).append(m)

    products_by_dom = {}
    for p in products:
        p["modules"] = modules_by_prod.get(p["id"], [])
        p["mapped_idea_count"] = sum(1 for m in mappings if m["product_id"] == p["id"])
        products_by_dom.setdefault(p["domain_id"], []).append(p)

    for d in domains:
        d["products"] = products_by_dom.get(d["id"], [])
        d["total_products"] = len(d["products"])
        d["total_ideas"] = sum(p["mapped_idea_count"] for p in d["products"])

    payload = {
        "metadata": {
            "version": "1.0.0",
            "source": "ScholarInsyt (BAU Agro-Research Intelligence Brain)",
            "total_domains": len(domains),
            "total_products": len(products),
            "total_modules": len(modules),
            "total_features": len(features),
            "total_mapped_ideas": len(mappings),
            "total_curated_commercial_opps": len(commercial_opps)
        },
        "domains": domains,
        "products": products,
        "mappings": mappings,
        "commercial_opportunities": commercial_opps
    }

    json_path = OUTPUT_DIR / "business_ecosystem.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"[OK] Saved full business JSON: {json_path} ({os.path.getsize(json_path)/1024/1024:.2f} MB)")

    # Gzip compressed version for ultra-fast CDN loading
    gz_path = OUTPUT_DIR / "business_ecosystem.json.gz"
    with gzip.open(gz_path, "wt", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    print(f"[OK] Saved Gzip business JSON: {gz_path} ({os.path.getsize(gz_path)/1024:.1f} KB)")

    # Create standalone mini SQLite db with only business tables & indexes
    mini_db_path = OUTPUT_DIR / "business_core.db"
    if mini_db_path.exists():
        mini_db_path.unlink()
    
    print(f"Creating standalone mini SQLite: {mini_db_path}")
    mini_conn = sqlite3.connect(mini_db_path)
    mini_conn.execute("PRAGMA journal_mode=WAL")
    
    # Copy table schemas & data
    tables = [
        "research_domains", "research_products", "research_modules", 
        "research_features", "research_idea_mappings", "topics", "institutions"
    ]
    for table in tables:
        schema_sql = c.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'").fetchone()[0]
        mini_conn.execute(schema_sql)
        rows = [tuple(r) for r in c.execute(f"SELECT * FROM {table}").fetchall()]
        if rows:
            placeholders = ",".join("?" for _ in rows[0])
            mini_conn.executemany(f"INSERT INTO {table} VALUES ({placeholders})", rows)
        print(f"  Exported {table}: {len(rows):,} rows")
    
    # Also export commercialization_opps table
    schema_sql = c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='commercialization_opps'").fetchone()[0]
    mini_conn.execute(schema_sql)
    opp_rows = [tuple(r) for r in c.execute("SELECT * FROM commercialization_opps").fetchall()]
    if opp_rows:
        placeholders = ",".join("?" for _ in opp_rows[0])
        mini_conn.executemany(f"INSERT INTO commercialization_opps VALUES ({placeholders})", opp_rows)
    print(f"  Exported commercialization_opps: {len(opp_rows):,} rows")

    # Recreate key indexes
    mini_conn.execute("CREATE INDEX IF NOT EXISTS idx_rp_domain ON research_products(domain_id)")
    mini_conn.execute("CREATE INDEX IF NOT EXISTS idx_rim_prod ON research_idea_mappings(product_id)")
    mini_conn.execute("CREATE INDEX IF NOT EXISTS idx_rim_dom ON research_idea_mappings(domain_id)")
    mini_conn.execute("CREATE INDEX IF NOT EXISTS idx_co_type ON commercialization_opps(type)")
    mini_conn.execute("CREATE INDEX IF NOT EXISTS idx_co_feas ON commercialization_opps(feasibility)")
    mini_conn.execute("CREATE INDEX IF NOT EXISTS idx_co_impact ON commercialization_opps(impact)")
    mini_conn.commit()
    mini_conn.close()

    print(f"[OK] Standalone business_core.db created: {os.path.getsize(mini_db_path)/1024/1024:.2f} MB")
    conn.close()

if __name__ == "__main__":
    export_business_data()
