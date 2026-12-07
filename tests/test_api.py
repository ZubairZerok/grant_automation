"""Regression tests for the issues found in the stress test (run: pytest -q)."""
import re
from pathlib import Path

import pytest

from tests.conftest import requires_db

ROOT = Path(__file__).resolve().parent.parent


# ── static checks (no DB needed) ──────────────────────────────────────────

def test_no_ordered_group_concat():
    """GROUP_CONCAT(x ORDER BY y) needs SQLite >= 3.44; Docker/Render ship 3.40."""
    for path in list((ROOT / "api").glob("*.py")) + list((ROOT / "engine").glob("*.py")):
        src = path.read_text(encoding="utf-8")
        assert not re.search(r"GROUP_CONCAT\([^)]*ORDER BY", src), f"non-portable GROUP_CONCAT in {path.name}"


def test_no_hardcoded_secrets():
    pattern = re.compile(r"sk-[A-Za-z0-9]{30,}|R2_SECRET_ACCESS_KEY=[0-9a-f]{32,}")
    for path in ROOT.rglob("*"):
        if path.is_dir() or any(p in path.parts for p in (".git", "node_modules", ".next", "__pycache__")):
            continue
        if path.suffix not in {".py", ".md", ".ts", ".tsx", ".env", ".example", ".yaml", ".yml", ".json"}:
            continue
        if path.stat().st_size > 2_000_000:
            continue
        assert not pattern.search(path.read_text(encoding="utf-8", errors="ignore")), f"secret in {path}"


def test_requirements_cover_runtime_imports():
    reqs = (ROOT / "requirements.txt").read_text().lower()
    for pkg in ("fastapi", "uvicorn", "pydantic", "requests", "python-dotenv", "google-genai"):
        assert pkg in reqs


def test_fts_query_neutralises_operators():
    from api.main import fts_query
    assert fts_query("NOT rice") == '"NOT" AND "rice"*'
    assert fts_query("OR") == '"OR"'
    assert fts_query('"*()') == ""
    assert fts_query("salinity tolerance") == '"salinity" AND "tolerance"*'


def test_taxonomy_classifier():
    from engine.agrotech_taxonomy import classify, score_breakdown
    tracks, pillar, hw = classify("Autonomous weeding robot with camera", "RGB camera, ROS", "Hardware device",
                                  "Hardware, IoT & Smart Machinery")
    assert pillar == "robotics" and "robotics" in tracks and hw
    tracks, pillar, _ = classify("Tractor-mounted raised bed planter for smallholders", "", "Physical product", "")
    assert pillar == "agromecha" and "field_machinery" in tracks
    # Rice "tillers" (plant biology) and plant "collar" must not trigger machinery tracks.
    tracks, _, _ = classify("App recommending tiller seedling age and collar rot control", "", "Mobile app",
                            "Mobile Apps & Digital Extension")
    assert "field_machinery" not in tracks and "livestock_automation" not in tracks
    # "drip loss" (meat/fish quality) and heat pumps are not irrigation.
    tracks, _, _ = classify("Active packaging liner that reduces drip loss in chilled fish", "", "Physical product", "")
    assert "irrigation" not in tracks
    tracks, _, _ = classify("Modular heat pump dryer for mango slices", "", "Hardware device", "")
    assert "irrigation" not in tracks and "postharvest_machinery" in tracks
    tracks, pillar, _ = classify("Solar weather node delivering autonomous irrigation-trigger control", "", "Hardware device", "")
    assert "robotics" not in tracks
    tracks, _, _ = classify("Autonomous robotic mower for orchards", "", "Hardware device", "")
    assert "robotics" in tracks
    # Software / inputs only join a machine pillar when the machine *is* the product.
    _, pillar, _ = classify("A smartphone app 'TeaLeaf Doctor' that uses a trained YOLOv7 model", "", "Mobile app",
                            "Mobile Apps & Digital Extension")
    assert pillar == "digital"
    _, pillar, _ = classify("Citric-acid foliar spray and fertigation additive for rice", "", "Physical product",
                            "Biotech, Smart Inputs & Engineered Products")
    assert pillar != "agromecha"
    _, pillar, _ = classify("Drone spraying service for smallholder rice farmers", "", "Service", "AgTech SaaS & AI Platforms")
    assert pillar == "robotics"
    _, pillar, _ = classify("Supply-chain data product quantifying greenhouse gas footprints", "", "Data service",
                            "Agri Data, GIS & FinTech Platforms")
    assert pillar == "digital"
    _, pillar, _ = classify("Low-cost semi-automatic curd kneading machine for Dhaka cheese", "", "Hardware device",
                            "Hardware, IoT & Smart Machinery")
    assert pillar == "agromecha"
    sb = score_breakdown("High", "High", 500, True, True)
    assert sb["total"] == sb["max"] == 83 and sb["percent"] == 100


# ── API behaviour ─────────────────────────────────────────────────────────

@requires_db
@pytest.mark.parametrize("url", [
    "/api/stats/global", "/api/dashboard", "/api/topics", "/api/institutions", "/api/trends",
    "/api/gaps", "/api/funding", "/api/methods", "/api/graph", "/api/health", "/api/business",
    "/api/agrotech/overview", "/api/agrotech/ideas", "/api/agrotech/taxonomy", "/api/agrotech/suites",
])
def test_endpoints_ok(client, url):
    r = client.get(url)
    assert r.status_code == 200, r.text[:300]


@requires_db
@pytest.mark.parametrize("url", [
    "/api/search?offset=-5", "/api/search?limit=0", "/api/business?page=0", "/api/business?page=-1",
    "/api/gaps?offset=-1", "/api/business/research-tools/traceability?page=0",
    "/api/agrotech/ideas?page=0", "/api/agrotech/ideas?pillar=nope", "/api/agrotech/ideas?sort=nope",
    "/api/scholars?limit=0",
])
def test_invalid_params_rejected(client, url):
    assert client.get(url).status_code == 422


@requires_db
@pytest.mark.parametrize("url", [
    "/api/topics/nope", "/api/institutions/nope", "/api/papers/nope", "/api/methods/nope",
    "/api/topics/nope/synthesis", "/api/institutions/nope/intelligence", "/api/agrotech/ideas/1",
    "/api/matrices/nope", "/api/projects/nope",
])
def test_unknown_resources_404(client, url):
    assert client.get(url).status_code == 404


@requires_db
@pytest.mark.parametrize("q", ["NOT rice", "OR", "near", '"unbalanced', "***", "a AND", "(rice"])
def test_search_survives_fts_operators(client, q):
    r = client.get("/api/search", params={"q": q})
    assert r.status_code == 200


@requires_db
def test_operator_words_are_literal(client):
    with_not = client.get("/api/search", params={"q": "NOT rice"}).json()["total"]
    assert with_not > 0, "'NOT rice' used to collapse to zero results"


@requires_db
def test_detail_payloads_are_bounded(client):
    inst = client.get("/api/institutions/bau")
    assert inst.status_code == 200 and len(inst.content) < 500_000  # was 49.6 MB
    body = inst.json()
    assert len(body["papers"]) <= 25 and body["papers_total"] > 1000
    page2 = client.get("/api/institutions/bau/papers", params={"offset": 25, "limit": 25}).json()
    assert len(page2["results"]) == 25 and page2["total"] == body["papers_total"]

    slug = client.get("/api/methods").json()["all_methods"][0]["slug"]
    method = client.get(f"/api/methods/{slug}")
    assert method.status_code == 200 and len(method.content) < 500_000  # was 11 MB


@requires_db
def test_business_related_ideas_share_papers(client):
    data = client.get("/api/business", params={"limit": 5}).json()
    assert data["total"] > 1000
    for row in data["results"]:
        assert len(row["relevant_ideas"]) <= 3


@requires_db
def test_business_search_uses_fts(client):
    r = client.get("/api/business", params={"q": "drone"})
    assert r.status_code == 200 and r.json()["total"] > 0


@requires_db
def test_merge_validation(client):
    assert client.post("/api/business/merge", json={"opp_ids": [1]}).status_code == 400
    assert client.post("/api/business/merge", json={"opp_ids": [5, 5]}).status_code == 400
    assert client.post("/api/business/merge", json={"opp_ids": list(range(20))}).status_code == 422


@requires_db
def test_notes_require_existing_project(client):
    r = client.post("/api/projects/does-not-exist/notes", json={"content": "hello"})
    assert r.status_code == 404


@requires_db
def test_default_project_is_addressable(client):
    projects = client.get("/api/projects").json()
    assert all(p["id"] for p in projects), "blank project id collides with the list route"


@requires_db
def test_agrotech_filters_and_detail(client):
    ov = client.get("/api/agrotech/overview").json()
    assert ov["totals"]["ideas"] > 30000
    assert ov["totals"]["robotics"] > 0 and ov["totals"]["agromecha"] > 0
    robots = client.get("/api/agrotech/ideas", params={"pillar": "robotics", "limit": 5}).json()
    assert robots["total"] == ov["totals"]["robotics"]
    assert all(i["pillar"] == "robotics" for i in robots["items"])
    hw = client.get("/api/agrotech/ideas", params={"pillar": "agromecha", "hardware": 1}).json()
    assert all(i["is_hardware"] for i in hw["items"])
    detail = client.get(f"/api/agrotech/ideas/{robots['items'][0]['id']}").json()
    assert detail["score_breakdown"]["total"] == detail["score"]
    assert detail["papers"], "every catalogue idea links to at least one origin paper"
    focus = client.get("/api/agrotech/ideas", params={"pillar": "robotics,agromecha"}).json()
    assert focus["total"] == ov["totals"]["focus"]
    assert {i["pillar"] for i in focus["items"]} <= {"robotics", "agromecha"}
    assert client.get("/api/agrotech/ideas", params={"pillar": "robotics,nope"}).status_code == 422
    assert client.get("/api/agrotech/ideas", params={"dir": "sideways"}).status_code == 422
    csv = client.get("/api/agrotech/export", params={"pillar": "robotics"})
    assert csv.status_code == 200 and csv.text.count("\n") == ov["totals"]["robotics"] + 1


@requires_db
def test_saved_matrix_can_be_reopened(client):
    from api.db import get_db
    with get_db() as db:
        row = db.execute("SELECT id FROM matrices LIMIT 1").fetchone()
    if not row:
        pytest.skip("no saved matrices")
    m = client.get(f"/api/matrices/{row[0]}").json()
    assert {"columns", "cells", "papers"} <= set(m)


@requires_db
def test_relevance_sort_is_fast_and_ranked(client):
    import time
    t = time.time()
    r = client.get("/api/search", params={"q": "NOT rice", "sort": "relevance"})
    assert r.status_code == 200 and time.time() - t < 2.0, "FTS subquery must be materialised"
    top = client.get("/api/search", params={"q": "drone", "sort": "relevance", "limit": 3}).json()["results"]
    assert "drone" in top[0]["title"].lower()
    assert client.get("/api/search", params={"sort": "bogus"}).status_code == 422
