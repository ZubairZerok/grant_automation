"""
scripts/download_from_r2.py
============================
Hydrates datasets and databases from Cloudflare R2 on demand.
Used by new developers, CI/CD pipelines, Docker containers, and the second SaaS.

Usage:
    # 1. Download only the compact 1.6MB business JSON (instant):
    python scripts/download_from_r2.py --file business_ecosystem.json.gz

    # 2. Download the 37MB standalone business SQLite database:
    python scripts/download_from_r2.py --file business_core.db

    # 3. Download the full 432MB research SQLite database:
    python scripts/download_from_r2.py --file bau_research.db

    # 4. Download everything (1.84 GB full data corpus):
    python scripts/download_from_r2.py --all
"""

import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

R2_ENDPOINT_URL = os.environ.get("R2_ENDPOINT_URL") or os.environ.get("S3_ENDPOINT_URL")
R2_ACCESS_KEY_ID = os.environ.get("R2_ACCESS_KEY_ID") or os.environ.get("S3_ACCESS_KEY_ID")
R2_SECRET_ACCESS_KEY = os.environ.get("R2_SECRET_ACCESS_KEY") or os.environ.get("S3_SECRET_ACCESS_KEY")
R2_BUCKET_NAME = os.environ.get("R2_BUCKET_NAME") or os.environ.get("S3_BUCKET_NAME", "grant-automation")

def get_s3_client():
    import boto3
    from botocore.config import Config

    cfg = Config(
        region_name="auto",
        signature_version="s3v4",
        s3={"addressing_style": "path"}
    )

    return boto3.client(
        "s3",
        endpoint_url=R2_ENDPOINT_URL,
        aws_access_key_id=R2_ACCESS_KEY_ID,
        aws_secret_access_key=R2_SECRET_ACCESS_KEY,
        config=cfg
    )

FILE_MAP = {
    "business_ecosystem.json.gz": ("data/exports/business_ecosystem.json.gz", ROOT / "data" / "exports" / "business_ecosystem.json.gz"),
    "business_ecosystem.json": ("data/exports/business_ecosystem.json", ROOT / "data" / "exports" / "business_ecosystem.json"),
    "business_core.db": ("data/exports/business_core.db", ROOT / "data" / "exports" / "business_core.db"),
    "data_manifest.json": ("data/exports/data_manifest.json", ROOT / "data" / "exports" / "data_manifest.json"),
    "bau_research.db": ("database/bau_research.db", ROOT / "database" / "bau_research.db"),
}

def download_single(client, bucket: str, remote_key: str, dest_path: Path):
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading s3://{bucket}/{remote_key} -> {dest_path.relative_to(ROOT)} ...")
    client.download_file(bucket, remote_key, str(dest_path))
    size_mb = dest_path.stat().st_size / (1024 * 1024)
    print(f"[OK] Downloaded {dest_path.name} ({size_mb:.2f} MB)")

def main():
    parser = argparse.ArgumentParser(description="Download dataset from Cloudflare R2 on demand")
    parser.add_argument("--file", choices=list(FILE_MAP.keys()), help="Specific file alias to download")
    parser.add_argument("--key", type=str, help="Arbitrary remote key in the bucket")
    parser.add_argument("--all", action="store_true", help="Download all files in the bucket")
    args = parser.parse_args()

    if not R2_ACCESS_KEY_ID or not R2_SECRET_ACCESS_KEY:
        print("[ERROR] Missing R2 credentials in .env")
        sys.exit(1)

    client = get_s3_client()

    if args.file:
        remote_key, dest_path = FILE_MAP[args.file]
        download_single(client, R2_BUCKET_NAME, remote_key, dest_path)
    elif args.key:
        dest_path = ROOT / args.key
        download_single(client, R2_BUCKET_NAME, args.key, dest_path)
    elif args.all:
        print(f"Fetching complete object listing from bucket '{R2_BUCKET_NAME}'...")
        paginator = client.get_paginator("list_objects_v2")
        total_downloaded = 0
        for page in paginator.paginate(Bucket=R2_BUCKET_NAME):
            for obj in page.get("Contents", []):
                key = obj["Key"]
                dest_path = ROOT / key
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                print(f"  Downloading {key} ({obj['Size']/1024/1024:.2f} MB)...")
                client.download_file(R2_BUCKET_NAME, key, str(dest_path))
                total_downloaded += 1
        print(f"\n[SUCCESS] Downloaded {total_downloaded} files from Cloudflare R2!")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
