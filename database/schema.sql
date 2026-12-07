-- BAU Agro-Research Intelligence Brain — SQLite Schema
-- =====================================================================

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- ─── Core tables ─────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS topics (
    slug        TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    topic_id    TEXT,
    group_code  TEXT,
    expected_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS institutions (
    slug        TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    ror         TEXT,
    query       TEXT,
    type        TEXT
);

CREATE TABLE IF NOT EXISTS paper_institutions (
    paper_id        TEXT REFERENCES papers(id) ON DELETE CASCADE,
    institution_slug TEXT REFERENCES institutions(slug) ON DELETE CASCADE,
    PRIMARY KEY (paper_id, institution_slug)
);

CREATE TABLE IF NOT EXISTS papers (
    id              TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    year            INTEGER,
    journal         TEXT,
    doi             TEXT,
    citations       INTEGER DEFAULT 0,
    topic_slug      TEXT REFERENCES topics(slug),
    summary         TEXT,
    methodology     TEXT,
    findings        TEXT,           -- JSON array stored as text
    research_gaps   TEXT,           -- JSON array stored as text
    research_to_product_pathway TEXT,
    bangladesh_context TEXT,
    processed_at    TEXT,
    work_type       TEXT,           -- e.g., 'journal-article', 'conference-paper', etc.
    is_peer_reviewed INTEGER DEFAULT 0,
    open_access_status TEXT         -- e.g., 'open', 'closed', 'hybrid'
);

CREATE TABLE IF NOT EXISTS authors (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    normalized_name TEXT NOT NULL UNIQUE,
    is_bau_faculty  INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS paper_authors (
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    author_id   INTEGER REFERENCES authors(id),
    position    INTEGER DEFAULT 0,
    PRIMARY KEY (paper_id, author_id)
);

CREATE TABLE IF NOT EXISTS keywords (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword     TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS paper_keywords (
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    keyword_id  INTEGER REFERENCES keywords(id),
    PRIMARY KEY (paper_id, keyword_id)
);

-- ─── AI Intelligence tables ───────────────────────────────────────────

CREATE TABLE IF NOT EXISTS commercialization_opps (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id        TEXT REFERENCES papers(id) ON DELETE CASCADE,
    type            TEXT,
    idea            TEXT,
    target_customers TEXT,
    revenue_model   TEXT,
    tech_stack      TEXT,
    feasibility     TEXT,
    impact          TEXT
);

CREATE TABLE IF NOT EXISTS funding_opportunities (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    funder_name TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS customer_segments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS business_ideas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    idea_text   TEXT,
    is_saas     INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS statistical_methods (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    category    TEXT,   -- 'method'|'software'|'r_package'|'python_lib'|'ai_ml'|'gis'|'other'
    method_name TEXT
);

CREATE TABLE IF NOT EXISTS bau_faculty (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id     TEXT,
    employee_name   TEXT,
    designation     TEXT,
    department      TEXT,
    email           TEXT
);

-- ─── Computed / cached stats ──────────────────────────────────────────

CREATE TABLE IF NOT EXISTS scholar_stats (
    author_id       INTEGER PRIMARY KEY REFERENCES authors(id),
    total_papers    INTEGER DEFAULT 0,
    total_citations INTEGER DEFAULT 0,
    h_index         INTEGER DEFAULT 0,
    h_index_5yr     INTEGER DEFAULT 0,
    i10_index       INTEGER DEFAULT 0,
    first_pub_year  INTEGER,
    last_pub_year   INTEGER,
    topic_count     INTEGER DEFAULT 0,
    commercial_impact_score REAL DEFAULT 0,
    velocity_score  REAL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS topic_stats (
    topic_slug      TEXT PRIMARY KEY REFERENCES topics(slug),
    total_papers    INTEGER DEFAULT 0,
    total_citations INTEGER DEFAULT 0,
    avg_citations   REAL DEFAULT 0,
    year_min        INTEGER,
    year_max        INTEGER,
    gap_count       INTEGER DEFAULT 0,
    biz_idea_count  INTEGER DEFAULT 0,
    saas_idea_count INTEGER DEFAULT 0
);

-- ─── Full-text search ─────────────────────────────────────────────────

CREATE VIRTUAL TABLE IF NOT EXISTS papers_fts USING fts5(
    id UNINDEXED,
    title,
    summary,
    methodology,
    findings,
    research_gaps,
    bangladesh_context,
    content='papers',
    content_rowid='rowid'
);

-- ─── FTS sync triggers ────────────────────────────────────────────────
-- External-content FTS5 tables do NOT stay in sync automatically; without
-- these triggers the index only updates on a manual ('rebuild'), which is
-- O(corpus) per run and silently rots under any other writer. These keep
-- papers_fts incrementally consistent on every INSERT/UPDATE/DELETE.
-- NOTE: this relies on papers.rowid being STABLE across upserts. The
-- migrate.py ingest therefore uses ON CONFLICT(id) DO UPDATE (an in-place
-- update) rather than INSERT OR REPLACE (which would delete+reinsert and
-- allocate a new rowid, desyncing the content_rowid mapping).

CREATE TRIGGER IF NOT EXISTS papers_ai AFTER INSERT ON papers BEGIN
    INSERT INTO papers_fts(rowid, id, title, summary, methodology,
                           findings, research_gaps, bangladesh_context)
    VALUES (new.rowid, new.id, new.title, new.summary, new.methodology,
            new.findings, new.research_gaps, new.bangladesh_context);
END;

CREATE TRIGGER IF NOT EXISTS papers_ad AFTER DELETE ON papers BEGIN
    INSERT INTO papers_fts(papers_fts, rowid, id, title, summary, methodology,
                           findings, research_gaps, bangladesh_context)
    VALUES ('delete', old.rowid, old.id, old.title, old.summary, old.methodology,
            old.findings, old.research_gaps, old.bangladesh_context);
END;

CREATE TRIGGER IF NOT EXISTS papers_au AFTER UPDATE ON papers BEGIN
    INSERT INTO papers_fts(papers_fts, rowid, id, title, summary, methodology,
                           findings, research_gaps, bangladesh_context)
    VALUES ('delete', old.rowid, old.id, old.title, old.summary, old.methodology,
            old.findings, old.research_gaps, old.bangladesh_context);
    INSERT INTO papers_fts(rowid, id, title, summary, methodology,
                           findings, research_gaps, bangladesh_context)
    VALUES (new.rowid, new.id, new.title, new.summary, new.methodology,
            new.findings, new.research_gaps, new.bangladesh_context);
END;

CREATE INDEX IF NOT EXISTS idx_papers_year        ON papers(year);
CREATE INDEX IF NOT EXISTS idx_papers_topic       ON papers(topic_slug);
CREATE INDEX IF NOT EXISTS idx_papers_citations   ON papers(citations DESC);
CREATE INDEX IF NOT EXISTS idx_paper_inst_slug    ON paper_institutions(institution_slug);
CREATE INDEX IF NOT EXISTS idx_paper_authors_auth ON paper_authors(author_id);
CREATE INDEX IF NOT EXISTS idx_comm_opps_paper    ON commercialization_opps(paper_id);
CREATE INDEX IF NOT EXISTS idx_comm_opps_type     ON commercialization_opps(type);
CREATE INDEX IF NOT EXISTS idx_comm_opps_feas     ON commercialization_opps(feasibility);
CREATE INDEX IF NOT EXISTS idx_funding_opps_paper ON funding_opportunities(paper_id);
CREATE INDEX IF NOT EXISTS idx_cust_segments_paper ON customer_segments(paper_id);
CREATE INDEX IF NOT EXISTS idx_biz_ideas_paper     ON business_ideas(paper_id);
CREATE INDEX IF NOT EXISTS idx_stat_methods_paper  ON statistical_methods(paper_id);
-- Author-institution indexes: critical for the /api/scholars EXISTS filter
CREATE INDEX IF NOT EXISTS idx_author_inst_author  ON author_institutions(author_id);
CREATE INDEX IF NOT EXISTS idx_author_inst_slug    ON author_institutions(institution_slug);

-- Scholar stats sort indexes: critical for /api/scholars ORDER BY performance
CREATE INDEX IF NOT EXISTS idx_ss_citations     ON scholar_stats(total_citations DESC);
CREATE INDEX IF NOT EXISTS idx_ss_papers        ON scholar_stats(total_papers DESC);
CREATE INDEX IF NOT EXISTS idx_ss_velocity      ON scholar_stats(velocity_score DESC);
CREATE INDEX IF NOT EXISTS idx_ss_hindex        ON scholar_stats(h_index DESC);
CREATE INDEX IF NOT EXISTS idx_ss_topic_count   ON scholar_stats(topic_count DESC);
