import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from api.main import search

print("\nTesting search() function with explicit parameters...")
try:
    res = search(
        q="rice",
        topic="",
        institution="",
        year_from=1990,
        year_to=2027,
        min_citations=0,
        work_type="",
        is_peer_reviewed="",
        limit=20,
        offset=0
    )
    print(f"Search endpoint 'rice' total results: {res['total']}")
    if res['results']:
        print("First result title:", res['results'][0]['title'])
except Exception as e:
    print("Search endpoint failed:", e)
