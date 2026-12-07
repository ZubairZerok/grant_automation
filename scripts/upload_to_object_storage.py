"""
scripts/upload_to_object_storage.py
====================================
Uploads the @data folder (~1.84 GB) and SQLite database to Cloudflare R2 / AWS S3.
Configured for Cloudflare R2 with zero-egress bandwidth costs.

Usage:
    python scripts/upload_to_object_storage.py --dry-run
    python scripts/upload_to_object_storage.py --business-only
    python scripts/upload_to_object_storage.py --concurrency 15
"""

import os
import sys
import json
import hashlib
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

# Cloud configuration (read from .env)
S3_ENDPOINT_URL = os.environ.get("R2_ENDPOINT_URL") or os.environ.get("S3_ENDPOINT_URL")
S3_ACCESS_KEY_ID = os.environ.get("R2_ACCESS_KEY_ID") or os.environ.get("S3_ACCESS_KEY_ID")
S3_SECRET_ACCESS_KEY = os.environ.get("R2_SECRET_ACCESS_KEY") or os.environ.get("S3_SECRET_ACCESS_KEY")
S3_BUCKET_NAME = os.environ.get("R2_BUCKET_NAME") or os.environ.get("S3_BUCKET_NAME", "grant-automation")
S3_REGION_NAME = os.environ.get("S3_REGION_NAME", "auto")

def compute_md5(file_path: Path) -> str:
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def generate_data_manifest() -> dict:
    """Generates an index of all files in data/ and database/."""
    print("Generating dataset manifest...")
    manifest = {
        "dataset_name": "ScholarInsyt & GrantAutomation Data Corpus",
        "bucket_name": S3_BUCKET_NAME,
        "endpoint_url": S3_ENDPOINT_URL,
        "total_files": 0,
        "total_size_bytes": 0,
        "total_size_mb": 0.0,
        "categories": {
            "exports": [],
            "database": [],
            "intelligence": [],
            "processed": [],
            "raw": []
        }
    }

    # 1. Scan data directory
    data_dir = ROOT / "data"
    for category in ["exports", "intelligence", "processed", "raw"]:
        cat_path = data_dir / category
        if not cat_path.exists():
            continue
        for file in cat_path.rglob("*"):
            if file.is_file() and not file.name.endswith(".tmp") and not file.name.endswith(".bak"):
                rel_path = file.relative_to(ROOT).as_posix()
                size = file.stat().st_size
                manifest["categories"][category].append({
                    "path": rel_path,
                    "filename": file.name,
                    "size_bytes": size,
                    "size_mb": round(size / (1024 * 1024), 3)
                })
                manifest["total_files"] += 1
                manifest["total_size_bytes"] += size

    # Also include root data files if any
    for file in data_dir.glob("*"):
        if file.is_file() and not file.name.endswith(".tmp"):
            rel_path = file.relative_to(ROOT).as_posix()
            size = file.stat().st_size
            manifest["categories"]["raw"].append({
                "path": rel_path,
                "filename": file.name,
                "size_bytes": size,
                "size_mb": round(size / (1024 * 1024), 3)
            })
            manifest["total_files"] += 1
            manifest["total_size_bytes"] += size

    # 2. Scan database directory
    db_file = ROOT / "database" / "bau_research.db"
    if db_file.exists():
        size = db_file.stat().st_size
        manifest["categories"]["database"].append({
            "path": "database/bau_research.db",
            "filename": "bau_research.db",
            "size_bytes": size,
            "size_mb": round(size / (1024 * 1024), 3)
        })
        manifest["total_files"] += 1
        manifest["total_size_bytes"] += size

    manifest["total_size_mb"] = round(manifest["total_size_bytes"] / (1024 * 1024), 2)
    manifest_path = ROOT / "data" / "exports" / "data_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"Manifest ready: {manifest['total_files']} files ({manifest['total_size_mb']} MB)")
    return manifest

def get_s3_client():
    import boto3
    from botocore.config import Config

    cfg = Config(
        region_name=S3_REGION_NAME,
        signature_version="s3v4",
        s3={"addressing_style": "path"},
        retries={"max_attempts": 5, "mode": "standard"}
    )

    return boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT_URL,
        aws_access_key_id=S3_ACCESS_KEY_ID,
        aws_secret_access_key=S3_SECRET_ACCESS_KEY,
        config=cfg
    )

def upload_file(client, bucket: str, local_path: Path, remote_key: str):
    """Uploads a single file using boto3 client."""
    try:
        content_type = "application/json"
        if remote_key.endswith(".gz"):
            content_type = "application/gzip"
        elif remote_key.endswith(".db"):
            content_type = "application/x-sqlite3"
        elif remote_key.endswith(".docx"):
            content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        elif remote_key.endswith(".txt") or remote_key.endswith(".sql"):
            content_type = "text/plain"

        client.upload_file(
            str(local_path),
            bucket,
            remote_key,
            ExtraArgs={"ContentType": content_type}
        )
        return True, remote_key, local_path.stat().st_size
    except Exception as e:
        return False, remote_key, str(e)

def main():
    parser = argparse.ArgumentParser(description="Upload dataset to Cloudflare R2 Object Storage")
    parser.add_argument("--dry-run", action="store_true", help="Generate manifest without uploading")
    parser.add_argument("--business-only", action="store_true", help="Upload only core business exports and database")
    parser.add_argument("--concurrency", type=int, default=12, help="Parallel upload workers")
    parser.add_argument("--bucket", type=str, default=S3_BUCKET_NAME, help="Target storage bucket")
    args = parser.parse_args()

    manifest = generate_data_manifest()

    if args.dry_run:
        print("\n[DRY RUN] Manifest generated successfully.")
        print(f"Files ready for upload: {manifest['total_files']} ({manifest['total_size_mb']} MB)")
        return

    if not S3_ACCESS_KEY_ID or not S3_SECRET_ACCESS_KEY:
        print("\n[ERROR] Missing R2 / S3 Credentials in .env!")
        sys.exit(1)

    s3_client = get_s3_client()

    # Collect files to upload
    all_files = []
    if args.business_only:
        print("\n[MODE] Business-only upload selected (exports + database)")
        for cat in ["exports", "database"]:
            for f in manifest["categories"].get(cat, []):
                all_files.append(Path(ROOT / f["path"]))
    else:
        print(f"\n[MODE] Full dataset upload selected ({manifest['total_files']} files)")
        for cat, files in manifest["categories"].items():
            for f in files:
                all_files.append(Path(ROOT / f["path"]))

    total_bytes_target = sum(p.stat().st_size for p in all_files if p.exists())
    print(f"Target Bucket: '{args.bucket}' on Cloudflare R2")
    print(f"Total to Upload: {len(all_files)} files ({total_bytes_target / (1024*1024):.2f} MB)")
    print(f"Starting parallel upload with {args.concurrency} worker threads...\n")

    uploaded_count = 0
    uploaded_bytes = 0
    failed = []

    with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
        futures = {
            executor.submit(upload_file, s3_client, args.bucket, file_path, file_path.relative_to(ROOT).as_posix()): file_path
            for file_path in all_files if file_path.exists()
        }

        for future in as_completed(futures):
            success, key, res = future.result()
            if success:
                uploaded_count += 1
                uploaded_bytes += res
                if uploaded_count % 20 == 0 or uploaded_count == len(all_files):
                    pct = (uploaded_bytes / total_bytes_target) * 100 if total_bytes_target else 100
                    print(f"  [{uploaded_count}/{len(all_files)}] ({pct:.1f}%) Uploaded {key} ({uploaded_bytes/(1024*1024):.1f} MB)")
            else:
                print(f"  [FAILED] {key}: {res}")
                failed.append((key, res))

    print("\n" + "=" * 60)
    if not failed:
        print(f"[SUCCESS] ALL {uploaded_count} FILES UPLOADED TO CLOUDFLARE R2!")
        print(f"Total Size Uploaded: {uploaded_bytes / (1024*1024):.2f} MB")
        print(f"Bucket: {args.bucket}")
        print(f"Endpoint: {S3_ENDPOINT_URL}/{args.bucket}")
    else:
        print(f"[PARTIAL] Uploaded {uploaded_count}/{len(all_files)} files. {len(failed)} failed.")
    print("=" * 60)

if __name__ == "__main__":
    main()
