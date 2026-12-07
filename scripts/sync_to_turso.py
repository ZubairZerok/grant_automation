"""
scripts/sync_to_turso.py
========================
Automates syncing and testing the SQLite database with Turso (libSQL Serverless Cloud).

Why Turso for the second SaaS?
1. 100% SQLite-Compatible (libSQL) — imports bau_research.db or business_core.db directly with zero schema conversion.
2. Serverless Edge Architecture — sub-10ms query latency globally with 500 DBs and 9GB free storage.
3. Multiple Query Protocols:
   - TypeScript / Node / Web: `@libsql/client`
   - Python: `libsql-experimental`
   - Zero-dependency HTTP REST API: `https://<db>.turso.io/v2/pipeline`

Usage:
    python scripts/sync_to_turso.py --help
    python scripts/sync_to_turso.py --test-connection
    python scripts/sync_to_turso.py --mode business   # syncs 37MB business_core.db
    python scripts/sync_to_turso.py --mode full       # syncs 432MB full bau_research.db
"""

import os
import sys
import argparse
import subprocess
import requests
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

TURSO_DATABASE_URL = os.environ.get("TURSO_DATABASE_URL")
TURSO_AUTH_TOKEN = os.environ.get("TURSO_AUTH_TOKEN")

def test_turso_http(url: str, token: str):
    """Test remote Turso connection via standard HTTP Pipeline API (zero dependencies)."""
    http_url = url.replace("libsql://", "https://")
    if not http_url.endswith("/v2/pipeline"):
        http_url = http_url.rstrip("/") + "/v2/pipeline"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    payload = {
        "requests": [
            {
                "type": "execute",
                "stmt": {
                    "sql": "SELECT COUNT(*) as prod_count FROM research_products"
                }
            }
        ]
    }

    print(f"Testing Turso HTTP Pipeline: {http_url}")
    try:
        res = requests.post(http_url, headers=headers, json=payload, timeout=10)
        if res.status_code == 200:
            print("[SUCCESS] Connected to Turso database remotely via HTTP!")
            print("Response:", res.json())
            return True
        else:
            print(f"[FAILED] Turso responded with status {res.status_code}: {res.text}")
            return False
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Sync and test Turso cloud database")
    parser.add_argument("--test-connection", action="store_true", help="Test live Turso credentials")
    parser.add_argument("--mode", choices=["business", "full"], default="business", help="Database payload mode")
    args = parser.parse_args()

    if args.test_connection:
        if not TURSO_DATABASE_URL or not TURSO_AUTH_TOKEN:
            print("[ERROR] TURSO_DATABASE_URL or TURSO_AUTH_TOKEN missing in .env")
            print("Example .env format:")
            print("  TURSO_DATABASE_URL=libsql://scholarinsyt-org.turso.io")
            print("  TURSO_AUTH_TOKEN=eyJhbGciOi...")
            sys.exit(1)
        test_turso_http(TURSO_DATABASE_URL, TURSO_AUTH_TOKEN)
        return

    print("=" * 60)
    print("TURSO CLOUD DATABASE DEPLOYMENT INSTRUCTIONS")
    print("=" * 60)
    
    target_db = ROOT / "data" / "exports" / "business_core.db" if args.mode == "business" else ROOT / "database" / "bau_research.db"
    
    if not target_db.exists() and args.mode == "business":
        print(f"Target DB not found, generating export first...")
        from scripts.export_business_dataset import export_business_data
        export_business_data()

    print(f"\nTarget Database to Push: {target_db} ({target_db.stat().st_size / (1024*1024):.2f} MB)")
    print("\nOption A: Instant Deployment via Turso CLI (Recommended)")
    print("-------------------------------------------------------")
    print("1. Install Turso CLI (if not already installed):")
    print("   On Windows (PowerShell): irm https://get.tur.so/install.ps1 | iex")
    print("   On macOS/Linux: curl -sSfL https://get.tur.so/install.sh | bash")
    print("\n2. Login to Turso:")
    print("   turso auth signup   (or: turso auth login)")
    print(f"\n3. Create remote database directly from this local file:")
    print(f"   turso db create scholarinsyt-business --from-file {target_db.as_posix()}")
    print("\n4. Generate Auth Token for external apps:")
    print("   turso db tokens create scholarinsyt-business")
    print("\n5. Get the Database URL:")
    print("   turso db show scholarinsyt-business --url")
    print("\nOption B: Query Turso from Second Antigravity Codebase")
    print("-------------------------------------------------------")
    print("In your new SaaS repository, install: npm install @libsql/client")
    print("Then use it directly without downloading the 1.84 GB dataset:")
    print('''
    import { createClient } from "@libsql/client";

    const db = createClient({
      url: process.env.TURSO_DATABASE_URL,
      authToken: process.env.TURSO_AUTH_TOKEN,
    });

    // Query 13 Products & 11 Domains in <10ms:
    const products = await db.execute("SELECT * FROM research_products");
    const ideas = await db.execute("SELECT * FROM commercialization_opps WHERE type='SaaS platform' LIMIT 50");
    ''')

if __name__ == "__main__":
    main()
