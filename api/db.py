"""
api/db.py
=========
Shared SQLite connection helpers + one-time, idempotent schema maintenance.

Kept separate from ``api/main.py`` so routers can import it without circular
imports.
"""

from __future__ import annotations

import logging
import os
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path

logger = logging.getLogger("scholarinsyt.db")

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.environ.get("DB_PATH", str(ROOT / "database" / "bau_research.db")))

_wal_lock = threading.Lock()
_wal_initialized = False


@contextmanager
def get_db():
    global _wal_initialized
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    if not _wal_initialized:
        with _wal_lock:
            if not _wal_initialized:
                try:
                    conn.execute("PRAGMA journal_mode=WAL")
                except sqlite3.OperationalError as exc:  # read-only media
                    logger.warning("Could not enable WAL mode: %s", exc)
                _wal_initialized = True
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=10000")
    conn.execute("PRAGMA cache_size=-32768")
    conn.execute("PRAGMA temp_store=MEMORY")
    conn.execute("PRAGMA synchronous=NORMAL")
    try:
        yield conn
    finally:
        conn.close()


def row_to_dict(row) -> dict:
    return dict(row) if row else {}


def rows_to_list(rows) -> list:
    return [dict(r) for r in rows]


# Indexes the query layer relies on.  The shipped database only had indexes on
# the *old* commercialization table, so every filter on the live table (and
# every method lookup) was a full scan.
_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_opps_type ON commercialization_opps(type)",
    "CREATE INDEX IF NOT EXISTS idx_opps_feasibility ON commercialization_opps(feasibility)",
    "CREATE INDEX IF NOT EXISTS idx_opps_impact ON commercialization_opps(impact)",
    "CREATE INDEX IF NOT EXISTS idx_sm_method ON statistical_methods(method_name)",
    "CREATE INDEX IF NOT EXISTS idx_sm_category_method ON statistical_methods(category, method_name)",
    "CREATE INDEX IF NOT EXISTS idx_funding_funder ON funding_opportunities(funder_name)",
    "CREATE INDEX IF NOT EXISTS idx_paper_kw_kw ON paper_keywords(keyword_id)",
    "CREATE INDEX IF NOT EXISTS idx_rim_opp ON research_idea_mappings(opp_id)",
    "CREATE INDEX IF NOT EXISTS idx_matrix_cells_matrix ON matrix_cells(matrix_id)",
    "CREATE INDEX IF NOT EXISTS idx_project_notes_project ON project_notes(project_id)",
    "CREATE INDEX IF NOT EXISTS idx_library_papers_project ON library_papers(project_id)",
]

DEFAULT_PROJECT_ID = "default_project"


def ensure_schema() -> None:
    """Idempotent maintenance run once at API start-up (safe on read-only DBs)."""
    if not DB_PATH.exists():
        logger.error("Database not found at %s", DB_PATH)
        return
    try:
        with get_db() as db:
            existing = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            for stmt in _INDEXES:
                table = stmt.split(" ON ")[1].split("(")[0].strip()
                if table in existing:
                    db.execute(stmt)

            # The "Default Project" was historically created with an empty-string
            # primary key, which collides with the `/api/projects/` list route
            # and can never be opened.  Re-key it (and its children) once.
            if "projects" in existing:
                has_blank = db.execute("SELECT 1 FROM projects WHERE id = ''").fetchone()
                if has_blank:
                    db.execute("PRAGMA foreign_keys=OFF")
                    db.execute(
                        "INSERT OR IGNORE INTO projects (id, title, research_topic, created_at, updated_at) "
                        "SELECT ?, title, research_topic, created_at, updated_at FROM projects WHERE id = ''",
                        (DEFAULT_PROJECT_ID,),
                    )
                    for table in ("matrices", "library_papers", "project_notes"):
                        if table in existing:
                            db.execute(f"UPDATE {table} SET project_id = ? WHERE project_id = ''", (DEFAULT_PROJECT_ID,))
                    db.execute("DELETE FROM projects WHERE id = ''")
                    db.execute("PRAGMA foreign_keys=ON")
            # Full-text index for business-idea search (LIKE over 155k rows x 3
            # columns took ~2s per query).  External-content FTS5 + triggers
            # keep it in sync with merges/inserts.
            if "commercialization_opps" in existing and "opps_fts" not in existing:
                db.executescript("""
                    CREATE VIRTUAL TABLE opps_fts USING fts5(
                        idea, target_customers, revenue_model, tech_stack,
                        content='commercialization_opps', content_rowid='id'
                    );
                    INSERT INTO opps_fts(opps_fts) VALUES ('rebuild');
                    CREATE TRIGGER IF NOT EXISTS opps_fts_ai AFTER INSERT ON commercialization_opps BEGIN
                        INSERT INTO opps_fts(rowid, idea, target_customers, revenue_model, tech_stack)
                        VALUES (new.id, new.idea, new.target_customers, new.revenue_model, new.tech_stack);
                    END;
                    CREATE TRIGGER IF NOT EXISTS opps_fts_ad AFTER DELETE ON commercialization_opps BEGIN
                        INSERT INTO opps_fts(opps_fts, rowid, idea, target_customers, revenue_model, tech_stack)
                        VALUES ('delete', old.id, old.idea, old.target_customers, old.revenue_model, old.tech_stack);
                    END;
                    CREATE TRIGGER IF NOT EXISTS opps_fts_au AFTER UPDATE ON commercialization_opps BEGIN
                        INSERT INTO opps_fts(opps_fts, rowid, idea, target_customers, revenue_model, tech_stack)
                        VALUES ('delete', old.id, old.idea, old.target_customers, old.revenue_model, old.tech_stack);
                        INSERT INTO opps_fts(rowid, idea, target_customers, revenue_model, tech_stack)
                        VALUES (new.id, new.idea, new.target_customers, new.revenue_model, new.tech_stack);
                    END;
                """)
                logger.info("Built opps_fts full-text index")
            db.commit()
            try:
                db.execute("PRAGMA optimize")
            except sqlite3.DatabaseError:
                pass
    except sqlite3.OperationalError as exc:
        # Read-only deployments still work; queries are just slower.
        logger.warning("Schema maintenance skipped: %s", exc)


_table_cache: dict = {}


def table_exists(name: str) -> bool:
    """Cached sqlite_master lookup (schema only changes at start-up)."""
    if name not in _table_cache:
        with get_db() as db:
            _table_cache[name] = db.execute(
                "SELECT 1 FROM sqlite_master WHERE name = ?", (name,)
            ).fetchone() is not None
    return _table_cache[name]
