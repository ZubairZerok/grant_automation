"""
api/agrotech.py
===============
AgroTech · AgroMecha · Robotics venture section.

Serves the curated 37k-idea AgroTech catalogue
(``data/exports/agrotech_product_ideas.json.gz``) enriched with a
robotics / mechanization / sensing taxonomy (``engine/agrotech_taxonomy.py``).

The catalogue is loaded once into memory in a background thread at start-up;
filtering 37k dicts in Python takes a few milliseconds, and evidence (origin
papers, researchers, institutions) is joined live from the main database.
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import logging
import re
import threading
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from api.cache import get_or_compute
from api.db import ROOT, get_db, rows_to_list
from api.rate_limiter import limiter
from engine import agrotech_taxonomy as tax

logger = logging.getLogger("scholarinsyt.agrotech")

router = APIRouter(prefix="/api/agrotech", tags=["agrotech"])

CATALOG_PATH = ROOT / "data" / "exports" / "agrotech_product_ideas.json.gz"
TRACK_CACHE_PATH = ROOT / "data" / "exports" / "agrotech_tracks.json.gz"

_STOPWORDS = set(
    """a an the and or of for to in on with by from as at into via using based low cost low-cost
    that this these those is are be can will its their it which who use used system systems platform
    platforms product products service services tool tools kit kits solution solutions bangladesh
    bangladeshi farmers farmer small smallholder smallholders scale local rural affordable design
    develop build create commercialize offer sell provide app apps mobile data digital smart""".split()
)
_TOKEN_RE = re.compile(r"[a-z][a-z0-9\-]{2,}")


def _tokens(text: str) -> frozenset:
    return frozenset(t for t in _TOKEN_RE.findall((text or "").lower()) if t not in _STOPWORDS)


_STACK_SEP = re.compile(r"[;,\n]|(?<!\w)/(?!\w)|\s+\+\s+|\s+and\s+|\s+with\s+")


def _split_stack(stack: str) -> List[str]:
    """Split a free-text tech stack into components, never inside parentheses.

    "Mobile app (iOS, Android), edge GPU (e.g. Jetson)" ->
    ["Mobile app (iOS, Android)", "edge GPU (e.g. Jetson)"]
    """
    if not stack:
        return []
    parts, buf, depth, i = [], [], 0, 0
    while i < len(stack):
        ch = stack[i]
        if ch in "([":
            depth += 1
        elif ch in ")]" and depth:
            depth -= 1
        if depth == 0:
            m = _STACK_SEP.match(stack, i)
            if m and m.end() > i:
                parts.append("".join(buf))
                buf = []
                i = m.end()
                continue
        buf.append(ch)
        i += 1
    parts.append("".join(buf))
    out, seen = [], set()
    for p in parts:
        p = p.strip(" .-–:")
        if p.count("(") > p.count(")"):
            p += ")"
        if 2 < len(p) <= 70 and p.lower() not in seen:
            seen.add(p.lower())
            out.append(p)
    return out[:14]


class _Store:
    def __init__(self) -> None:
        self.ready = threading.Event()
        self.error: Optional[str] = None
        self.ideas: List[dict] = []
        self.by_id: Dict[int, dict] = {}
        self.suites: List[dict] = []
        self.meta: dict = {}
        self.loaded_at: float = 0.0
        self.load_seconds: float = 0.0
        self._lock = threading.Lock()
        self._started = False

    # ── loading ────────────────────────────────────────────────────────────
    def start(self) -> None:
        with self._lock:
            if self._started:
                return
            self._started = True
        threading.Thread(target=self._load, name="agrotech-loader", daemon=True).start()

    def _load_track_cache(self, catalog_size: int) -> Optional[dict]:
        try:
            with gzip.open(TRACK_CACHE_PATH, "rt", encoding="utf-8") as fh:
                cache = json.load(fh)
            if cache.get("version") == tax.TAXONOMY_VERSION and cache.get("catalog_size") == catalog_size:
                return cache["tracks"]
        except FileNotFoundError:
            pass
        except Exception as exc:  # corrupted cache -> recompute
            logger.warning("Ignoring agrotech track cache: %s", exc)
        return None

    def _write_track_cache(self, catalog_size: int, tracks: dict) -> None:
        try:
            tmp = TRACK_CACHE_PATH.with_suffix(".tmp")
            with gzip.open(tmp, "wt", encoding="utf-8") as fh:
                json.dump({"version": tax.TAXONOMY_VERSION, "catalog_size": catalog_size, "tracks": tracks}, fh, separators=(",", ":"))
            tmp.replace(TRACK_CACHE_PATH)
        except OSError as exc:  # read-only deployment: fine, recompute next boot
            logger.info("Could not persist agrotech track cache: %s", exc)

    def _load(self) -> None:
        t0 = time.time()
        try:
            catalog_size = CATALOG_PATH.stat().st_size
            with gzip.open(CATALOG_PATH, "rt", encoding="utf-8") as fh:
                raw = json.load(fh)
            cached_tracks = self._load_track_cache(catalog_size)
            computed: Dict[str, list] = {}

            ideas: List[dict] = []
            for it in raw.get("ideas", []):
                key = str(it["id"])
                if cached_tracks and key in cached_tracks:
                    tracks, pillar, hardware = cached_tracks[key]
                else:
                    tracks, pillar, hardware = tax.classify(
                        it.get("idea", ""), it.get("tech_stack", ""), it.get("raw_type", ""), it.get("category", "")
                    )
                computed[key] = [tracks, pillar, bool(hardware)]
                blob = " ".join(
                    str(it.get(f) or "")
                    for f in ("idea", "tech_stack", "target_customers", "revenue_model", "top_paper_title", "sector", "category")
                ).lower()
                ideas.append({
                    **it,
                    "tracks": tracks,
                    "pillar": pillar,
                    "is_hardware": bool(hardware),
                    "score_pct": int(round((it.get("score") or 0) / tax.MAX_SCORE * 100)),
                    "_blob": blob,
                    "_tokens": _tokens(f"{it.get('idea', '')} {it.get('tech_stack', '')}"),
                })

            if not cached_tracks or len(cached_tracks) != len(computed):
                self._write_track_cache(catalog_size, computed)

            self.ideas = ideas
            self.by_id = {i["id"]: i for i in ideas}
            self.suites = raw.get("flagship_suites", [])
            self.meta = raw.get("metadata", {})
            self.loaded_at = time.time()
            self.load_seconds = round(self.loaded_at - t0, 2)
            logger.info("AgroTech catalogue ready: %d ideas in %.2fs", len(ideas), self.load_seconds)
        except Exception as exc:  # surfaced via 503 to callers
            logger.exception("AgroTech catalogue failed to load")
            self.error = str(exc)
        finally:
            self.ready.set()

    def wait(self, timeout: float = 60.0) -> None:
        self.start()
        if not self.ready.wait(timeout):
            raise HTTPException(503, "AgroTech catalogue is still loading — retry in a few seconds.")
        if self.error:
            raise HTTPException(503, f"AgroTech catalogue unavailable: {self.error}")


store = _Store()


def start_loading() -> None:
    store.start()


# ─── helpers ───────────────────────────────────────────────────────────────

SORTS = {
    "score": lambda i: (i.get("score") or 0, i.get("max_citations") or 0),
    "citations": lambda i: (i.get("max_citations") or 0, i.get("score") or 0),
    "recent": lambda i: (i.get("latest_year") or 0, i.get("score") or 0),
    "papers": lambda i: (i.get("paper_count") or 0, i.get("score") or 0),
    "alpha": lambda i: (i.get("idea") or "").lower(),
}


def _public(i: dict) -> dict:
    return {k: v for k, v in i.items() if not k.startswith("_")}


def _card(i: dict) -> dict:
    return {
        "id": i["id"],
        "idea": i.get("idea"),
        "category": i.get("category"),
        "raw_type": i.get("raw_type"),
        "sector": i.get("sector"),
        "pillar": i.get("pillar"),
        "tracks": i.get("tracks"),
        "is_hardware": i.get("is_hardware"),
        "feasibility": i.get("feasibility"),
        "impact": i.get("impact"),
        "score": i.get("score"),
        "score_pct": i.get("score_pct"),
        "paper_count": i.get("paper_count"),
        "max_citations": i.get("max_citations"),
        "latest_year": i.get("latest_year"),
        "target_customers": i.get("target_customers"),
        "revenue_model": i.get("revenue_model"),
        "tech_chips": _split_stack(i.get("tech_stack") or "")[:6],
        "top_paper_title": i.get("top_paper_title"),
        "flagship_suite": i.get("flagship_suite"),
    }


def _match(i: dict, terms: List[str], sector: str, category: str, feasibility: str,
           impact: str, hardware: Optional[int], min_score: int, suite_only: bool) -> bool:
    if sector and i.get("sector") != sector:
        return False
    if category and i.get("category") != category:
        return False
    if feasibility and i.get("feasibility") != feasibility:
        return False
    if impact and i.get("impact") != impact:
        return False
    if hardware is not None and bool(i.get("is_hardware")) != bool(hardware):
        return False
    if min_score and (i.get("score") or 0) < min_score:
        return False
    if suite_only and not i.get("flagship_suite"):
        return False
    blob = i["_blob"]
    return all(t in blob for t in terms)


def _search_terms(q: str) -> List[str]:
    return [t for t in re.split(r"\s+", (q or "").strip().lower()) if t][:8]


def _validate_choice(value: str, allowed, name: str) -> str:
    if value and value not in allowed:
        raise HTTPException(422, f"Unknown {name} '{value}'.")
    return value


def _parse_pillars(pillar: str) -> frozenset:
    """``pillar`` may be one id or a comma-separated list (e.g. ``robotics,agromecha``)."""
    ids = frozenset(p.strip() for p in (pillar or "").split(",") if p.strip())
    unknown = ids - set(tax.PILLAR_IDS)
    if unknown:
        raise HTTPException(422, f"Unknown pillar '{sorted(unknown)[0]}'.")
    return ids


def _filtered(q: str, pillars: frozenset, track: str, sector: str, category: str, feasibility: str, impact: str,
              hardware: Optional[int], min_score: int, suite_only: bool):
    """Return (base_without_pillar_track, results, pillar_counts, track_counts)."""
    terms = _search_terms(q)
    base = [i for i in store.ideas if _match(i, terms, sector, category, feasibility, impact, hardware, min_score, suite_only)]
    pillar_counts = Counter(i["pillar"] for i in base)
    in_pillar = [i for i in base if not pillars or i["pillar"] in pillars]
    track_counts = Counter(t for i in in_pillar for t in i["tracks"])
    results = [i for i in in_pillar if not track or track in i["tracks"]]
    return base, results, pillar_counts, track_counts


# ─── endpoints ─────────────────────────────────────────────────────────────

@router.get("/taxonomy")
def taxonomy():
    return {
        "version": tax.TAXONOMY_VERSION,
        "pillars": tax.PILLARS,
        "tracks": [{k: v for k, v in t.items() if k != "pattern"} for t in tax.TRACKS],
        "max_score": tax.MAX_SCORE,
    }


@router.get("/overview")
def overview():
    store.wait()

    def compute():
        ideas = store.ideas
        focus = [i for i in ideas if i["pillar"] in ("robotics", "agromecha")]
        hardware = [i for i in ideas if i["is_hardware"]]

        pillars = []
        for p in tax.PILLARS:
            members = [i for i in ideas if i["pillar"] == p["id"]]
            hh = sum(1 for i in members if i.get("feasibility") == "High" and i.get("impact") == "High")
            pillars.append({
                **p,
                "count": len(members),
                "hardware_count": sum(1 for i in members if i["is_hardware"]),
                "high_high": hh,
                "avg_score_pct": round(sum(i["score_pct"] for i in members) / len(members), 1) if members else 0,
            })

        track_counter = Counter(t for i in ideas for t in i["tracks"])
        track_scores = defaultdict(list)
        for i in ideas:
            for t in i["tracks"]:
                track_scores[t].append(i["score_pct"])
        tracks = [
            {
                "id": t["id"], "label": t["label"], "pillar": t["pillar"],
                "count": track_counter.get(t["id"], 0),
                "avg_score_pct": round(sum(track_scores[t["id"]]) / len(track_scores[t["id"]]), 1) if track_scores[t["id"]] else 0,
            }
            for t in tax.TRACKS
        ]

        sectors = Counter(i.get("sector") or "Other" for i in ideas)
        sector_pillar: Dict[str, Counter] = defaultdict(Counter)
        for i in ideas:
            sector_pillar[i.get("sector") or "Other"][i["pillar"]] += 1

        fi_matrix = Counter((i.get("feasibility") or "?", i.get("impact") or "?") for i in focus)

        def top(members, n=6):
            return [_card(i) for i in sorted(members, key=SORTS["score"], reverse=True)[:n]]

        def showcase(pillar: str, core_tracks: set, n: int = 6):
            # Lead with physical machines on the pillar's core tracks (an actual
            # weeding robot beats a phone app that merely uses a vision model),
            # then top up with the rest of the pillar.
            core = [i for i in ideas if i["pillar"] == pillar and i["is_hardware"] and core_tracks & set(i["tracks"])]
            picked = top(core, n)
            if len(picked) < n:
                seen = {c["id"] for c in picked}
                rest = [i for i in ideas if i["pillar"] == pillar and i["id"] not in seen]
                picked += top(rest, n - len(picked))
            return picked

        spotlight = {
            "robotics": showcase("robotics", {"robotics", "drones"}),
            "agromecha": showcase("agromecha", {"field_machinery", "postharvest_machinery", "irrigation",
                                                "livestock_automation", "aqua_automation"}),
            "sensing": showcase("sensing", {"iot_sensors"}),
        }

        tech_counter: Counter = Counter()
        for i in focus:
            for chip in _split_stack(i.get("tech_stack") or ""):
                norm = chip.lower()
                if len(norm) <= 32:
                    tech_counter[norm] += 1
        top_tech = [{"name": k, "count": v} for k, v in tech_counter.most_common(30)]

        years = Counter(i.get("latest_year") for i in focus if i.get("latest_year"))
        year_series = [{"year": y, "count": years[y]} for y in sorted(years) if 2000 <= y <= 2030]

        with get_db() as db:
            focus_ids = [i["id"] for i in focus]
            evidence_papers = 0
            for chunk_start in range(0, len(focus_ids), 900):
                chunk = focus_ids[chunk_start:chunk_start + 900]
                ph = ",".join("?" * len(chunk))
                evidence_papers += db.execute(
                    f"SELECT COUNT(DISTINCT paper_id) FROM commercialization_opp_papers WHERE opp_id IN ({ph})", chunk
                ).fetchone()[0]

        return {
            "totals": {
                "ideas": len(ideas),
                "hardware": len(hardware),
                "robotics": sum(1 for i in ideas if i["pillar"] == "robotics"),
                "agromecha": sum(1 for i in ideas if i["pillar"] == "agromecha"),
                "focus": len(focus),
                "focus_high_high": sum(1 for i in focus if i.get("feasibility") == "High" and i.get("impact") == "High"),
                "focus_evidence_papers": evidence_papers,
                "flagship_suites": len(store.suites),
                "sectors": len(sectors),
            },
            "pillars": pillars,
            "tracks": tracks,
            "sectors": [{"name": k, "count": v, "by_pillar": dict(sector_pillar[k])} for k, v in sectors.most_common()],
            "feasibility_impact": [{"feasibility": f, "impact": im, "count": c} for (f, im), c in fi_matrix.most_common()],
            "spotlight": spotlight,
            "top_tech": top_tech,
            "evidence_years": year_series,
            "source": {
                "catalog": CATALOG_PATH.name,
                "taxonomy_version": tax.TAXONOMY_VERSION,
                "catalog_metadata": store.meta,
                "loaded_in_seconds": store.load_seconds,
            },
        }

    return get_or_compute(("agrotech", "overview", store.loaded_at), 3600, compute)


@router.get("/ideas")
def list_ideas(
    q: str = Query("", max_length=200),
    pillar: str = Query("", max_length=80),
    track: str = Query(""),
    sector: str = Query("", max_length=120),
    category: str = Query("", max_length=120),
    feasibility: str = Query("", max_length=40),
    impact: str = Query("", max_length=40),
    hardware: Optional[int] = Query(None, ge=0, le=1),
    min_score: int = Query(0, ge=0, le=100),
    suite_only: bool = Query(False),
    sort: str = Query("score"),
    dir: str = Query("desc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1, le=10000),
    limit: int = Query(24, ge=1, le=100),
):
    store.wait()
    pillars = _parse_pillars(pillar)
    _validate_choice(track, set(tax.TRACK_BY_ID), "track")
    _validate_choice(sort, set(SORTS), "sort")

    key = ("agrotech", "list", store.loaded_at, q.strip().lower(), pillars, track, sector, category,
           feasibility, impact, hardware, min_score, suite_only, sort, dir.lower())

    def compute():
        base, results, pillar_counts, track_counts = _filtered(
            q, pillars, track, sector, category, feasibility, impact, hardware, min_score, suite_only
        )
        reverse = dir.lower() != "asc"
        if sort == "alpha":
            reverse = not reverse  # A→Z by default
        ordered = sorted(results, key=SORTS[sort], reverse=reverse)
        return {
            "ids": [i["id"] for i in ordered],
            "facets": {
                "pillars": dict(pillar_counts),
                "tracks": dict(track_counts),
                "sectors": dict(Counter(i.get("sector") for i in results)),
                "feasibility": dict(Counter(i.get("feasibility") for i in results)),
                "impact": dict(Counter(i.get("impact") for i in results)),
                "hardware": sum(1 for i in results if i["is_hardware"]),
                "base_total": len(base),
            },
        }

    data = get_or_compute(key, 600, compute)
    ids = data["ids"]
    total = len(ids)
    start = (page - 1) * limit
    items = [_card(store.by_id[i]) for i in ids[start:start + limit]]
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": max(1, (total + limit - 1) // limit),
        "items": items,
        "facets": data["facets"],
    }


@router.get("/ideas/{idea_id}")
def idea_detail(idea_id: int):
    store.wait()
    idea = store.by_id.get(idea_id)
    if not idea:
        raise HTTPException(404, f"AgroTech idea {idea_id} not found")

    out = _public(idea)
    out["tech_components"] = _split_stack(idea.get("tech_stack") or "")
    out["score_breakdown"] = tax.score_breakdown(
        idea.get("feasibility"), idea.get("impact"), idea.get("max_citations") or 0,
        bool(idea.get("tech_stack")), bool(idea.get("flagship_suite")),
    )
    out["pillar_info"] = next((p for p in tax.PILLARS if p["id"] == idea["pillar"]), None)
    out["track_info"] = [{"id": t, "label": tax.TRACK_BY_ID[t]["label"], "pillar": tax.TRACK_BY_ID[t]["pillar"]} for t in idea["tracks"]]

    with get_db() as db:
        papers = rows_to_list(db.execute("""
            SELECT p.id, p.title, p.year, p.citations, p.journal, p.doi, p.summary,
                   p.research_to_product_pathway, p.bangladesh_context, p.topic_slug, t.name AS topic_name
            FROM commercialization_opp_papers cop
            JOIN papers p ON p.id = cop.paper_id
            LEFT JOIN topics t ON t.slug = p.topic_slug
            WHERE cop.opp_id = ?
            ORDER BY p.citations DESC
            LIMIT 10
        """, (idea_id,)).fetchall())
        paper_ids = [p["id"] for p in papers]
        researchers, institutions = [], []
        if paper_ids:
            ph = ",".join("?" * len(paper_ids))
            researchers = rows_to_list(db.execute(f"""
                SELECT a.id, a.name, MIN(pa.position) AS position,
                       ss.total_papers, ss.total_citations, ss.h_index,
                       a.is_bau_faculty
                FROM paper_authors pa
                JOIN authors a ON a.id = pa.author_id
                LEFT JOIN scholar_stats ss ON ss.author_id = a.id
                WHERE pa.paper_id IN ({ph})
                GROUP BY a.id
                ORDER BY a.is_bau_faculty DESC, MIN(pa.position) ASC, ss.total_citations DESC
                LIMIT 8
            """, paper_ids).fetchall())
            institutions = rows_to_list(db.execute(f"""
                SELECT i.slug, i.name, COUNT(DISTINCT pi.paper_id) AS papers
                FROM paper_institutions pi JOIN institutions i ON i.slug = pi.institution_slug
                WHERE pi.paper_id IN ({ph})
                GROUP BY i.slug ORDER BY papers DESC
            """, paper_ids).fetchall())
    out["papers"] = papers
    out["researchers"] = researchers
    out["institutions"] = institutions

    # Similar ideas: token overlap within the same primary pillar / shared tracks.
    tokens = idea["_tokens"]
    tracks = set(idea["tracks"])
    scored = []
    if tokens:
        for other in store.ideas:
            if other["id"] == idea_id or not (tracks & set(other["tracks"])):
                continue
            ot = other["_tokens"]
            if not ot:
                continue
            inter = len(tokens & ot)
            if inter < 2:
                continue
            sim = inter / len(tokens | ot)
            scored.append((sim, other["score"] or 0, other))
    scored.sort(key=lambda s: (s[0], s[1]), reverse=True)
    out["similar"] = [{**_card(o), "similarity": round(s * 100)} for s, _, o in scored[:6]]

    suite = None
    if idea.get("flagship_suite"):
        name = str(idea["flagship_suite"]).lower()
        suite = next(
            (s for s in store.suites if name in (str(s.get("short_name", "")).lower(), str(s.get("name", "")).lower(), str(s.get("slug", "")).lower())),
            None,
        )
    out["suite"] = (
        {k: suite.get(k) for k in ("id", "name", "short_name", "slug", "tier", "headline", "domain_name")} if suite else None
    )
    return out


@router.get("/suites")
def suites():
    store.wait()
    return {"suites": store.suites}


@router.get("/export")
def export_ideas(
    request: Request,
    q: str = Query("", max_length=200),
    pillar: str = Query("", max_length=80),
    track: str = Query(""),
    sector: str = Query("", max_length=120),
    category: str = Query("", max_length=120),
    feasibility: str = Query("", max_length=40),
    impact: str = Query("", max_length=40),
    hardware: Optional[int] = Query(None, ge=0, le=1),
    min_score: int = Query(0, ge=0, le=100),
    suite_only: bool = Query(False),
):
    limiter.check(request, "agrotech_export", max_requests=20, window_seconds=60)
    store.wait()
    pillars = _parse_pillars(pillar)
    _validate_choice(track, set(tax.TRACK_BY_ID), "track")
    _, results, _, _ = _filtered(q, pillars, track, sector, category, feasibility, impact, hardware, min_score, suite_only)
    results = sorted(results, key=SORTS["score"], reverse=True)
    cols = ["id", "pillar", "tracks", "category", "sector", "idea", "target_customers", "revenue_model",
            "tech_stack", "feasibility", "impact", "score", "paper_count", "max_citations", "latest_year",
            "is_hardware", "top_paper_title"]

    def cell(value):
        # Neutralise spreadsheet formula injection (=, +, -, @ at cell start).
        if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r"):
            return "'" + value
        return value

    def gen():
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(cols)
        yield "﻿" + buf.getvalue()  # BOM so Excel opens UTF-8 (Bangla) correctly
        for start in range(0, len(results), 500):
            buf = io.StringIO()
            w = csv.writer(buf)
            for i in results[start:start + 500]:
                w.writerow([("|".join(i["tracks"]) if c == "tracks" else cell(i.get(c))) for c in cols])
            yield buf.getvalue()

    return StreamingResponse(gen(), media_type="text/csv; charset=utf-8",
                             headers={"Content-Disposition": "attachment; filename=agrotech_ideas.csv"})
