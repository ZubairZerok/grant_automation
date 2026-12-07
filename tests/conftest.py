import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DB = ROOT / "database" / "bau_research.db"


def _db_available() -> bool:
    # The real DB is a Git LFS object; a pointer file is ~130 bytes.
    return DB.exists() and DB.stat().st_size > 1_000_000


requires_db = pytest.mark.skipif(not _db_available(), reason="database/bau_research.db not pulled (git lfs pull)")


@pytest.fixture(scope="session")
def client():
    if not _db_available():
        pytest.skip("database not available")
    from fastapi.testclient import TestClient
    from api.main import app

    with TestClient(app) as c:
        from api.agrotech import store
        store.wait(120)
        yield c
