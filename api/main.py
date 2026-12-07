"""
api/main.py
===========
FastAPI backend for the BAU Research Intelligence SaaS.
Run: uvicorn api.main:app --reload --port 8000
"""

import json
import sqlite3
import csv
import io
import re
from pathlib import Path
from datetime import date
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Query, HTTPException, Request, Depends, Header
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import sys
import os

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from api.rate_limiter import limiter
from api.auth import require_api_key
from api.cache import get_or_compute
from api.db import DB_PATH, get_db, row_to_dict, rows_to_list, ensure_schema, table_exists, DEFAULT_PROJECT_ID  # noqa: F401 (re-exported)

API_SECRET_KEY = os.environ.get("API_SECRET_KEY")
CORS_ORIGINS_ENV = os.environ.get("CORS_ORIGINS")

# Upper bound for year filters — current year + 1 so papers dated to the
# upcoming year (common for early-access / in-press articles) aren't dropped.
YEAR_CEILING = date.today().year + 1

# Aggregate endpoints are cached for this long (seconds).  The corpus only
# changes when offline pipelines run, so a few minutes of staleness is fine.
AGG_TTL = float(os.environ.get("AGG_CACHE_TTL", "600"))

# Portable "first N authors in byline order" — an ordered group_concat aggregate
# needs SQLite >= 3.44, but the python:3.11 Docker/Render images ship 3.40,
# where it is a hard syntax error.
AUTHORS_SUBQUERY = (
    "(SELECT GROUP_CONCAT(name, ', ') FROM ("
    "SELECT a2.name FROM paper_authors pa2 JOIN authors a2 ON pa2.author_id = a2.id "
    "WHERE pa2.paper_id = p.id ORDER BY pa2.position LIMIT {n}))"
)


def authors_sql(n: int = 5) -> str:
    return AUTHORS_SUBQUERY.format(n=int(n))


def fts_query(raw: str) -> str:
    """Turn free text into a safe FTS5 query.

    Each word is quoted, so FTS operators typed by users (``OR``, ``NOT``,
    ``NEAR``, ``*``, quotes, parentheses) are matched literally instead of
    raising syntax errors or silently changing the query.  The final word gets
    a prefix wildcard so partially typed words still match.
    """
    words = re.findall(r"\w+", raw or "")[:12]
    if not words:
        return ""
    quoted = [f'"{w}"' for w in words]
    if len(words[-1]) >= 3:
        quoted[-1] = quoted[-1] + "*"
    return " AND ".join(quoted)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_schema()
    from api.agrotech import start_loading
    start_loading()
    yield


app = FastAPI(title="ScholarInsyt Research Intelligence API", version="1.1.0", lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=2048)

allowed_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
    "http://localhost:3002",
    "http://127.0.0.1:3002",
]
allow_creds = True
if CORS_ORIGINS_ENV:
    if CORS_ORIGINS_ENV.strip() == "*":
        allowed_origins = ["*"]
        allow_creds = False
    else:
        for o in CORS_ORIGINS_ENV.split(","):
            if o.strip() and o.strip() not in allowed_origins:
                allowed_origins.append(o.strip())

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=allow_creds,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


def method_slug(name: str) -> str:
    """Convert a method/tool name to a URL-safe slug."""
    s = (name or "").lower().strip()
    s = re.sub(r'[^a-z0-9]+', '-', s)
    s = s.strip('-')
    return s


def _method_slug_index() -> dict:
    """slug -> (canonical method name, category); cached (was a full scan per request)."""
    def compute():
        with get_db() as db:
            index = {}
            for name, category, _cnt in db.execute(
                "SELECT method_name, category, COUNT(*) AS c FROM statistical_methods "
                "WHERE method_name IS NOT NULL AND method_name != '' "
                "GROUP BY method_name, category ORDER BY c DESC"
            ):
                index.setdefault(method_slug(name), (name, category))
            return index
    return get_or_compute(("method_slug_index",), AGG_TTL, compute)


from api.matrices import router as matrices_router  # noqa: E402
from api.agrotech import router as agrotech_router  # noqa: E402
app.include_router(matrices_router)
app.include_router(agrotech_router)

# ─── Dashboard ────────────────────────────────────────────────────────


def _core_stats(db) -> dict:
    total_papers = db.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    total_citations = db.execute("SELECT SUM(citations) FROM papers").fetchone()[0] or 0
    # Only count institution-linked scholars and BAU faculty (exclude foreign co-authors)
    total_authors = db.execute("""
        SELECT COUNT(*) FROM (
            SELECT CAST(id AS TEXT) FROM authors WHERE is_bau_faculty = 1
            UNION
            SELECT author_id FROM author_institutions ai
            JOIN institutions i ON i.slug = ai.institution_slug
        )
    """).fetchone()[0]
    total_topics = db.execute("SELECT COUNT(*) FROM topics").fetchone()[0]
    total_biz_ideas = db.execute("SELECT COUNT(*) FROM commercialization_opps").fetchone()[0]
    total_saas = db.execute("SELECT COUNT(*) FROM commercialization_opps WHERE type = 'SaaS platform'").fetchone()[0]
    # Count gaps directly from all papers (topic_stats only covers topic-pipeline papers)
    total_gaps = db.execute("""
        SELECT SUM(json_array_length(research_gaps))
        FROM papers
        WHERE research_gaps IS NOT NULL AND research_gaps != '[]' AND research_gaps != 'null'
          AND json_valid(research_gaps)
    """).fetchone()[0] or 0
    total_institutions = db.execute("SELECT COUNT(*) FROM institutions").fetchone()[0]
    return {
        "total_papers": total_papers,
        "total_citations": total_citations,
        "total_authors": total_authors,
        "total_topics": total_topics,
        "total_biz_ideas": total_biz_ideas,
        "total_saas_ideas": total_saas,
        "total_gaps": total_gaps,
        "total_institutions": total_institutions,
        "avg_citations": round(total_citations / total_papers, 1) if total_papers else 0,
    }


@app.get("/api/stats/global")
def global_stats():
    def compute():
        with get_db() as db:
            return _core_stats(db)
    return get_or_compute(("global_stats",), AGG_TTL, compute)


@app.get("/api/dashboard")
def dashboard():
    return get_or_compute(("dashboard",), AGG_TTL, _compute_dashboard)


def _compute_dashboard():
    with get_db() as db:
        stats = _core_stats(db)

        # Publications per year
        yearly = db.execute("""
            SELECT year, COUNT(*) as count
            FROM papers WHERE year IS NOT NULL AND year >= 1990 AND year <= ?
            GROUP BY year ORDER BY year
        """, (YEAR_CEILING,)).fetchall()

        # Top cited papers
        top_papers = db.execute("""
            SELECT p.id, p.title, p.year, p.journal, p.citations, p.topic_slug,
                   """ + authors_sql(5) + """ as authors
            FROM papers p
            WHERE p.citations IS NOT NULL
            ORDER BY p.citations DESC LIMIT 6
        """).fetchall()

        # Top topics by papers
        top_topics = db.execute("""
            SELECT t.slug, t.name, t.group_code,
                   COUNT(p.id) AS total_papers,
                   COALESCE(SUM(p.citations), 0) AS total_citations,
                   ROUND(COALESCE(CAST(SUM(p.citations) AS REAL) / NULLIF(COUNT(p.id), 0), 0), 2) AS avg_citations
            FROM topics t
            JOIN papers p ON p.topic_slug = t.slug
            GROUP BY t.slug
            ORDER BY total_papers DESC LIMIT 8
        """).fetchall()

        # Opp types breakdown
        opp_types = db.execute("""
            SELECT type, COUNT(*) as count FROM commercialization_opps
            WHERE type != '' GROUP BY type ORDER BY count DESC
        """).fetchall()

        # Top scholars
        top_scholars = db.execute("""
            SELECT a.id, a.name, ss.total_papers, ss.total_citations, ss.h_index, ss.topic_count
            FROM scholar_stats ss
            JOIN authors a ON ss.author_id = a.id
            ORDER BY ss.total_citations DESC LIMIT 8
        """).fetchall()

        # Top institutions by paper count
        top_institutions = db.execute("""
            SELECT i.slug, i.name, COUNT(DISTINCT pi.paper_id) as total_papers,
                   COALESCE(SUM(p.citations), 0) as total_citations
            FROM institutions i
            LEFT JOIN paper_institutions pi ON i.slug = pi.institution_slug
            LEFT JOIN papers p ON pi.paper_id = p.id
            GROUP BY i.slug
            ORDER BY total_papers DESC LIMIT 8
        """).fetchall()

        return {
            "stats": stats,
            "yearly_publications": rows_to_list(yearly),
            "top_papers": rows_to_list(top_papers),
            "top_topics": rows_to_list(top_topics),
            "opp_types": rows_to_list(opp_types),
            "top_scholars": rows_to_list(top_scholars),
            "top_institutions": rows_to_list(top_institutions),
        }




def _paper_filters(topic: str, institution: str, funder: str, author: str, year_from: int, year_to: int,
                   min_citations: int, work_type: str, is_peer_reviewed: str, q: str = "",
                   use_fts: bool = True):
    """Shared WHERE clause for search + CSV export. Returns (sql, params)."""
    clauses, params = [], []
    if topic:
        clauses.append("p.topic_slug = ?"); params.append(topic)
    if institution:
        clauses.append("p.id IN (SELECT paper_id FROM paper_institutions WHERE institution_slug = ?)"); params.append(institution)
    if funder:
        clauses.append("p.id IN (SELECT paper_id FROM funding_opportunities WHERE funder_name = ?)"); params.append(funder)
    author = (author or "").strip()
    if author:
        clauses.append("p.id IN (SELECT pa3.paper_id FROM paper_authors pa3 JOIN authors a3 ON pa3.author_id = a3.id WHERE a3.name LIKE ?)")
        params.append(f"%{author}%")
    clauses.append("(p.year IS NULL OR (p.year >= ? AND p.year <= ?))"); params.extend([year_from, year_to])
    if min_citations:
        clauses.append("COALESCE(p.citations, 0) >= ?"); params.append(min_citations)
    if work_type:
        clauses.append("p.work_type = ?"); params.append(work_type)
    if is_peer_reviewed != "":
        clauses.append("p.is_peer_reviewed = ?"); params.append(is_peer_reviewed)
    raw_q = (q or "").strip()
    if raw_q:
        match = fts_query(raw_q)
        if use_fts and match:
            clauses.append("(p.id IN (SELECT id FROM papers_fts WHERE papers_fts MATCH ?) OR p.title LIKE ?)")
            params.extend([match, f"%{raw_q}%"])
        else:
            clauses.append("p.title LIKE ?"); params.append(f"%{raw_q}%")
    return " WHERE " + " AND ".join(clauses), params


SEARCH_SORTS = {
    "citations": "COALESCE(p.citations, 0) DESC, p.year DESC",
    "newest": "COALESCE(p.year, 0) DESC, COALESCE(p.citations, 0) DESC",
    "oldest": "COALESCE(p.year, 9999) ASC, COALESCE(p.citations, 0) DESC",
    "title": "p.title COLLATE NOCASE ASC",
}


@app.get("/api/search")
def search(
    q: str = Query("", max_length=300),
    topic: str = Query(""),
    institution: str = Query(""),
    funder: str = Query(""),
    author: str = Query(""),
    year_from: int = Query(1990, ge=1800, le=2100),
    year_to: int = Query(YEAR_CEILING, ge=1800, le=2100),
    min_citations: int = Query(0, ge=0),
    work_type: str = Query(""),
    is_peer_reviewed: str = Query(""),
    sort: str = Query("citations", pattern="^(relevance|citations|newest|oldest|title)$"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0, le=100000),
):
    columns = f"""
        SELECT p.id, p.title, p.year, p.journal, p.doi, p.citations,
               p.topic_slug, p.summary, p.bangladesh_context,
               p.work_type, p.is_peer_reviewed, p.open_access_status,
               {authors_sql(5)} as authors
    """
    match = fts_query(q) if q.strip() else ""
    args = (topic, institution, funder, author, year_from, year_to, min_citations, work_type, is_peer_reviewed, q)
    with get_db() as db:
        for use_fts in (True, False):
            where, params = _paper_filters(*args, use_fts=use_fts)
            if sort == "relevance" and match and use_fts:
                # BM25 (title weighted 10x) for full-text hits; title-LIKE-only
                # hits rank after them, citations break ties.
                # MATERIALIZED stops SQLite re-running the FTS query per row
                # (4.8 s -> 0.06 s for broad terms); needs SQLite >= 3.35.
                cte = ("WITH r AS MATERIALIZED (SELECT rowid AS fts_rowid, "
                       "bm25(papers_fts, 0, 10.0, 2.0, 1.0, 1.0, 1.0, 1.0) AS fts_rank "
                       "FROM papers_fts WHERE papers_fts MATCH ?) ")
                order_by = "COALESCE(r.fts_rank, 0) ASC, COALESCE(p.citations, 0) DESC"
                sql = cte + columns + " FROM papers p LEFT JOIN r ON r.fts_rowid = p.rowid" + where
                sql_params = [match] + params
            else:
                order_by = SEARCH_SORTS.get(sort, SEARCH_SORTS["citations"])
                sql, sql_params = columns + " FROM papers p" + where, params
            try:
                rows = db.execute(sql + f" ORDER BY {order_by} LIMIT ? OFFSET ?", sql_params + [limit, offset]).fetchall()
                total = db.execute("SELECT COUNT(*) FROM papers p" + where, params).fetchone()[0]
                break
            except sqlite3.OperationalError:
                if not use_fts:
                    raise
        return {"total": total, "results": rows_to_list(rows), "limit": limit, "offset": offset}


@app.get("/api/export/papers")
def export_papers(
    request: Request,
    q: str = Query("", max_length=300),
    topic: str = Query(""),
    institution: str = Query(""),
    funder: str = Query(""),
    author: str = Query(""),
    year_from: int = Query(1990, ge=1800, le=2100),
    year_to: int = Query(YEAR_CEILING, ge=1800, le=2100),
    min_citations: int = Query(0, ge=0),
    work_type: str = Query(""),
    is_peer_reviewed: str = Query(""),
    sort: str = Query("citations"),
):
    """Exports papers matching search criteria as a streaming CSV file with chunked generation."""
    limiter.check(request, "export_papers", max_requests=30, window_seconds=60)
    order_by = SEARCH_SORTS.get(sort, SEARCH_SORTS["citations"])
    select = f"""
        SELECT p.id, p.title, p.year, p.journal, p.doi, p.citations,
               p.topic_slug, p.work_type, p.is_peer_reviewed, p.open_access_status,
               {authors_sql(5)} as authors
        FROM papers p
    """
    args = (topic, institution, funder, author, year_from, year_to, min_citations, work_type, is_peer_reviewed, q)

    def csv_generator():
        header_buf = io.StringIO()
        csv.writer(header_buf).writerow(["ID", "Title", "Year", "Journal", "DOI", "Citations", "Topic", "Work Type", "Peer Reviewed", "Open Access", "Authors"])
        yield "\ufeff" + header_buf.getvalue()

        with get_db() as db:
            cursor = None
            for use_fts in (True, False):
                where, params = _paper_filters(*args, use_fts=use_fts)
                try:
                    cursor = db.execute(select + where + f" ORDER BY {order_by}", params)
                    break
                except sqlite3.OperationalError:
                    if not use_fts:
                        raise
            while True:
                rows = cursor.fetchmany(500)
                if not rows:
                    break
                batch_buf = io.StringIO()
                batch_writer = csv.writer(batch_buf)
                for row in rows:
                    batch_writer.writerow([
                        row["id"], row["title"], row["year"], row["journal"], row["doi"],
                        row["citations"], row["topic_slug"], row["work_type"],
                        row["is_peer_reviewed"], row["open_access_status"], row["authors"]
                    ])
                yield batch_buf.getvalue()

    return StreamingResponse(
        csv_generator(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=scholarinsyt_papers_export.csv"}
    )


def _json_list(raw) -> list:
    """Parse a JSON array column defensively (malformed rows must not 500)."""
    if not raw:
        return []
    try:
        val = json.loads(raw)
    except (TypeError, ValueError):
        return [raw] if isinstance(raw, str) and raw.strip() not in ("", "null", "[]") else []
    if isinstance(val, list):
        return [v for v in val if v not in (None, "")]
    return [val] if val else []


# ─── Paper detail ─────────────────────────────────────────────────────

@app.get("/api/papers/{paper_id:path}")
def paper_detail(paper_id: str):
    with get_db() as db:
        paper = db.execute("SELECT * FROM papers WHERE id=?", (paper_id,)).fetchone()
        if not paper:
            raise HTTPException(404, "Paper not found")
        d = row_to_dict(paper)
        d["findings"] = _json_list(d.get("findings"))
        d["research_gaps"] = _json_list(d.get("research_gaps"))

        d["authors"] = rows_to_list(db.execute("""
            SELECT a.id, a.name FROM paper_authors pa JOIN authors a ON pa.author_id = a.id
            WHERE pa.paper_id = ? ORDER BY pa.position
        """, (paper_id,)).fetchall())

        d["institutions"] = rows_to_list(db.execute("""
            SELECT i.slug, i.name FROM paper_institutions pi JOIN institutions i ON i.slug = pi.institution_slug
            WHERE pi.paper_id = ?
        """, (paper_id,)).fetchall())

        topic = db.execute("SELECT name FROM topics WHERE slug = ?", (d.get("topic_slug"),)).fetchone()
        d["topic_name"] = topic[0] if topic else None

        d["commercialization_opportunities"] = rows_to_list(db.execute(
            "SELECT co.* FROM commercialization_opps co JOIN commercialization_opp_papers cop ON co.id = cop.opp_id WHERE cop.paper_id=?", (paper_id,)
        ).fetchall())

        d["funding_opportunities"] = [r[0] for r in db.execute(
            "SELECT funder_name FROM funding_opportunities WHERE paper_id=?", (paper_id,)
        ).fetchall()]

        d["customer_segments"] = [r[0] for r in db.execute(
            "SELECT description FROM customer_segments WHERE paper_id=?", (paper_id,)
        ).fetchall()]

        return d


# ─── Institutions ─────────────────────────────────────────────────────

@app.get("/api/institutions")
def institutions():
    return get_or_compute(("institutions",), AGG_TTL, _compute_institutions)


def _compute_institutions():
    with get_db() as db:
        query = """
        WITH inst_papers AS (
            SELECT pi.institution_slug, p.id as paper_id, p.citations, p.topic_slug, p.year
            FROM paper_institutions pi
            JOIN papers p ON pi.paper_id = p.id
        ),
        inst_stats AS (
            SELECT institution_slug,
                   COUNT(DISTINCT paper_id) as total_papers,
                   SUM(citations) as total_citations,
                   COUNT(DISTINCT topic_slug) as topic_count,
                   SUM(CASE WHEN year >= 2021 THEN 1 ELSE 0 END) as recent_papers,
                   SUM(CASE WHEN year >= 2016 AND year < 2021 THEN 1 ELSE 0 END) as prior_papers
            FROM (SELECT DISTINCT institution_slug, paper_id, citations, topic_slug, year FROM inst_papers)
            GROUP BY institution_slug
        ),
        inst_authors AS (
            SELECT pi.institution_slug, COUNT(DISTINCT pa.author_id) as researcher_count
            FROM paper_institutions pi
            JOIN paper_authors pa ON pi.paper_id = pa.paper_id
            GROUP BY pi.institution_slug
        ),
        inst_opps AS (
            SELECT pi.institution_slug, COUNT(DISTINCT co.id) as total_opportunities
            FROM paper_institutions pi
            JOIN commercialization_opp_papers cop ON pi.paper_id = cop.paper_id
            JOIN commercialization_opps co ON cop.opp_id = co.id
            GROUP BY pi.institution_slug
        )
        SELECT i.slug, i.name, i.ror, i.query, i.type,
               COALESCE(s.total_papers, 0) as total_papers,
               COALESCE(s.total_citations, 0) as total_citations,
               COALESCE(o.total_opportunities, 0) as total_opportunities,
               COALESCE(s.topic_count, 0) as topic_count,
               COALESCE(a.researcher_count, 0) as researcher_count,
               COALESCE(s.recent_papers, 0) as recent_papers,
               COALESCE(s.prior_papers, 0) as prior_papers
        FROM institutions i
        LEFT JOIN inst_stats s ON i.slug = s.institution_slug
        LEFT JOIN inst_authors a ON i.slug = a.institution_slug
        LEFT JOIN inst_opps o ON i.slug = o.institution_slug
        ORDER BY total_papers DESC
        """
        rows = db.execute(query).fetchall()
        return rows_to_list(rows)


@app.get("/api/institutions/{slug}")
def institution_detail(slug: str):
    with get_db() as db:
        if not db.execute("SELECT 1 FROM institutions WHERE slug=?", (slug,)).fetchone():
            raise HTTPException(404, "Institution not found")
    return get_or_compute(("institution_detail", slug), AGG_TTL, lambda: _compute_institution_detail(slug))


def _compute_institution_detail(slug: str):
    with get_db() as db:
        d = row_to_dict(db.execute("SELECT * FROM institutions WHERE slug=?", (slug,)).fetchone())

        stats = db.execute("""
            SELECT COUNT(DISTINCT p.id) as total_papers,
                   COALESCE(SUM(p.citations), 0) as total_citations,
                   COUNT(DISTINCT p.topic_slug) as topic_count
            FROM paper_institutions pi
            JOIN papers p ON pi.paper_id = p.id
            WHERE pi.institution_slug = ?
        """, (slug,)).fetchone()
        d.update(row_to_dict(stats))
        d["total_opportunities"] = db.execute("""
            SELECT COUNT(DISTINCT cop.opp_id)
            FROM paper_institutions pi
            JOIN commercialization_opp_papers cop ON cop.paper_id = pi.paper_id
            WHERE pi.institution_slug = ?
        """, (slug,)).fetchone()[0]
        d["researcher_count"] = db.execute("""
            SELECT COUNT(DISTINCT pa.author_id)
            FROM paper_institutions pi JOIN paper_authors pa ON pa.paper_id = pi.paper_id
            WHERE pi.institution_slug = ?
        """, (slug,)).fetchone()[0]

        d["yearly"] = rows_to_list(db.execute("""
            SELECT p.year, COUNT(*) as count
            FROM paper_institutions pi
            JOIN papers p ON pi.paper_id = p.id
            WHERE pi.institution_slug = ? AND p.year IS NOT NULL AND p.year >= 1990 AND p.year <= ?
            GROUP BY p.year ORDER BY p.year
        """, (slug, YEAR_CEILING)).fetchall())

        d["topics"] = rows_to_list(db.execute("""
            SELECT p.topic_slug as slug, t.name, COUNT(*) as total_papers, COALESCE(SUM(p.citations), 0) as total_citations
            FROM paper_institutions pi
            JOIN papers p ON pi.paper_id = p.id
            LEFT JOIN topics t ON p.topic_slug = t.slug
            WHERE pi.institution_slug = ? AND p.topic_slug IS NOT NULL
            GROUP BY p.topic_slug
            ORDER BY total_papers DESC LIMIT 12
        """, (slug,)).fetchall())

        d["top_scholars"] = rows_to_list(db.execute("""
            SELECT a.id, a.name, COUNT(DISTINCT pi.paper_id) as inst_papers, COALESCE(SUM(p.citations), 0) as inst_citations,
                   ss.total_papers, ss.total_citations, ss.h_index
            FROM paper_institutions pi
            JOIN papers p ON pi.paper_id = p.id
            JOIN paper_authors pa ON p.id = pa.paper_id
            JOIN authors a ON pa.author_id = a.id
            LEFT JOIN scholar_stats ss ON a.id = ss.author_id
            WHERE pi.institution_slug = ?
            GROUP BY a.id
            ORDER BY inst_citations DESC LIMIT 12
        """, (slug,)).fetchall())

        d["business_opps"] = rows_to_list(db.execute("""
            SELECT co.id, co.type, co.idea, co.feasibility, co.impact, p.title as paper_title, p.id as paper_id
            FROM paper_institutions pi
            JOIN papers p ON pi.paper_id = p.id
            JOIN commercialization_opp_papers cop ON p.id = cop.paper_id
            JOIN commercialization_opps co ON cop.opp_id = co.id
            WHERE pi.institution_slug = ?
            ORDER BY co.feasibility = 'High' DESC, co.impact = 'High' DESC, p.citations DESC
            LIMIT 24
        """, (slug,)).fetchall())

        d["papers"] = rows_to_list(db.execute(f"""
            SELECT p.id, p.title, p.year, p.citations, p.journal, p.summary, {authors_sql(5)} as authors
            FROM paper_institutions pi
            JOIN papers p ON pi.paper_id = p.id
            WHERE pi.institution_slug = ?
            ORDER BY p.citations DESC LIMIT 25
        """, (slug,)).fetchall())
        d["papers_total"] = d.get("total_papers") or 0
        return d


@app.get("/api/institutions/{slug}/papers")
def institution_papers(
    slug: str,
    q: str = Query("", max_length=200),
    sort: str = Query("citations"),
    limit: int = Query(25, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """Paginated research corpus of one institution (the detail payload only carries the top 25)."""
    order_by = SEARCH_SORTS.get(sort, SEARCH_SORTS["citations"])
    with get_db() as db:
        if not db.execute("SELECT 1 FROM institutions WHERE slug=?", (slug,)).fetchone():
            raise HTTPException(404, "Institution not found")
        where = "WHERE pi.institution_slug = ?"
        params: list = [slug]
        if q.strip():
            where += " AND p.title LIKE ?"
            params.append(f"%{q.strip()}%")
        total = db.execute(f"SELECT COUNT(*) FROM paper_institutions pi JOIN papers p ON p.id = pi.paper_id {where}", params).fetchone()[0]
        rows = db.execute(f"""
            SELECT p.id, p.title, p.year, p.citations, p.journal, p.summary, {authors_sql(5)} as authors
            FROM paper_institutions pi JOIN papers p ON p.id = pi.paper_id
            {where}
            ORDER BY {order_by} LIMIT ? OFFSET ?
        """, params + [limit, offset]).fetchall()
        return {"total": total, "results": rows_to_list(rows), "limit": limit, "offset": offset}


# ─── Topics ───────────────────────────────────────────────────────────

@app.get("/api/topics")
def topics():
    return get_or_compute(("topics",), AGG_TTL, _compute_topics)


def _compute_topics():
    with get_db() as db:
        # Compute all stats LIVE from the papers table (topic_stats is a stale
        # cache that misses institute-pipeline papers).  Aggregates are built
        # once in CTEs: per-topic correlated subqueries took ~10s in total.
        rows = db.execute("""
            WITH paper_agg AS (
                SELECT topic_slug,
                       COUNT(*) AS total_papers,
                       COALESCE(SUM(citations), 0) AS total_citations,
                       MIN(year) AS year_min,
                       MAX(year) AS year_max,
                       COALESCE(SUM(CASE WHEN research_gaps IS NOT NULL
                                          AND research_gaps NOT IN ('[]', 'null', '')
                                          AND json_valid(research_gaps)
                                     THEN json_array_length(research_gaps) ELSE 0 END), 0) AS gap_count
                FROM papers WHERE topic_slug IS NOT NULL
                GROUP BY topic_slug
            ),
            biz AS (
                SELECT p.topic_slug,
                       COUNT(*) AS biz_idea_count,
                       SUM(CASE WHEN co.type = 'SaaS platform' THEN 1 ELSE 0 END) AS saas_idea_count
                FROM commercialization_opp_papers cop
                JOIN papers p ON p.id = cop.paper_id
                JOIN commercialization_opps co ON co.id = cop.opp_id
                WHERE p.topic_slug IS NOT NULL
                GROUP BY p.topic_slug
            )
            SELECT t.slug, t.name, t.group_code,
                   COALESCE(pa.total_papers, 0) AS total_papers,
                   COALESCE(pa.total_citations, 0) AS total_citations,
                   ROUND(COALESCE(CAST(pa.total_citations AS REAL) / NULLIF(pa.total_papers, 0), 0), 2) AS avg_citations,
                   pa.year_min, pa.year_max,
                   COALESCE(pa.gap_count, 0) AS gap_count,
                   COALESCE(b.biz_idea_count, 0) AS biz_idea_count,
                   COALESCE(b.saas_idea_count, 0) AS saas_idea_count
            FROM topics t
            LEFT JOIN paper_agg pa ON pa.topic_slug = t.slug
            LEFT JOIN biz b ON b.topic_slug = t.slug
            ORDER BY total_papers DESC
        """).fetchall()

        # Get top institutions per topic (computed from actual paper-institution links)
        top_inst_query = db.execute("""
            SELECT p.topic_slug, pi.institution_slug, i.name, COUNT(pi.paper_id) as count
            FROM papers p
            JOIN paper_institutions pi ON p.id = pi.paper_id
            JOIN institutions i ON pi.institution_slug = i.slug
            WHERE p.topic_slug IS NOT NULL
            GROUP BY p.topic_slug, pi.institution_slug
            ORDER BY p.topic_slug, count DESC
        """).fetchall()

        inst_by_topic = {}
        for r in top_inst_query:
            tslug = r["topic_slug"]
            if tslug not in inst_by_topic:
                inst_by_topic[tslug] = []
            if len(inst_by_topic[tslug]) < 5:
                inst_by_topic[tslug].append({
                    "slug": r["institution_slug"],
                    "name": r["name"],
                    "count": r["count"]
                })

        results = rows_to_list(rows)
        for r in results:
            r["top_institutions"] = inst_by_topic.get(r["slug"], [])

        return results


@app.get("/api/topics/{slug}")
def topic_detail(slug: str):
    with get_db() as db:
        if not db.execute("SELECT 1 FROM topics WHERE slug = ?", (slug,)).fetchone():
            raise HTTPException(404, "Topic not found")
    return get_or_compute(("topic_detail", slug), AGG_TTL, lambda: _compute_topic_detail(slug))


TOPIC_GAP_LIMIT = 120


def _compute_topic_detail(slug: str):
    with get_db() as db:
        topic = db.execute("SELECT * FROM topics WHERE slug = ?", (slug,)).fetchone()
        d = row_to_dict(topic)

        # Compute live stats from actual papers table (topic_stats is a stale cache)
        live_stats = db.execute("""
            SELECT
                COUNT(p.id) AS total_papers,
                COALESCE(SUM(p.citations), 0) AS total_citations,
                ROUND(COALESCE(CAST(SUM(p.citations) AS REAL) / NULLIF(COUNT(p.id), 0), 0), 2) AS avg_citations,
                MIN(p.year) AS year_min,
                MAX(p.year) AS year_max,
                COALESCE(SUM(
                    CASE WHEN p.research_gaps IS NOT NULL
                              AND p.research_gaps NOT IN ('[]', 'null', '')
                              AND json_valid(p.research_gaps)
                         THEN json_array_length(p.research_gaps) ELSE 0 END
                ), 0) AS gap_count,
                (SELECT COUNT(*) FROM commercialization_opp_papers cop
                 JOIN papers cp ON cop.paper_id = cp.id
                 WHERE cp.topic_slug = ?) AS biz_idea_count
            FROM papers p
            WHERE p.topic_slug = ?
        """, (slug, slug)).fetchone()
        if live_stats:
            d["total_papers"] = live_stats["total_papers"]
            d["total_citations"] = live_stats["total_citations"]
            d["avg_citations"] = live_stats["avg_citations"]
            d["year_min"] = live_stats["year_min"]
            d["year_max"] = live_stats["year_max"]
            d["gap_count"] = live_stats["gap_count"]
            d["biz_idea_count"] = live_stats["biz_idea_count"]

        # Summaries are trimmed: the table only shows a 2-line preview, and full
        # summaries made the payload ~1.7MB for the largest topics.
        d["papers"] = rows_to_list(db.execute(f"""
            SELECT p.id, p.title, p.year, p.citations, p.journal,
                   CASE WHEN LENGTH(p.summary) > 280 THEN SUBSTR(p.summary, 1, 277) || '...' ELSE p.summary END AS summary,
                   p.work_type, p.is_peer_reviewed, p.open_access_status,
                   {authors_sql(5)} as authors,
                   (SELECT GROUP_CONCAT(sm.method_name, '||') FROM statistical_methods sm WHERE sm.paper_id = p.id) as methods
            FROM papers p
            WHERE p.topic_slug = ?
            ORDER BY p.citations DESC
        """, (slug,)).fetchall())

        d["top_authors"] = rows_to_list(db.execute("""
            SELECT a.id, a.name, COUNT(*) as paper_count, SUM(p.citations) as total_citations
            FROM paper_authors pa
            JOIN authors a ON pa.author_id = a.id
            JOIN papers p ON pa.paper_id = p.id
            WHERE p.topic_slug = ?
            GROUP BY a.id ORDER BY total_citations DESC LIMIT 10
        """, (slug,)).fetchall())

        d["top_institutions"] = rows_to_list(db.execute("""
            SELECT i.slug, i.name, COUNT(pi.paper_id) as paper_count
            FROM paper_institutions pi
            JOIN papers p ON pi.paper_id = p.id
            JOIN institutions i ON pi.institution_slug = i.slug
            WHERE p.topic_slug = ?
            GROUP BY i.slug ORDER BY paper_count DESC LIMIT 10
        """, (slug,)).fetchall())

        d["keywords"] = [r[0] for r in db.execute("""
            SELECT k.keyword FROM paper_keywords pk
            JOIN keywords k ON pk.keyword_id = k.id
            JOIN papers p ON pk.paper_id = p.id
            WHERE p.topic_slug = ?
            GROUP BY k.id ORDER BY COUNT(*) DESC LIMIT 30
        """, (slug,)).fetchall()]

        d["yearly"] = rows_to_list(db.execute("""
            SELECT year, COUNT(*) as count FROM papers
            WHERE topic_slug = ? AND year IS NOT NULL
            GROUP BY year ORDER BY year
        """, (slug,)).fetchall())

        # Retrieve tech and methods used in this topic
        d["tech_used"] = rows_to_list(db.execute("""
            SELECT sm.category, sm.method_name, COUNT(*) as count
            FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            WHERE p.topic_slug = ? AND sm.method_name != ''
            GROUP BY sm.category, sm.method_name
            ORDER BY count DESC LIMIT 30
        """, (slug,)).fetchall())

        # Peer review distribution
        peer_stats = db.execute("""
            SELECT 
                SUM(CASE WHEN is_peer_reviewed = 1 THEN 1 ELSE 0 END) as peer_reviewed_count,
                SUM(CASE WHEN is_peer_reviewed = 0 OR is_peer_reviewed IS NULL THEN 1 ELSE 0 END) as non_peer_reviewed_count
            FROM papers WHERE topic_slug = ?
        """, (slug,)).fetchone()
        
        # Open access distribution
        oa_stats = rows_to_list(db.execute("""
            SELECT open_access_status, COUNT(*) as count
            FROM papers WHERE topic_slug = ? AND open_access_status IS NOT NULL AND open_access_status != ''
            GROUP BY open_access_status
        """, (slug,)).fetchall())

        # Top journals
        top_journals = rows_to_list(db.execute("""
            SELECT journal, COUNT(*) as count
            FROM papers WHERE topic_slug = ? AND journal != '' AND journal IS NOT NULL
            GROUP BY journal ORDER BY count DESC LIMIT 5
        """, (slug,)).fetchall())

        # Calculate H-index
        citations = [row["citations"] or 0 for row in d["papers"]]
        citations.sort(reverse=True)
        topic_h_index = 0
        for i, c in enumerate(citations, 1):
            if c >= i:
                topic_h_index = i
            else:
                break

        d["quality_metrics"] = {
            "peer_reviewed_count": peer_stats["peer_reviewed_count"] if peer_stats else 0,
            "non_peer_reviewed_count": peer_stats["non_peer_reviewed_count"] if peer_stats else 0,
            "open_access_distribution": oa_stats,
            "top_journals": top_journals,
            "h_index": topic_h_index,
            "max_citations": max(citations) if citations else 0
        }

        # Business opportunities are no longer shown on this page
        d["business_opps"] = []

        top_gaps_raw = db.execute("""
            SELECT p.id as paper_id, p.title as paper_title, p.research_gaps, p.citations
            FROM papers p
            WHERE p.topic_slug = ? AND p.research_gaps IS NOT NULL AND p.research_gaps != '[]'
            ORDER BY COALESCE(p.citations, 0) DESC
        """, (slug,)).fetchall()

        top_gaps = []
        total_gaps = 0
        for row in top_gaps_raw:
            for g in _json_list(row["research_gaps"]):
                if not isinstance(g, str) or not g.strip():
                    continue
                total_gaps += 1
                if len(top_gaps) < TOPIC_GAP_LIMIT:
                    top_gaps.append({
                        "gap_description": g.strip(),
                        "paper_title": row["paper_title"],
                        "paper_id": row["paper_id"],
                    })

        d["top_gaps"] = top_gaps
        d["gaps_total"] = total_gaps

        return d


# ─── Scholars ─────────────────────────────────────────────────────────

@app.get("/api/scholars")
def scholars(
    sort: str = Query("total_citations"),
    dir: str = Query("desc"),
    limit: int = Query(200, ge=1, le=2000),
    offset: int = Query(0, ge=0),
    search: str = Query("", max_length=200),
    bau_only: int = Query(0, ge=0, le=1),  # 1 = show only BAU faculty
    institution: str = Query(None), # filter by specific institution slug
    topic: str = Query(""), # filter by specific topic slug
):
    SORT_COLUMNS = {
        "total_citations": "ss.total_citations",
        "total_papers": "ss.total_papers",
        "h_index": "ss.h_index",
        "topic_count": "ss.topic_count",
        "affiliation": "affiliation",
        "velocity": "ss.velocity_score",
    }
    sort_col = SORT_COLUMNS.get(sort, "ss.total_citations")
    sort_dir = "ASC" if dir.lower() == "asc" else "DESC"
    
    with get_db() as db:
        # Check if scholar_profiles table exists
        has_profiles = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='scholar_profiles'"
        ).fetchone() is not None

        profile_join = "LEFT JOIN scholar_profiles sp ON ss.author_id = sp.author_id" if has_profiles else ""
        inst_cte = ""

        if has_profiles:
            select_cols = """
                SELECT a.id, a.name, a.is_bau_faculty,
                       ss.total_papers, ss.total_citations,
                       ss.h_index, ss.h_index_5yr, ss.i10_index,
                       ss.commercial_impact_score, ss.topic_count,
                       ss.first_pub_year, ss.last_pub_year, ss.velocity_score,
                       sp.google_scholar_url, sp.is_bau, sp.use_bau_logo,
                       COALESCE(sp.affiliation, inst.institution_name) AS affiliation,
                       sp.photo_url, sp.designation, sp.department, sp.email,
                       sp.orcid_id, sp.research_gate_url, sp.employee_id,
                       inst.institution_slug
            """
        else:
            select_cols = """
                SELECT a.id, a.name, a.is_bau_faculty,
                       ss.total_papers, ss.total_citations,
                       ss.h_index, ss.h_index_5yr, ss.i10_index,
                       ss.commercial_impact_score, ss.topic_count,
                       ss.first_pub_year, ss.last_pub_year, ss.velocity_score,
                       inst.institution_slug, inst.institution_name AS affiliation
            """

        filter_inst = institution if institution and institution != "bau" else ""

        from_clause = f"""
            FROM scholar_stats ss
            JOIN authors a ON ss.author_id = a.id
            LEFT JOIN (
                SELECT ii.author_id, ii.match_slug AS institution_slug, i.name AS institution_name
                FROM (
                    SELECT ai.author_id,
                           COALESCE(
                               MAX(CASE WHEN ai.institution_slug = ? THEN ai.institution_slug END),
                               MAX(CASE WHEN ai.institution_slug = 'bau' THEN 'bau' END),
                               MAX(CASE WHEN ai.is_primary = 1 THEN ai.institution_slug END),
                               MIN(ai.institution_slug)
                           ) AS match_slug
                    FROM author_institutions ai
                    GROUP BY ai.author_id
                ) ii
                JOIN institutions i ON i.slug = ii.match_slug
            ) inst ON inst.author_id = CAST(a.id AS TEXT)
            {profile_join}
        """

        where_clauses = [
            "(a.is_bau_faculty = 1 OR EXISTS (SELECT 1 FROM author_institutions ai_base WHERE ai_base.author_id = CAST(a.id AS TEXT)))"
        ]
        
        # Start params_list with the filter_inst for the CTE above
        params_list = [filter_inst]

        if search.strip():
            s = f"%{search.strip()}%"
            where_clauses.append("(a.name LIKE ? OR inst.institution_name LIKE ?)")
            params_list.extend([s, s])

        if bau_only == 1:
            where_clauses.append("a.is_bau_faculty = 1")

        if institution:
            if institution == "bau":
                where_clauses.append("a.is_bau_faculty = 1")
            else:
                where_clauses.append(
                    "EXISTS (SELECT 1 FROM author_institutions ai_f "
                    "WHERE ai_f.author_id = CAST(a.id AS TEXT) AND ai_f.institution_slug = ?)"
                )
                params_list.append(institution)

        if topic:
            where_clauses.append(
                "EXISTS (SELECT 1 FROM paper_authors pa_t "
                "JOIN papers p_t ON pa_t.paper_id = p_t.id "
                "WHERE pa_t.author_id = a.id AND p_t.topic_slug = ?)"
            )
            params_list.append(topic)

        where = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        # Make a copy for counting
        count_params = list(params_list[1:]) # Drop filter_inst for count query
        params_list.extend([limit, offset])

        rows = db.execute(f"""
            {select_cols}
            {from_clause}
            {where}
            ORDER BY {sort_col} {sort_dir}
            LIMIT ? OFFSET ?
        """, params_list).fetchall()

        # --- FAST COUNT LOGIC ---
        if search.strip():
            count_q = f"""
                SELECT COUNT(*) FROM scholar_stats ss 
                JOIN authors a ON ss.author_id = a.id 
                WHERE (a.is_bau_faculty = 1 OR EXISTS (SELECT 1 FROM author_institutions ai_base WHERE ai_base.author_id = CAST(a.id AS TEXT)))
            """
            
            s = f"%{search.strip()}%"
            count_q += " AND (a.name LIKE ? OR EXISTS (SELECT 1 FROM author_institutions ai2 JOIN institutions i2 ON ai2.institution_slug = i2.slug WHERE ai2.author_id = CAST(a.id AS TEXT) AND i2.name LIKE ?))"
            
            count_params_new = [s, s]
            
            if bau_only == 1 or institution == "bau":
                count_q += " AND a.is_bau_faculty = 1"
            elif institution:
                count_q += " AND EXISTS (SELECT 1 FROM author_institutions ai_f WHERE ai_f.author_id = CAST(a.id AS TEXT) AND ai_f.institution_slug = ?)"
                count_params_new.append(institution)
                
            if topic:
                count_q += " AND EXISTS (SELECT 1 FROM paper_authors pa_t JOIN papers p_t ON pa_t.paper_id = p_t.id WHERE pa_t.author_id = a.id AND p_t.topic_slug = ?)"
                count_params_new.append(topic)
                
            count_params = count_params_new
        else:
            # Reconstruct simple count_q without inst
            count_q = "SELECT COUNT(*) FROM scholar_stats ss JOIN authors a ON ss.author_id = a.id WHERE (a.is_bau_faculty = 1 OR EXISTS (SELECT 1 FROM author_institutions ai_base WHERE ai_base.author_id = CAST(a.id AS TEXT)))"
            count_params_new = []
            
            if bau_only == 1 or institution == "bau":
                count_q += " AND a.is_bau_faculty = 1"
            elif institution:
                count_q += " AND EXISTS (SELECT 1 FROM author_institutions ai_f WHERE ai_f.author_id = CAST(a.id AS TEXT) AND ai_f.institution_slug = ?)"
                count_params_new.append(institution)
                
            if topic:
                count_q += " AND EXISTS (SELECT 1 FROM paper_authors pa_t JOIN papers p_t ON pa_t.paper_id = p_t.id WHERE pa_t.author_id = a.id AND p_t.topic_slug = ?)"
                count_params_new.append(topic)
                
            count_params = count_params_new

        total = db.execute(count_q, count_params).fetchone()[0]

        return {"total": total, "scholars": rows_to_list(rows)}

@app.get("/api/scholars/{author_id}")
def scholar_detail(author_id: int):
    with get_db() as db:
        author = db.execute("SELECT * FROM authors WHERE id=?", (author_id,)).fetchone()
        if not author:
            raise HTTPException(404, "Scholar not found")
        stats = db.execute("SELECT * FROM scholar_stats WHERE author_id=?", (author_id,)).fetchone()
        papers = db.execute("""
            SELECT p.id, p.title, p.year, p.citations, p.journal, p.topic_slug, p.doi,
                   p.work_type, p.is_peer_reviewed, p.open_access_status
            FROM paper_authors pa JOIN papers p ON pa.paper_id = p.id
            WHERE pa.author_id = ?
            ORDER BY p.citations DESC
        """, (author_id,)).fetchall()
        topics_list = db.execute("""
            SELECT DISTINCT p.topic_slug FROM paper_authors pa
            JOIN papers p ON pa.paper_id = p.id
            WHERE pa.author_id = ?
        """, (author_id,)).fetchall()

        # Profile data
        has_profiles = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='scholar_profiles'"
        ).fetchone() is not None
        profile = row_to_dict(db.execute(
            "SELECT * FROM scholar_profiles WHERE author_id=?", (author_id,)
        ).fetchone()) if has_profiles else {}

        # All True Affiliations
        affiliations = db.execute("""
            SELECT ai.institution_slug, i.name as institution_name, ai.raw_affiliation_string, ai.is_primary
            FROM author_institutions ai
            JOIN institutions i ON ai.institution_slug = i.slug
            WHERE ai.author_id = ?
            ORDER BY ai.is_primary DESC
        """, (str(author_id),)).fetchall()

        # Co-authors
        coauthors = db.execute("""
            SELECT a2.id, a2.name, ss2.total_citations, COUNT(*) as shared_papers
            FROM paper_authors pa1
            JOIN paper_authors pa2 ON pa1.paper_id = pa2.paper_id AND pa2.author_id != pa1.author_id
            JOIN authors a2 ON pa2.author_id = a2.id
            LEFT JOIN scholar_stats ss2 ON a2.id = ss2.author_id
            WHERE pa1.author_id = ?
            GROUP BY a2.id ORDER BY shared_papers DESC LIMIT 8
        """, (author_id,)).fetchall()

        # Methods & Tools used (filtered defensively to globally used > 1)
        methods = db.execute("""
            SELECT sm.method_name as name, sm.category, COUNT(*) as count
            FROM paper_authors pa
            JOIN statistical_methods sm ON pa.paper_id = sm.paper_id
            WHERE pa.author_id = ? AND sm.method_name IN (
                SELECT method_name FROM statistical_methods GROUP BY method_name HAVING COUNT(*) > 1
            )
            GROUP BY sm.method_name, sm.category
            ORDER BY count DESC
        """, (author_id,)).fetchall()

        return {
            "author": row_to_dict(author),
            "stats": row_to_dict(stats),
            "papers": rows_to_list(papers),
            "topics": [r[0] for r in topics_list],
            "profile": profile,
            "affiliations": rows_to_list(affiliations),
            "coauthors": rows_to_list(coauthors),
            "methods": rows_to_list(methods),
        }


# ─── Trends ───────────────────────────────────────────────────────────

@app.get("/api/trends")
def trends(institution: str = Query("")):
    return get_or_compute(("trends", institution), AGG_TTL, lambda: _compute_trends(institution))


def _compute_trends(inst_val: str):
    with get_db() as db:
        if inst_val:
            join_clause = "JOIN paper_institutions pi ON p.id = pi.paper_id"
            where_clause = "WHERE p.year >= 2000 AND p.year <= ? AND pi.institution_slug = ?"
            params = (YEAR_CEILING, inst_val)
            
            # yearly_by_group
            yearly_by_group = db.execute(f"""
                SELECT t.group_code, p.year, COUNT(DISTINCT p.id) as count
                FROM papers p JOIN topics t ON p.topic_slug = t.slug
                {join_clause}
                {where_clause}
                GROUP BY t.group_code, p.year ORDER BY p.year, t.group_code
            """, params).fetchall()

            # hot_topics
            hot_params = (2020, inst_val)
            hot_topics = db.execute(f"""
                SELECT t.name, t.slug, COUNT(DISTINCT p.id) as recent_count
                FROM papers p JOIN topics t ON p.topic_slug = t.slug
                {join_clause}
                WHERE p.year >= ? AND pi.institution_slug = ?
                GROUP BY t.slug ORDER BY recent_count DESC LIMIT 10
            """, hot_params).fetchall()

            # top_keywords
            kw_params = (2018, inst_val)
            top_keywords = db.execute(f"""
                SELECT k.keyword, COUNT(DISTINCT p.id) as count
                FROM paper_keywords pk
                JOIN keywords k ON pk.keyword_id = k.id
                JOIN papers p ON pk.paper_id = p.id
                {join_clause}
                WHERE p.year >= ? AND pi.institution_slug = ?
                GROUP BY k.id ORDER BY count DESC LIMIT 20
            """, kw_params).fetchall()
            
            # citations_over_time
            cit_params = (YEAR_CEILING, inst_val)
            citations_over_time = db.execute(f"""
                SELECT p.year, SUM(p.citations) as citations
                FROM papers p
                {join_clause}
                {where_clause}
                GROUP BY p.year ORDER BY p.year
            """, cit_params).fetchall()
            
        else:
            yearly_by_group = db.execute("""
                SELECT t.group_code, p.year, COUNT(*) as count
                FROM papers p JOIN topics t ON p.topic_slug = t.slug
                WHERE p.year >= 2000 AND p.year <= ?
                GROUP BY t.group_code, p.year ORDER BY p.year, t.group_code
            """, (YEAR_CEILING,)).fetchall()

            hot_topics = db.execute("""
                SELECT t.name, t.slug, COUNT(*) as recent_count
                FROM papers p JOIN topics t ON p.topic_slug = t.slug
                WHERE p.year >= 2020
                GROUP BY t.slug ORDER BY recent_count DESC LIMIT 10
            """).fetchall()

            top_keywords = db.execute("""
                SELECT k.keyword, COUNT(*) as count
                FROM paper_keywords pk
                JOIN keywords k ON pk.keyword_id = k.id
                JOIN papers p ON pk.paper_id = p.id
                WHERE p.year >= 2018
                GROUP BY k.id ORDER BY count DESC LIMIT 20
            """).fetchall()
            
            citations_over_time = db.execute("""
                SELECT p.year, SUM(p.citations) as citations
                FROM papers p
                WHERE p.year >= 2000 AND p.year <= ?
                GROUP BY p.year ORDER BY p.year
            """, (YEAR_CEILING,)).fetchall()

        return {
            "yearly_by_group": rows_to_list(yearly_by_group),
            "hot_topics": rows_to_list(hot_topics),
            "top_keywords": rows_to_list(top_keywords),
            "citations_over_time": rows_to_list(citations_over_time)
        }


# ─── Business Intelligence ────────────────────────────────────────────

@app.get("/api/business")
def business(
    q: str = Query("", max_length=200),
    feasibility: str = Query(""),
    opp_type: str = Query(""),
    impact: str = Query(""),
    topic: str = Query(""),
    year_min: int = Query(None),
    year_max: int = Query(None),
    min_papers: int = Query(0),
    sort: str = Query("relevance"),
    dir: str = Query("desc"),
    page: Optional[int] = Query(None, ge=1, le=100000),
    limit: int = Query(50, ge=1, le=200),
    offset: Optional[int] = Query(None, ge=0)
):
    if offset is not None and (page is None or page == 1):
        page = (offset // limit) + 1
    elif page is None:
        page = 1
    key = ("business", q.strip(), feasibility, opp_type, impact, topic, year_min, year_max, min_papers,
           sort.lower(), dir.lower(), page, limit)
    return get_or_compute(key, AGG_TTL, lambda: _compute_business(
        q, feasibility, opp_type, impact, topic, year_min, year_max, min_papers, sort, dir, page, limit))


def _compute_business(q, feasibility, opp_type, impact, topic, year_min, year_max, min_papers, sort, dir, page, limit):
    offset = (page - 1) * limit
    with get_db() as db:
        where_clauses = [
            "(? = '' OR co.feasibility = ?)",
            "(? = '' OR co.type = ?)",
            "(? = '' OR co.impact = ?)"
        ]
        params = [feasibility, feasibility, opp_type, opp_type, impact, impact]

        paper_filters = []
        paper_params = []
        if topic:
            paper_filters.append("p.topic_slug = ?")
            paper_params.append(topic)
        if year_min is not None:
            paper_filters.append("p.year >= ?")
            paper_params.append(year_min)
        if year_max is not None:
            paper_filters.append("p.year <= ?")
            paper_params.append(year_max)

        if paper_filters:
            where_clauses.append(f'''
                EXISTS (
                    SELECT 1 FROM commercialization_opp_papers cop
                    JOIN papers p ON cop.paper_id = p.id
                    WHERE cop.opp_id = co.id AND {" AND ".join(paper_filters)}
                )
            ''')
            params.extend(paper_params)

        match = fts_query(q)
        if match and table_exists("opps_fts"):
            # Idea text / customers / revenue / tech via FTS, plus origin-paper titles.
            where_clauses.append(
                "(co.id IN (SELECT rowid FROM opps_fts WHERE opps_fts MATCH ?)"
                " OR co.id IN (SELECT cop2.opp_id FROM commercialization_opp_papers cop2"
                "  WHERE cop2.paper_id IN (SELECT id FROM papers_fts WHERE papers_fts MATCH ?)))"
            )
            params.extend([match, f"title : ({match})"])
        elif match:  # read-only DB without opps_fts: slower LIKE fallback
            where_clauses.append("(co.idea LIKE ? OR co.revenue_model LIKE ? OR EXISTS (SELECT 1 FROM commercialization_opp_papers cop2 JOIN papers p2 ON cop2.paper_id = p2.id WHERE cop2.opp_id = co.id AND p2.title LIKE ?))")
            q_like = f"%{q.strip()}%"
            params.extend([q_like, q_like, q_like])
            
        if min_papers > 0:
            where_clauses.append("(SELECT COUNT(*) FROM commercialization_opp_papers cop3 WHERE cop3.opp_id = co.id) >= ?")
            params.append(min_papers)

        where_sql = " AND ".join(where_clauses)
        
        sort_col_map = {
            "feasibility": "co.feasibility = 'High'",
            "impact": "co.impact = 'High'",
            "papers": "paper_count",
            "newest": "co.id",
            "alphabetical": "co.idea",
            "relevance": "co.id"
        }
        sort_col = sort_col_map.get(sort.lower(), "co.id")
        sort_dir = "ASC" if dir.lower() == "asc" else "DESC"
        if sort.lower() == "relevance" and sort_dir == "DESC":
             order_by = "co.feasibility = 'High' DESC, co.impact = 'High' DESC"
        else:
             order_by = f"{sort_col} {sort_dir}"

        rows = db.execute(f'''
            SELECT co.id, co.type, co.idea, co.target_customers,
                   co.revenue_model, co.feasibility, co.impact, co.tech_stack,
                   (SELECT COUNT(*) FROM commercialization_opp_papers cop3 WHERE cop3.opp_id = co.id) as paper_count
            FROM commercialization_opps co
            WHERE {where_sql}
            ORDER BY {order_by}, co.id DESC
            LIMIT ? OFFSET ?
        ''', (*params, limit, offset)).fetchall()

        def facet_counts():
            # Facets + total only depend on the filters, not the page: cache them.
            total = db.execute(f"SELECT COUNT(*) FROM commercialization_opps co WHERE {where_sql}", params).fetchone()[0]
            facets = {}
            for col in ("type", "impact", "feasibility"):
                facets[col] = rows_to_list(db.execute(f'''
                    SELECT co.{col} AS {col}, COUNT(*) as count FROM commercialization_opps co
                    WHERE {where_sql} AND co.{col} != \'\'
                    GROUP BY co.{col} ORDER BY count DESC
                ''', params).fetchall())
            return total, facets

        total, facets = get_or_compute(("business_facets", where_sql, tuple(params)), AGG_TTL, facet_counts)
        type_counts, impact_counts, feasibility_counts = facets["type"], facets["impact"], facets["feasibility"]

        # Transform rows to list of dicts to manipulate
        results_list = [dict(r) for r in rows]
        
        if results_list:
            # 1. Fetch papers for all opps in results
            opp_ids = [r['id'] for r in results_list]
            placeholders = ",".join("?" for _ in opp_ids)
            papers_query = db.execute(f'''
                SELECT cop.opp_id, p.id as paper_id, p.title as paper_title
                FROM commercialization_opp_papers cop
                JOIN papers p ON cop.paper_id = p.id
                WHERE cop.opp_id IN ({placeholders})
            ''', opp_ids).fetchall()
            
            papers_by_opp = {}
            for row in papers_query:
                oid = row['opp_id']
                if oid not in papers_by_opp:
                    papers_by_opp[oid] = []
                papers_by_opp[oid].append({"id": row['paper_id'], "title": row['paper_title']})
                
            # 2. Fetch product mappings if any
            mapping_query = db.execute(f'''
                SELECT rim.opp_id, rim.mapping_status, rim.feature_name, rim.rationale,
                       rp.id as product_id, rp.name as product_name, rp.short_name as product_short_name,
                       rp.slug as product_slug, rp.tier as product_tier,
                       rd.name as domain_name, rd.slug as domain_slug
                FROM research_idea_mappings rim
                JOIN research_products rp ON rim.product_id = rp.id
                JOIN research_domains rd ON rim.domain_id = rd.id
                WHERE rim.opp_id IN ({placeholders})
            ''', opp_ids).fetchall()
            mappings_by_opp = {row['opp_id']: dict(row) for row in mapping_query}

            # 3. Closely related ideas = other ideas extracted from the SAME origin
            #    papers (previously: the first 3 ideas of the same *type*, which
            #    loaded every idea of that type — up to ~30k rows — per request).
            related_rows = db.execute(f'''
                SELECT cop.opp_id AS src, co2.id, co2.type, co2.idea
                FROM commercialization_opp_papers cop
                JOIN commercialization_opp_papers cop2 ON cop2.paper_id = cop.paper_id AND cop2.opp_id != cop.opp_id
                JOIN commercialization_opps co2 ON co2.id = cop2.opp_id
                WHERE cop.opp_id IN ({placeholders})
            ''', opp_ids).fetchall()
            related_by_opp = {}
            for row in related_rows:
                bucket = related_by_opp.setdefault(row['src'], [])
                if len(bucket) < 3 and all(b['id'] != row['id'] for b in bucket):
                    bucket.append({"id": row['id'], "type": row['type'], "idea": row['idea']})

            # 4. Attach back to results
            for r in results_list:
                r['papers'] = papers_by_opp.get(r['id'], [])
                r['product_mapping'] = mappings_by_opp.get(r['id'])
                r['relevant_ideas'] = related_by_opp.get(r['id'], [])

        return {
            "total": total,
            "total_pages": (total + limit - 1) // limit,
            "current_page": page,
            "results": results_list,
            "type_counts": rows_to_list(type_counts),
            "impact_counts": rows_to_list(impact_counts),
            "feasibility_counts": rows_to_list(feasibility_counts),
        }


# ─── Research Tools Ecosystem Endpoints ───────────────────────────────

@app.get("/api/business/research-tools/ecosystem")
def research_tools_ecosystem(
    domain: str = Query(""),
    tier: str = Query(""),
    q: str = Query("", max_length=200)
):
    return get_or_compute(("rt_ecosystem", domain, tier, q.strip()), AGG_TTL,
                          lambda: _compute_research_tools_ecosystem(domain, tier, q))


def _compute_research_tools_ecosystem(domain: str, tier: str, q: str):
    with get_db() as db:
        # Get domains with summary metrics
        domains_rows = db.execute('''
            SELECT rd.id, rd.name, rd.slug, rd.description, rd.icon, rd.display_order,
                   COUNT(DISTINCT rp.id) as product_count,
                   COUNT(DISTINCT rim.opp_id) as idea_count,
                   COUNT(DISTINCT cop.paper_id) as paper_count
            FROM research_domains rd
            LEFT JOIN research_products rp ON rd.id = rp.domain_id
            LEFT JOIN research_idea_mappings rim ON rd.id = rim.domain_id
            LEFT JOIN commercialization_opp_papers cop ON rim.opp_id = cop.opp_id
            GROUP BY rd.id
            ORDER BY rd.display_order
        ''').fetchall()

        # Build products query with filters
        where_clauses = ["1=1"]
        params = []
        if domain:
            where_clauses.append("(rp.domain_id = ? OR rd.slug = ?)")
            params.extend([domain, domain])
        if tier:
            where_clauses.append("rp.tier = ?")
            params.append(tier.upper())
        if q.strip():
            where_clauses.append("(rp.name LIKE ? OR rp.headline LIKE ? OR rp.problem_statement LIKE ? OR rp.target_users LIKE ?)")
            q_like = f"%{q.strip()}%"
            params.extend([q_like, q_like, q_like, q_like])

        where_sql = " AND ".join(where_clauses)

        products_rows = db.execute(f'''
            SELECT rp.*, rd.name as domain_name, rd.slug as domain_slug, rd.icon as domain_icon,
                   COUNT(DISTINCT rim.opp_id) as absorbed_idea_count,
                   COUNT(DISTINCT cop.paper_id) as origin_paper_count,
                   COALESCE(SUM(p.citations), 0) as total_citations,
                   COUNT(DISTINCT rm.id) as module_count,
                   COUNT(DISTINCT rf.id) as feature_count
            FROM research_products rp
            JOIN research_domains rd ON rp.domain_id = rd.id
            LEFT JOIN research_idea_mappings rim ON rp.id = rim.product_id
            LEFT JOIN commercialization_opp_papers cop ON rim.opp_id = cop.opp_id
            LEFT JOIN papers p ON cop.paper_id = p.id
            LEFT JOIN research_modules rm ON rp.id = rm.product_id
            LEFT JOIN research_features rf ON rm.id = rf.module_id
            WHERE {where_sql}
            GROUP BY rp.id
            ORDER BY rp.display_order
        ''', params).fetchall()

        # Also fetch module summaries for each product
        prod_ids = [r['id'] for r in products_rows]
        modules_by_prod = {}
        if prod_ids:
            p_placeholders = ",".join("?" for _ in prod_ids)
            mod_rows = db.execute(f'''
                SELECT rm.id, rm.product_id, rm.name, rm.description, rm.display_order,
                       GROUP_CONCAT(rf.name, '|||') as feature_names
                FROM research_modules rm
                LEFT JOIN research_features rf ON rm.id = rf.module_id
                WHERE rm.product_id IN ({p_placeholders})
                GROUP BY rm.id
                ORDER BY rm.display_order
            ''', prod_ids).fetchall()

            for m in mod_rows:
                pid = m['product_id']
                if pid not in modules_by_prod:
                    modules_by_prod[pid] = []
                modules_by_prod[pid].append({
                    "id": m['id'],
                    "name": m['name'],
                    "description": m['description'],
                    "features": [f for f in (m['feature_names'] or '').split('|||') if f]
                })

        products_list = []
        for r in products_rows:
            d = dict(r)
            d['modules'] = modules_by_prod.get(r['id'], [])
            products_list.append(d)

        # Global stats
        total_ideas = db.execute("SELECT COUNT(*) FROM research_idea_mappings").fetchone()[0]
        total_products = db.execute("SELECT COUNT(*) FROM research_products").fetchone()[0]
        total_domains = db.execute("SELECT COUNT(*) FROM research_domains").fetchone()[0]
        total_modules = db.execute("SELECT COUNT(*) FROM research_modules").fetchone()[0]
        total_features = db.execute("SELECT COUNT(*) FROM research_features").fetchone()[0]
        tier_counts = db.execute("SELECT tier, COUNT(*) FROM research_products GROUP BY tier").fetchall()
        status_counts = db.execute("SELECT mapping_status, COUNT(*) FROM research_idea_mappings GROUP BY mapping_status").fetchall()

        return {
            "domains": rows_to_list(domains_rows),
            "products": products_list,
            "stats": {
                "total_ideas_fused": total_ideas,
                "total_products": total_products,
                "total_domains": total_domains,
                "total_modules": total_modules,
                "total_features": total_features,
                "tier_counts": {r[0]: r[1] for r in tier_counts},
                "status_counts": {r[0]: r[1] for r in status_counts}
            }
        }


@app.get("/api/business/research-tools/products/{slug_or_id}")
def research_tools_product_detail(
    slug_or_id: str,
    q: str = Query(""),
    status: str = Query(""),
    page: int = Query(1, ge=1, le=100000),
    limit: int = Query(20, ge=1, le=100)
):
    with get_db() as db:
        prod = db.execute('''
            SELECT rp.*, rd.name as domain_name, rd.slug as domain_slug, rd.icon as domain_icon, rd.description as domain_description
            FROM research_products rp
            JOIN research_domains rd ON rp.domain_id = rd.id
            WHERE rp.id = ? OR rp.slug = ?
        ''', (slug_or_id, slug_or_id)).fetchone()

        if not prod:
            raise HTTPException(404, f"Research tool product '{slug_or_id}' not found.")

        p_dict = dict(prod)
        prod_id = p_dict['id']

        # Get Modules & Features
        modules_rows = db.execute('''
            SELECT rm.id, rm.name, rm.description, rm.display_order
            FROM research_modules rm
            WHERE rm.product_id = ?
            ORDER BY rm.display_order
        ''', (prod_id,)).fetchall()

        modules_list = []
        for m in modules_rows:
            m_dict = dict(m)
            feat_rows = db.execute('''
                SELECT rf.id, rf.name, rf.description, rf.display_order
                FROM research_features rf
                WHERE rf.module_id = ?
                ORDER BY rf.display_order
            ''', (m['id'],)).fetchall()
            m_dict['features'] = rows_to_list(feat_rows)
            modules_list.append(m_dict)

        p_dict['modules'] = modules_list

        # Absorbed ideas query with filters & pagination
        where_clauses = ["rim.product_id = ?"]
        params = [prod_id]

        if status:
            where_clauses.append("rim.mapping_status = ?")
            params.append(status.upper())

        if q.strip():
            where_clauses.append("(co.idea LIKE ? OR rim.feature_name LIKE ? OR rim.rationale LIKE ? OR co.target_customers LIKE ?)")
            q_like = f"%{q.strip()}%"
            params.extend([q_like, q_like, q_like, q_like])

        where_sql = " AND ".join(where_clauses)
        offset = (page - 1) * limit

        total_ideas = db.execute(f'''
            SELECT COUNT(*)
            FROM research_idea_mappings rim
            JOIN commercialization_opps co ON rim.opp_id = co.id
            WHERE {where_sql}
        ''', params).fetchone()[0]

        ideas_rows = db.execute(f'''
            SELECT rim.opp_id, rim.mapping_status, rim.feature_name, rim.rationale,
                   co.idea, co.target_customers, co.revenue_model, co.feasibility, co.impact, co.tech_stack,
                   rm.name as module_name
            FROM research_idea_mappings rim
            JOIN commercialization_opps co ON rim.opp_id = co.id
            LEFT JOIN research_modules rm ON rim.module_id = rm.id
            WHERE {where_sql}
            ORDER BY rim.opp_id ASC
            LIMIT ? OFFSET ?
        ''', (*params, limit, offset)).fetchall()

        # Attach papers to absorbed ideas
        ideas_list = rows_to_list(ideas_rows)
        if ideas_list:
            opp_ids = [r['opp_id'] for r in ideas_list]
            placeholders = ",".join("?" for _ in opp_ids)
            papers_rows = db.execute(f'''
                SELECT cop.opp_id, p.id as paper_id, p.title as paper_title, p.year as paper_year, p.citations as paper_citations, p.doi as paper_doi
                FROM commercialization_opp_papers cop
                JOIN papers p ON cop.paper_id = p.id
                WHERE cop.opp_id IN ({placeholders})
            ''', opp_ids).fetchall()

            papers_by_opp = {}
            for pr in papers_rows:
                oid = pr['opp_id']
                if oid not in papers_by_opp:
                    papers_by_opp[oid] = []
                papers_by_opp[oid].append(dict(pr))

            for r in ideas_list:
                r['papers'] = papers_by_opp.get(r['opp_id'], [])

        # Unique origin papers count & total citations for the product
        paper_stats = db.execute('''
            SELECT COUNT(DISTINCT cop.paper_id) as total_papers,
                   COALESCE(SUM(p.citations), 0) as total_citations
            FROM research_idea_mappings rim
            JOIN commercialization_opp_papers cop ON rim.opp_id = cop.opp_id
            JOIN papers p ON cop.paper_id = p.id
            WHERE rim.product_id = ?
        ''', (prod_id,)).fetchone()

        status_breakdown = db.execute('''
            SELECT mapping_status, COUNT(*)
            FROM research_idea_mappings
            WHERE product_id = ?
            GROUP BY mapping_status
        ''', (prod_id,)).fetchall()

        p_dict['stats'] = {
            "total_absorbed_ideas": total_ideas,
            "total_origin_papers": paper_stats[0] if paper_stats else 0,
            "total_citations": paper_stats[1] if paper_stats else 0,
            "status_breakdown": {r[0]: r[1] for r in status_breakdown}
        }

        p_dict['absorbed_ideas'] = {
            "total": total_ideas,
            "page": page,
            "limit": limit,
            "total_pages": (total_ideas + limit - 1) // limit if limit > 0 else 1,
            "items": ideas_list
        }

        return p_dict


@app.get("/api/business/research-tools/traceability")
def research_tools_traceability(
    q: str = Query(""),
    status: str = Query(""),
    domain_id: str = Query(""),
    product_id: str = Query(""),
    tier: str = Query(""),
    page: int = Query(1, ge=1, le=100000),
    limit: int = Query(50, ge=1, le=200)
):
    with get_db() as db:
        where_clauses = ["1=1"]
        params = []

        if status:
            where_clauses.append("rim.mapping_status = ?")
            params.append(status.upper())
        if domain_id:
            where_clauses.append("rim.domain_id = ?")
            params.append(domain_id)
        if product_id:
            where_clauses.append("(rim.product_id = ? OR rp.slug = ?)")
            params.extend([product_id, product_id])
        if tier:
            where_clauses.append("rp.tier = ?")
            params.append(tier.upper())
        if q.strip():
            where_clauses.append("(co.idea LIKE ? OR rim.feature_name LIKE ? OR rim.rationale LIKE ? OR rp.name LIKE ? OR co.target_customers LIKE ?)")
            q_like = f"%{q.strip()}%"
            params.extend([q_like, q_like, q_like, q_like, q_like])

        where_sql = " AND ".join(where_clauses)
        offset = (page - 1) * limit

        total = db.execute(f'''
            SELECT COUNT(*)
            FROM research_idea_mappings rim
            JOIN commercialization_opps co ON rim.opp_id = co.id
            JOIN research_products rp ON rim.product_id = rp.id
            WHERE {where_sql}
        ''', params).fetchone()[0]

        rows = db.execute(f'''
            SELECT rim.opp_id, rim.mapping_status, rim.feature_name, rim.rationale,
                   co.idea, co.target_customers, co.revenue_model, co.feasibility, co.impact, co.tech_stack,
                   rp.id as product_id, rp.name as product_name, rp.short_name as product_short_name,
                   rp.slug as product_slug, rp.tier as product_tier,
                   rd.id as domain_id, rd.name as domain_name, rd.icon as domain_icon,
                   rm.name as module_name
            FROM research_idea_mappings rim
            JOIN commercialization_opps co ON rim.opp_id = co.id
            JOIN research_products rp ON rim.product_id = rp.id
            JOIN research_domains rd ON rim.domain_id = rd.id
            LEFT JOIN research_modules rm ON rim.module_id = rm.id
            WHERE {where_sql}
            ORDER BY rim.opp_id ASC
            LIMIT ? OFFSET ?
        ''', (*params, limit, offset)).fetchall()

        items = rows_to_list(rows)
        if items:
            opp_ids = [r['opp_id'] for r in items]
            placeholders = ",".join("?" for _ in opp_ids)
            papers_rows = db.execute(f'''
                SELECT cop.opp_id, p.id as paper_id, p.title as paper_title, p.year as paper_year, p.citations as paper_citations, p.doi as paper_doi
                FROM commercialization_opp_papers cop
                JOIN papers p ON cop.paper_id = p.id
                WHERE cop.opp_id IN ({placeholders})
            ''', opp_ids).fetchall()

            papers_by_opp = {}
            for pr in papers_rows:
                oid = pr['opp_id']
                if oid not in papers_by_opp:
                    papers_by_opp[oid] = []
                papers_by_opp[oid].append(dict(pr))

            for r in items:
                r['papers'] = papers_by_opp.get(r['opp_id'], [])

        status_counts = db.execute("SELECT mapping_status, COUNT(*) FROM research_idea_mappings GROUP BY mapping_status").fetchall()
        tier_counts = db.execute('''
            SELECT rp.tier, COUNT(*)
            FROM research_idea_mappings rim
            JOIN research_products rp ON rim.product_id = rp.id
            GROUP BY rp.tier
        ''').fetchall()

        return {
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1,
            "items": items,
            "status_counts": {r[0]: r[1] for r in status_counts},
            "tier_counts": {r[0]: r[1] for r in tier_counts}
        }

class MergeRequest(BaseModel):
    opp_ids: List[int] = Field(..., max_length=10)


def _parse_llm_json(text: str) -> dict:
    """Parse JSON from an LLM reply, tolerating ```json fences and leading prose."""
    raw = (text or "").strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", raw, re.S)
    if fenced:
        raw = fenced.group(1)
    elif not raw.startswith("{"):
        brace = re.search(r"\{.*\}", raw, re.S)
        if brace:
            raw = brace.group(0)
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("LLM did not return a JSON object")
    return data


def _as_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return "; ".join(str(v) for v in value)
    return str(value)


@app.post("/api/business/merge", dependencies=[Depends(require_api_key)])
def merge_business_ideas(req: MergeRequest, request: Request):
    req.opp_ids = list(dict.fromkeys(req.opp_ids))  # de-duplicate, keep order
    if len(req.opp_ids) < 2:
        raise HTTPException(400, "Need at least 2 distinct ideas to merge.")

    limiter.check(request, "business_merge", max_requests=10, window_seconds=60)

    placeholders = ",".join("?" for _ in req.opp_ids)
    
    # Phase 1: Read source ideas (released immediately, no lock contention during LLM call)
    with get_db() as db:
        ideas = db.execute(f'''
            SELECT id, type, idea, target_customers, revenue_model, tech_stack, feasibility, impact
            FROM commercialization_opps
            WHERE id IN ({placeholders})
        ''', req.opp_ids).fetchall()
        
        if len(ideas) < 2:
            raise HTTPException(404, "At least two of the given idea IDs must exist.")
            
        ideas_text = []
        types = set()
        for idx, row in enumerate(ideas):
            d = row_to_dict(row)
            types.add(d.get('type') or 'Technology')
            ideas_text.append(f"Idea {idx+1}:\nType: {d.get('type')}\nIdea: {d.get('idea')}\nTarget Customers: {d.get('target_customers')}\nRevenue Model: {d.get('revenue_model')}\nTech Stack: {d.get('tech_stack')}\nFeasibility: {d.get('feasibility')}\nImpact: {d.get('impact')}\n")
            
        papers = db.execute(f'''
            SELECT DISTINCT paper_id FROM commercialization_opp_papers
            WHERE opp_id IN ({placeholders})
        ''', req.opp_ids).fetchall()

    prompt = (
        "You are an expert commercialization strategist. "
        "I have multiple related business/commercialization ideas extracted from academic research. "
        "Please merge them into a SINGLE, comprehensive, highly robust business opportunity. "
        "Your response must be extremely simple to understand and written entirely in Bengali (Bangla). "
        "Respond ONLY with a JSON object containing the following keys (keep keys in English): 'idea', 'target_customers', 'revenue_model', 'tech_stack', 'feasibility' (High/Medium/Low), and 'impact' (High/Medium/Low).\n\n"
        "Here are the ideas to merge:\n" + "\n".join(ideas_text)
    )
    
    # Phase 2: Call LLM (outside DB connection)
    from engine.gemini_client import GeminiClient
    client = GeminiClient()
    try:
        response_text = client.analyze(
            system_prompt="You are an expert commercialization strategist. Respond ONLY with valid JSON.",
            user_prompt=prompt,
            response_format="application/json"
        )
        merged = _parse_llm_json(response_text)
    except Exception as e:
        raise HTTPException(502, f"Error calling LLM provider: {str(e)}")

    primary_type = sorted(types)[0] if types else "Technology"
    valid_ratings = {"High", "Medium", "Low"}
    
    # Phase 3: Atomic write transaction
    with get_db() as db:
        try:
            db.execute("BEGIN IMMEDIATE")
            cursor = db.execute('''
                INSERT INTO commercialization_opps (type, idea, target_customers, revenue_model, tech_stack, feasibility, impact)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                primary_type,
                _as_text(merged.get("idea")),
                _as_text(merged.get("target_customers")),
                _as_text(merged.get("revenue_model")),
                _as_text(merged.get("tech_stack")),
                merged.get("feasibility") if merged.get("feasibility") in valid_ratings else "Medium",
                merged.get("impact") if merged.get("impact") in valid_ratings else "Medium",
            ))
            new_id = cursor.lastrowid
            
            # Re-link papers to new merged opp
            for p in papers:
                db.execute("INSERT OR IGNORE INTO commercialization_opp_papers (opp_id, paper_id) VALUES (?, ?)", (new_id, p["paper_id"]))
                
            # Clean up dependents first to respect foreign key integrity
            db.execute(f"DELETE FROM research_idea_mappings WHERE opp_id IN ({placeholders})", req.opp_ids)
            db.execute(f"DELETE FROM commercialization_opp_papers WHERE opp_id IN ({placeholders})", req.opp_ids)
            db.execute(f"DELETE FROM commercialization_opps WHERE id IN ({placeholders})", req.opp_ids)
            
            db.commit()
            from api.cache import clear as clear_cache
            clear_cache()
            return {"status": "success", "new_id": new_id, "merged_idea": merged}
        except Exception as exc:
            db.rollback()
            raise HTTPException(500, f"Failed to persist merged idea: {exc}")


@app.get("/api/business/{opp_id}")
def business_detail(opp_id: int):
    with get_db() as db:
        opp = db.execute('''
            SELECT co.id, co.type, co.idea, co.target_customers,
                   co.revenue_model, co.feasibility, co.impact, co.tech_stack
            FROM commercialization_opps co
            WHERE co.id = ?
        ''', (opp_id,)).fetchone()
        
        if not opp:
            raise HTTPException(404, "Commercialization opportunity not found")
            
        d = row_to_dict(opp)
        
        # Fetch product mapping if present
        mapping = db.execute('''
            SELECT rim.mapping_status, rim.feature_name, rim.rationale,
                   rp.id as product_id, rp.name as product_name, rp.short_name as product_short_name,
                   rp.slug as product_slug, rp.tier as product_tier,
                   rd.name as domain_name, rd.slug as domain_slug,
                   rm.name as module_name
            FROM research_idea_mappings rim
            JOIN research_products rp ON rim.product_id = rp.id
            JOIN research_domains rd ON rim.domain_id = rd.id
            LEFT JOIN research_modules rm ON rim.module_id = rm.id
            WHERE rim.opp_id = ?
        ''', (opp_id,)).fetchone()
        d["product_mapping"] = row_to_dict(mapping) if mapping else None
        
        papers = db.execute('''
            SELECT p.id as paper_id, p.title as paper_title, p.summary as paper_summary,
                   p.year as paper_year, p.citations as paper_citations, p.journal as paper_journal,
                   p.doi as paper_doi, p.research_to_product_pathway, p.bangladesh_context,
                   p.topic_slug, t.name as topic_name
            FROM commercialization_opp_papers cop
            JOIN papers p ON cop.paper_id = p.id
            LEFT JOIN topics t ON p.topic_slug = t.slug
            WHERE cop.opp_id = ?
        ''', (opp_id,)).fetchall()
        
        d["papers"] = rows_to_list(papers)
        
        paper_ids = [p["paper_id"] for p in d["papers"]]
        if paper_ids:
            placeholders = ",".join("?" for _ in paper_ids)
            related_paper_opps = db.execute(f'''
                SELECT DISTINCT co.id, co.type, co.idea, co.feasibility, co.impact
                FROM commercialization_opps co
                JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
                WHERE cop.paper_id IN ({placeholders}) AND co.id != ?
                LIMIT 5
            ''', (*paper_ids, opp_id)).fetchall()
            d["related_paper_opps"] = rows_to_list(related_paper_opps)
        else:
            d["related_paper_opps"] = []

        topic_slugs = list(set([p["topic_slug"] for p in d["papers"] if p["topic_slug"]]))
        if topic_slugs:
            t_placeholders = ",".join("?" for _ in topic_slugs)
            related_topic_opps = db.execute(f'''
                SELECT DISTINCT co.id, co.type, co.idea, co.feasibility, co.impact
                FROM commercialization_opps co
                JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
                JOIN papers p ON cop.paper_id = p.id
                WHERE p.topic_slug IN ({t_placeholders}) AND co.id != ?
                LIMIT 5
            ''', (*topic_slugs, opp_id)).fetchall()
            d["related_topic_opps"] = rows_to_list(related_topic_opps)
        else:
            d["related_topic_opps"] = []
            
        return d


# ─── Gaps ─────────────────────────────────────────────────────────────

@app.get("/api/gaps")
def gaps(
    topic: str = Query(""),
    group: str = Query(""),
    sort: str = Query("citations"),
    dir: str = Query("desc"),
    limit: int = Query(24, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    return get_or_compute(("gaps", topic, group, sort, dir.lower(), limit, offset), AGG_TTL,
                          lambda: _compute_gaps(topic, group, sort, dir, limit, offset))


def _compute_gaps(topic: str, group: str, sort: str, dir: str, limit: int, offset: int):
    with get_db() as db:
        sort_map = {
            "year": "COALESCE(p.year, 0)",
            "citations": "COALESCE(p.citations, 0)",
        }
        sort_col = sort_map.get(sort, "COALESCE(p.citations, 0)")
        sort_dir = "ASC" if dir.lower() == "asc" else "DESC"
        where_sql = """
            FROM papers p
            JOIN topics t ON p.topic_slug = t.slug
            WHERE p.research_gaps IS NOT NULL AND p.research_gaps NOT IN ('[]', 'null', '')
              AND (? = '' OR t.group_code = ?)
              AND (? = '' OR p.topic_slug = ?)
        """
        filter_params = (group, group, topic, topic)

        rows = db.execute(
            f"""
            SELECT p.id AS paper_id, p.title AS paper_title, p.year, p.citations,
                   p.topic_slug, t.name AS topic_name, t.group_code, p.research_gaps
            {where_sql}
            ORDER BY {sort_col} {sort_dir}, COALESCE(p.citations, 0) DESC
            LIMIT ? OFFSET ?
            """,
            (*filter_params, limit, offset),
        ).fetchall()

        total_papers = db.execute(f"SELECT COUNT(p.id) {where_sql}", filter_params).fetchone()[0]
        high_impact_papers = db.execute(
            f"SELECT COUNT(p.id) {where_sql} AND COALESCE(p.citations, 0) >= 20",
            filter_params,
        ).fetchone()[0]
        group_rows = db.execute("""
            SELECT t.group_code, COUNT(p.id) AS paper_count
            FROM papers p JOIN topics t ON p.topic_slug = t.slug
            WHERE p.research_gaps IS NOT NULL AND p.research_gaps NOT IN ('[]', 'null', '')
            GROUP BY t.group_code
            ORDER BY paper_count DESC
        """).fetchall()
        topic_rows = db.execute("""
            SELECT t.slug, t.name, t.group_code, COUNT(p.id) AS paper_count
            FROM papers p JOIN topics t ON p.topic_slug = t.slug
            WHERE p.research_gaps IS NOT NULL AND p.research_gaps NOT IN ('[]', 'null', '')
              AND (? = '' OR t.group_code = ?)
            GROUP BY t.slug, t.name, t.group_code
            ORDER BY t.name ASC
        """, (group, group)).fetchall()

        papers = []
        total_gaps = 0
        for row in rows:
            gaps_list = [g.strip() for g in _json_list(row["research_gaps"]) if isinstance(g, str) and g.strip()]
            if not gaps_list:
                continue
            total_gaps += len(gaps_list)
            papers.append({
                "paper_id": row["paper_id"],
                "paper_title": row["paper_title"],
                "year": row["year"],
                "citations": row["citations"],
                "topic_slug": row["topic_slug"],
                "topic_name": row["topic_name"],
                "group_code": row["group_code"],
                "gap_count": len(gaps_list),
                "gap_excerpt": gaps_list[0],
                "gaps": gaps_list,
            })

        return {
            "summary": {
                "total_papers": total_papers,
                "high_impact_papers": high_impact_papers,
                "total_gaps_on_page": total_gaps,
                "top_domain": group_rows[0]["group_code"] if group_rows else None,
            },
            "filters": {
                "groups": rows_to_list(group_rows),
                "topics": rows_to_list(topic_rows),
            },
            "papers": papers,
        }


# ─── Funding ──────────────────────────────────────────────────────────

@app.get("/api/funding")
def funding(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), search: str = Query("", max_length=200)):
    return get_or_compute(("funding", limit, offset, search.strip()), AGG_TTL, lambda: _compute_funding(limit, offset, search))


def _compute_funding(limit: int, offset: int, search: str):
    with get_db() as db:
        if search.strip():
            where = "WHERE funder_name LIKE ? AND funder_name != ''"
            params_list = [f"%{search.strip()}%", limit, offset]
            count_params = [f"%{search.strip()}%"]
        else:
            where = "WHERE funder_name != ''"
            params_list = [limit, offset]
            count_params = []

        funders = db.execute(f"""
            SELECT funder_name, COUNT(DISTINCT paper_id) as paper_count
            FROM funding_opportunities
            {where}
            GROUP BY funder_name ORDER BY paper_count DESC LIMIT ? OFFSET ?
        """, params_list).fetchall()

        if search.strip():
            total = db.execute(f"SELECT COUNT(DISTINCT funder_name) FROM funding_opportunities {where}", count_params).fetchone()[0]
        else:
            total = db.execute("SELECT COUNT(DISTINCT funder_name) FROM funding_opportunities WHERE funder_name != ''").fetchone()[0]

        total_mentions = db.execute("SELECT COUNT(*) FROM funding_opportunities").fetchone()[0]

        top_funders_chart = db.execute("""
            SELECT funder_name as name, COUNT(DISTINCT paper_id) as count
            FROM funding_opportunities
            WHERE funder_name != ''
            GROUP BY funder_name ORDER BY count DESC LIMIT 10
        """).fetchall()
        
        recent_funded = db.execute("""
            SELECT fo.funder_name, fo.description, p.id as paper_id, p.title, p.year, p.topic_slug
            FROM funding_opportunities fo
            JOIN papers p ON fo.paper_id = p.id
            WHERE p.year IS NOT NULL AND fo.funder_name != ''
            GROUP BY p.id, fo.funder_name
            ORDER BY p.year DESC, p.citations DESC LIMIT 20
        """).fetchall()

        return {
            "total_unique_funders": total,
            "total_mentions": total_mentions,
            "funders": rows_to_list(funders),
            "top_funders_chart": rows_to_list(top_funders_chart),
            "recent_funded": rows_to_list(recent_funded),
        }

@app.get("/api/strategic-roi")
def strategic_roi(limit: int = Query(50, ge=1, le=200)):
    return get_or_compute(("strategic_roi", limit), AGG_TTL, lambda: _compute_strategic_roi(limit))


def _compute_strategic_roi(limit: int):
    with get_db() as db:
        # Cross-Dimensional ROI: Citations per Funder
        roi_stats = db.execute("""
            SELECT fo.funder_name,
                   COUNT(DISTINCT p.id) as total_papers,
                   SUM(p.citations) as total_citations,
                   ROUND(CAST(SUM(p.citations) AS FLOAT) / COUNT(DISTINCT p.id), 1) as avg_citations_per_paper
            FROM funding_opportunities fo
            JOIN papers p ON fo.paper_id = p.id
            WHERE fo.funder_name != ''
            GROUP BY fo.funder_name
            HAVING total_papers > 2
            ORDER BY avg_citations_per_paper DESC, total_papers DESC
            LIMIT ?
        """, (limit,)).fetchall()

        # Rising Star Scholars (Velocity)
        rising_stars = db.execute("""
            SELECT a.id, a.name, ss.total_citations, ss.velocity_score, ss.total_papers
            FROM scholar_stats ss
            JOIN authors a ON ss.author_id = a.id
            ORDER BY ss.velocity_score DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return {
            "funder_roi": rows_to_list(roi_stats),
            "rising_stars": rows_to_list(rising_stars)
        }

# ─── Methods & Tools ──────────────────────────────────────────────────

@app.get("/api/methods")
def methods(
    group: str = Query("libraries"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    search: str = Query("", max_length=200),
    sort: str = Query("count"),
    dir: str = Query("desc")
):
    return get_or_compute(("methods", group.lower(), limit, offset, search.strip(), sort.lower(), dir.lower()), AGG_TTL,
                          lambda: _compute_methods(group, limit, offset, search, sort, dir))


def _compute_methods(group: str, limit: int, offset: int, search: str, sort: str, dir: str):
    with get_db() as db:
        # Map group to categories
        categories_map = {
            "libraries": ("python_lib", "r_package"),
            "software": ("software", "gis"),
            "methods": ("method", "ai_ml", "other")
        }
        
        target_cats = categories_map.get(group.lower(), ("python_lib", "r_package"))
        placeholders = ",".join("?" for _ in target_cats)
        category_filter = f"category IN ({placeholders})"
        cat_params = list(target_cats)

        if search.strip():
            where = f"WHERE {category_filter} AND method_name LIKE ?"
            params_list = cat_params + [f"%{search.strip()}%", limit, offset]
            count_params = cat_params + [f"%{search.strip()}%"]
        else:
            where = f"WHERE {category_filter}"
            params_list = cat_params + [limit, offset]
            count_params = cat_params

        # Map sorting
        SORT_COLUMNS = {
            "name": "method_name",
            "category": "category",
            "count": "count"
        }
        sort_col = SORT_COLUMNS.get(sort.lower(), "count")
        sort_dir = "ASC" if dir.lower() == "asc" else "DESC"

        all_methods = db.execute(f"""
            SELECT method_name as name, category,
                   LOWER(REPLACE(REPLACE(REPLACE(method_name,' ','-'),'/','-'),'.','')) as slug,
                   COUNT(*) as count
            FROM statistical_methods
            {where}
            GROUP BY method_name, category
            ORDER BY {sort_col} {sort_dir}
            LIMIT ? OFFSET ?
        """, params_list).fetchall()

        total = db.execute(f"""
            SELECT COUNT(*) FROM (
                SELECT method_name
                FROM statistical_methods
                {where}
                GROUP BY method_name, category
            )
        """, count_params).fetchone()[0]

        top_methods = db.execute("""
            SELECT method_name as name, COUNT(*) as count
            FROM statistical_methods
            GROUP BY method_name
            ORDER BY count DESC
            LIMIT 20
        """).fetchall()

        by_category = db.execute("""
            SELECT category, COUNT(*) as count
            FROM statistical_methods
            GROUP BY category
            ORDER BY count DESC
        """).fetchall()

        # Top tools growth over time
        yearly_usage = db.execute("""
            SELECT p.year, sm.method_name as name, COUNT(*) as count
            FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            WHERE p.year >= 2010 AND p.year <= ? AND sm.method_name IN (
                SELECT method_name FROM statistical_methods GROUP BY method_name ORDER BY COUNT(*) DESC LIMIT 5
            )
            GROUP BY p.year, sm.method_name
            ORDER BY p.year, count DESC
        """, (YEAR_CEILING,)).fetchall()

        return {
            "total_methods": total,
            "all_methods": [
                {**dict(r), "slug": method_slug(r["name"])} for r in all_methods
            ],
            "top_methods": [
                {**dict(r), "slug": method_slug(r["name"])} for r in top_methods
            ],
            "by_category": rows_to_list(by_category),
            "yearly_usage": rows_to_list(yearly_usage),
        }


# ─── Method / Tool Detail ────────────────────────────────────────────────

@app.get("/api/methods/{slug}")
def method_detail(slug: str):
    """Full profile for a single method, library, or software tool."""
    match = _method_slug_index().get(slug)
    if not match:
        raise HTTPException(status_code=404, detail=f"Method '{slug}' not found")
    return get_or_compute(("method_detail", slug), AGG_TTL, lambda: _compute_method_detail(slug, *match))


METHOD_LIST_LIMIT = 60


def _compute_method_detail(slug: str, canonical_name: str, category: str):
    with get_db() as db:
        usage_count = db.execute(
            "SELECT COUNT(*) FROM statistical_methods WHERE method_name=?", (canonical_name,)
        ).fetchone()[0]

        yearly = db.execute("""
            SELECT p.year, COUNT(*) as count
            FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            WHERE sm.method_name=? AND p.year >= 2000 AND p.year <= ?
            GROUP BY p.year
            ORDER BY p.year
        """, (canonical_name, YEAR_CEILING)).fetchall()

        top_topics = db.execute("""
            SELECT p.topic_slug, t.name AS topic_name, COUNT(*) as count
            FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            LEFT JOIN topics t ON t.slug = p.topic_slug
            WHERE sm.method_name=? AND p.topic_slug IS NOT NULL
            GROUP BY p.topic_slug
            ORDER BY count DESC
            LIMIT ?
        """, (canonical_name, METHOD_LIST_LIMIT)).fetchall()

        # DISTINCT: a paper can mention the same tool more than once.
        top_papers = db.execute("""
            SELECT DISTINCT p.id, p.title, p.year, p.citations, p.doi, p.journal, p.topic_slug
            FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            WHERE sm.method_name=?
            ORDER BY p.citations DESC
            LIMIT ?
        """, (canonical_name, METHOD_LIST_LIMIT)).fetchall()

        co_used = db.execute("""
            SELECT sm2.method_name as name, sm2.category, COUNT(*) as count
            FROM statistical_methods sm
            JOIN statistical_methods sm2 ON sm.paper_id = sm2.paper_id
                AND sm2.method_name != sm.method_name
                AND sm2.category = sm.category
            WHERE sm.method_name=?
            GROUP BY sm2.method_name, sm2.category
            ORDER BY count DESC
            LIMIT ?
        """, (canonical_name, METHOD_LIST_LIMIT)).fetchall()

        co_tools = db.execute("""
            SELECT sm2.method_name as name, sm2.category, COUNT(*) as count
            FROM statistical_methods sm
            JOIN statistical_methods sm2 ON sm.paper_id = sm2.paper_id
                AND sm2.method_name != sm.method_name
                AND sm2.category != sm.category
            WHERE sm.method_name=?
            GROUP BY sm2.method_name, sm2.category
            ORDER BY count DESC
            LIMIT ?
        """, (canonical_name, METHOD_LIST_LIMIT)).fetchall()

        top_institutions = db.execute("""
            SELECT i.name as inst_name, i.slug, COUNT(DISTINCT p.id) as count
            FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            JOIN paper_institutions pi ON pi.paper_id = p.id
            JOIN institutions i ON i.slug = pi.institution_slug
            WHERE sm.method_name=?
            GROUP BY i.slug
            ORDER BY count DESC
        """, (canonical_name,)).fetchall()

        year_range = db.execute("""
            SELECT MIN(p.year), MAX(p.year)
            FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            WHERE sm.method_name=? AND p.year > 1990 AND p.year <= ?
        """, (canonical_name, YEAR_CEILING)).fetchone()

        recent_count = db.execute("""
            SELECT COUNT(*) FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            WHERE sm.method_name=? AND p.year >= ?
        """, (canonical_name, YEAR_CEILING - 3)).fetchone()[0]

        prior_count = db.execute("""
            SELECT COUNT(*) FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            WHERE sm.method_name=? AND p.year >= ? AND p.year < ?
        """, (canonical_name, YEAR_CEILING - 6, YEAR_CEILING - 3)).fetchone()[0]

        growth_pct = 0
        if prior_count > 0:
            growth_pct = round((recent_count - prior_count) / prior_count * 100, 1)
        elif recent_count > 0:
            growth_pct = 100.0

        return {
            "slug": slug,
            "name": canonical_name,
            "category": category,
            "usage_count": usage_count,
            "first_year": year_range[0] if year_range else None,
            "last_year": year_range[1] if year_range else None,
            "recent_count": recent_count,
            "prior_count": prior_count,
            "growth_pct": growth_pct,
            "yearly_usage": rows_to_list(yearly),
            "top_topics": rows_to_list(top_topics),
            "top_papers": rows_to_list(top_papers),
            "co_used": [{**dict(r), "slug": method_slug(r["name"])} for r in co_used],
            "co_tools": [{**dict(r), "slug": method_slug(r["name"])} for r in co_tools],
            "top_institutions": rows_to_list(top_institutions),
        }


@app.get("/api/methods/{slug}/institutions/{inst_slug}")
def method_institution_papers(slug: str, inst_slug: str, limit: int = Query(100, ge=1, le=500)):
    """Papers from one institution that use a specific method (most cited first)."""
    match = _method_slug_index().get(slug)
    if not match:
        raise HTTPException(status_code=404, detail=f"Method '{slug}' not found")
    with get_db() as db:
        papers = db.execute(f"""
            SELECT DISTINCT p.id, p.title, p.summary, p.year, p.citations, p.topic_slug,
                   {authors_sql(3)} as authors
            FROM statistical_methods sm
            JOIN papers p ON sm.paper_id = p.id
            JOIN paper_institutions pi ON pi.paper_id = p.id
            WHERE sm.method_name=? AND pi.institution_slug=?
            ORDER BY p.citations DESC
            LIMIT ?
        """, (match[0], inst_slug, limit)).fetchall()
        return rows_to_list(papers)


# ─── Health ───────────────────────────────────────────────────────────

@app.get("/api/health")
def health():
    return get_or_compute(("health",), 15, _compute_health)


def _compute_health():
    with get_db() as db:
        expected_count = db.execute("SELECT SUM(expected_count) FROM topics").fetchone()[0] or 9173
        total_in_db = db.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
        analyzed_papers = db.execute(
            "SELECT COUNT(*) FROM papers WHERE summary != '' AND summary IS NOT NULL"
        ).fetchone()[0]

        # analysis_pct = share of ingested papers that have a real AI analysis.
        analysis_pct = round(analyzed_papers / total_in_db * 100, 1) if total_in_db else 0.0
        if analysis_pct > 100.0:
            analysis_pct = 100.0
        # ingest_pct = crawl progress toward the expected corpus target.
        ingest_pct = round(total_in_db / expected_count * 100, 1) if expected_count else 0.0
        if ingest_pct > 100.0:
            ingest_pct = 100.0

        # Use paper_institutions join — the papers table has no 'institution' column
        total_institutions = db.execute(
            "SELECT COUNT(DISTINCT institution_slug) FROM paper_institutions"
        ).fetchone()[0]
        
        # Calculate DB size
        db_size_mb = 0
        if DB_PATH.exists():
            db_size_mb = round(DB_PATH.stat().st_size / (1024 * 1024), 2)
            
        # Check SQLite WAL mode and write capability
        write_healthy = True
        try:
            db.execute("CREATE TEMP TABLE IF NOT EXISTS _health_check (id INT)")
            db.execute("INSERT INTO _health_check VALUES (1)")
            db.execute("DROP TABLE _health_check")
        except Exception:
            write_healthy = False

        # Check FTS5 integrity
        fts5_healthy = True
        try:
            db.execute("SELECT rowid FROM papers_fts LIMIT 1")
        except Exception:
            fts5_healthy = False

        # Get table stats (strictly whitelisted table names)
        ALLOWED_TABLES = {
            "papers", "authors", "topics", "institutions",
            "paper_institutions", "commercialization_opps",
            "funding_opportunities", "statistical_methods", "keywords",
        }
        table_stats = []
        for table in sorted(ALLOWED_TABLES):
            try:
                # Query safely from whitelisted set
                count = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                table_stats.append({"name": table, "count": count})
            except Exception:
                pass

        return {
            "status": "ok" if (write_healthy and fts5_healthy) else "degraded",
            "system_status": "Operational" if (write_healthy and fts5_healthy) else "Degraded",
            "db_path": DB_PATH.name,
            "db_size_mb": db_size_mb,
            "write_healthy": write_healthy,
            "fts5_healthy": fts5_healthy,
            "total_papers": total_in_db,
            "total_institutions": total_institutions,
            "analyzed_papers": analyzed_papers,
            "expected_count": expected_count,
            "analysis_pct": analysis_pct,
            "ingest_pct": ingest_pct,
            "successful_papers": analyzed_papers,
            "table_stats": table_stats
        }

@app.get("/api/graph")
def graph_data(min_papers: int = Query(5, ge=0, le=5000, description="Minimum paper count threshold")):
    """Returns network graph data connecting topics and institutions based on paper co-occurrences."""
    return get_or_compute(("graph", min_papers), AGG_TTL, lambda: _compute_graph(min_papers))


def _compute_graph(min_papers: int):
    with get_db() as db:
        # Get institutions with count >= min_papers
        institutions = db.execute("""
            SELECT i.slug, i.name, COUNT(DISTINCT pi.paper_id) as count
            FROM institutions i
            JOIN paper_institutions pi ON i.slug = pi.institution_slug
            GROUP BY i.slug
            HAVING count >= ?
            ORDER BY count DESC LIMIT 100
        """, (min_papers,)).fetchall()

        inst_slugs = [i["slug"] for i in institutions]

        # Get topics with count >= min_papers
        topics = db.execute("""
            SELECT t.slug, t.name, COUNT(DISTINCT p.id) as count, SUM(p.citations) as total_citations
            FROM topics t
            JOIN papers p ON t.slug = p.topic_slug
            GROUP BY t.slug
            HAVING count >= ?
            ORDER BY count DESC LIMIT 100
        """, (min_papers,)).fetchall()

        topic_slugs = [t["slug"] for t in topics]

        # Get links
        links_data = db.execute("""
            SELECT p.topic_slug as source, pi.institution_slug as target, COUNT(DISTINCT p.id) as value
            FROM papers p
            JOIN paper_institutions pi ON p.id = pi.paper_id
            WHERE p.topic_slug IS NOT NULL
            GROUP BY p.topic_slug, pi.institution_slug
            HAVING value > 0
        """).fetchall()

        nodes = []
        for i in institutions:
            nodes.append({
                "id": i["slug"], 
                "name": i["name"], 
                "group": 2, 
                "value": i["count"],
                "type": "Institution"
            })
            
        for t in topics:
            c = t["total_citations"] or 0
            avg_c = round(c / t["count"], 1) if t["count"] > 0 else 0
            nodes.append({
                "id": t["slug"], 
                "name": t["name"], 
                "group": 1, 
                "value": t["count"],
                "total_citations": c,
                "avg_citations": avg_c,
                "type": "Research Topic"
            })

        links = []
        for l in links_data:
            if l["source"] in topic_slugs and l["target"] in inst_slugs:
                links.append({
                    "source": l["source"],
                    "target": l["target"],
                    "value": l["value"]
                })

        return {"nodes": nodes, "links": links}

class LitReviewRequest(BaseModel):
    query: str = Field("", max_length=500)
    topics: List[str] = Field(default_factory=list, max_length=50)
    year_from: int = Field(1990, ge=1800, le=2100)
    year_to: int = Field(default_factory=lambda: date.today().year + 1, ge=1800, le=2100)
    limit: int = Field(10, ge=1, le=500)

@app.post("/api/lit-review/generate", dependencies=[Depends(require_api_key)])
def generate_lit_review(request: LitReviewRequest, req: Request):
    limiter.check(req, "lit_review", max_requests=10, window_seconds=60)
    
    with get_db() as db:
        # Quote every token so FTS operators in user text can't break MATCH
        raw_query = request.query.strip()
        safe_fts_query = fts_query(raw_query)
        
        # Max limit bounding (capped at 500 to prevent context bombs and memory exhaustion)
        limit = max(1, min(500, request.limit))

        # Search for top relevant papers
        query_params = []
        if safe_fts_query:
            q_fts = safe_fts_query
            q_like = f"%{raw_query}%"
            query_params = [q_fts, q_like]
            topic_cond = "1=1"
            if request.topics:
                placeholders = ",".join(["?"] * len(request.topics))
                topic_cond = f"p.topic_slug IN ({placeholders})"
                query_params.extend(request.topics)
                
            query_params.extend([request.year_from, request.year_to, limit])
            
            sql = f"""
                SELECT p.id, p.title, p.year, p.summary, p.citations
                FROM papers p
                WHERE p.id IN (
                    SELECT id FROM papers_fts WHERE papers_fts MATCH ?
                    UNION
                    SELECT pa.paper_id FROM paper_authors pa JOIN authors a ON pa.author_id = a.id WHERE a.name LIKE ?
                )
                AND {topic_cond}
                AND (p.year >= ? AND p.year <= ?)
                ORDER BY p.citations DESC
                LIMIT ?
            """
        else:
            topic_cond = "1=1"
            if request.topics:
                placeholders = ",".join(["?"] * len(request.topics))
                topic_cond = f"p.topic_slug IN ({placeholders})"
                query_params.extend(request.topics)
            
            query_params.extend([request.year_from, request.year_to, limit])
            
            sql = f"""
                SELECT p.id, p.title, p.year, p.summary, p.citations
                FROM papers p
                WHERE {topic_cond}
                AND (p.year >= ? AND p.year <= ?)
                ORDER BY p.citations DESC
                LIMIT ?
            """
            
        rows = db.execute(sql, query_params).fetchall()
        papers = rows_to_list(rows)
        
        if not papers:
            def fallback_generate():
                yield f"data: {json.dumps({'type': 'sources', 'data': []})}\n\n"
                msg = "No relevant academic papers were found matching your exact criteria in our database. Consider broadening your search terms, removing topic filters, or expanding the year range."
                yield f"data: {json.dumps({'type': 'content', 'data': msg})}\n\n"
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
            return StreamingResponse(fallback_generate(), media_type="text/event-stream")
            
        # Build prompt for LLM
        context = ""
        for idx, p in enumerate(papers, 1):
            if idx <= 150:
                summary = p.get('summary') or "No summary available."
                if len(summary) > 1500:
                    summary = summary[:1497] + "..."
                context += f"[{idx}] Title: {p.get('title', 'Unknown')}\nYear: {p.get('year', 'Unknown')}\nSummary: {summary}\n\n"
            else:
                context += f"[{idx}] Title: {p.get('title', 'Unknown')}\nYear: {p.get('year', 'Unknown')}\n\n"
            
        system_prompt = (
            "You are an expert academic researcher. "
            "Write a cohesive, professional literature review synthesizing the following papers. "
            "Format your response in Markdown with appropriate headings and bullet points. "
            "Cite the papers inline using [1], [2], etc. "
            "Identify overarching themes, methodologies, and research gaps."
        )
        
        user_prompt = f"Research Query: {request.query}\n\nSource Papers:\n{context}"
        
        def generate():
            try:
                yield f"data: {json.dumps({'type': 'sources', 'data': papers})}\n\n"
                from engine.gemini_client import GeminiClient
                client = GeminiClient()
                for chunk in client.analyze_stream(system_prompt, user_prompt, response_format="text/plain"):
                    yield f"data: {json.dumps({'type': 'content', 'data': chunk})}\n\n"
            except GeneratorExit:
                return
            except Exception as e:
                yield f"data: {json.dumps({'type': 'error', 'data': str(e)})}\n\n"
            finally:
                try:
                    yield f"data: {json.dumps({'type': 'done'})}\n\n"
                except GeneratorExit:
                    pass
                
        return StreamingResponse(generate(), media_type="text/event-stream")


# ─── Brain Intelligence Endpoints (DeepSeek v4 Flash) ────────────────

def _require_key_for_force(force: bool, x_api_key: Optional[str]) -> None:
    """Regenerating AI syntheses costs money: gate ``force=true`` behind the API key."""
    if force:
        require_api_key(x_api_key)


@app.get("/api/topics/{slug}/synthesis")
def get_topic_synthesis(slug: str, force: bool = False, x_api_key: Optional[str] = Header(None, alias="X-API-Key")):
    _require_key_for_force(force, x_api_key)
    from engine.brain_engine import synthesize_topic
    try:
        return synthesize_topic(slug, force=force)
    except HTTPException:
        raise
    except ValueError as e:
        if "not found" in str(e).lower():
            raise HTTPException(404, str(e))
        raise HTTPException(500, f"Error generating topic synthesis: {str(e)}")
    except Exception as e:
        raise HTTPException(500, f"Error generating topic synthesis: {str(e)}")


@app.get("/api/institutions/{slug}/intelligence")
def get_institution_intelligence(slug: str, force: bool = False, x_api_key: Optional[str] = Header(None, alias="X-API-Key")):
    _require_key_for_force(force, x_api_key)
    from engine.brain_engine import audit_institution
    try:
        return audit_institution(slug, force=force)
    except HTTPException:
        raise
    except ValueError as e:
        if "not found" in str(e).lower():
            raise HTTPException(404, str(e))
        raise HTTPException(500, f"Error generating institution intelligence: {str(e)}")
    except Exception as e:
        raise HTTPException(500, f"Error generating institution intelligence: {str(e)}")


@app.get("/api/scholars/{author_id}/intelligence")
def get_scholar_intelligence(author_id: int, force: bool = False, x_api_key: Optional[str] = Header(None, alias="X-API-Key")):
    _require_key_for_force(force, x_api_key)
    from engine.brain_engine import audit_scholar
    try:
        return audit_scholar(author_id, force=force)
    except HTTPException:
        raise
    except ValueError as e:
        if "not found" in str(e).lower():
            raise HTTPException(404, str(e))
        raise HTTPException(500, f"Error generating scholar intelligence: {str(e)}")
    except Exception as e:
        raise HTTPException(500, f"Error generating scholar intelligence: {str(e)}")


@app.get("/api/brain/national-audit")
def get_national_brain_audit(force: bool = False, x_api_key: Optional[str] = Header(None, alias="X-API-Key")):
    _require_key_for_force(force, x_api_key)
    from engine.brain_engine import get_national_audit
    try:
        return get_national_audit(force=force)
    except HTTPException:
        raise
    except ValueError as e:
        if "not found" in str(e).lower():
            raise HTTPException(404, str(e))
        raise HTTPException(500, f"Error fetching national audit: {str(e)}")
    except Exception as e:
        raise HTTPException(500, f"Error fetching national audit: {str(e)}")


class BrainChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    history: Optional[List[dict]] = Field(default_factory=list, max_length=40)


@app.post("/api/brain/chat", dependencies=[Depends(require_api_key)])
def brain_chat_endpoint(request: BrainChatRequest, req: Request):
    limiter.check(req, "brain_chat", max_requests=30, window_seconds=60)
    from engine.brain_engine import stream_brain_chat
    return StreamingResponse(
        stream_brain_chat(request.message, request.history),
        media_type="text/event-stream"
    )



