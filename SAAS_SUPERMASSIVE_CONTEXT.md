# ScholarInsyt: Complete SaaS Architectural & Domain Intelligence Blueprint

> **System Name:** ScholarInsyt (BAU Agro-Research Intelligence Brain & Research-to-Commercialization Engine)  
> **Repository:** `d:/bau-research-engine`  
> **Scope:** Complete National Agricultural Research System (NARS) Intelligence, Enterprise Commercialization Ecosystem, AI Extraction Pipeline, Full-Stack Architecture, and Database Engine.  
> **Version:** 1.0.0 Production  
> **Generated:** August 2026

---

## 1. Executive Summary & Problem Space

### 1.1 The Core Mission
Academic research in agricultural universities and National Agricultural Research System (NARS) institutes in South Asia generates vast amounts of breakthrough scientific knowledge. However, over **95% of published scientific findings remain locked in academic PDFs**, never crossing the chasm into commercial products, scalable SaaS platforms, physical diagnostic kits, farmer advisory tools, or evidence-backed national policies.

**ScholarInsyt** is a **Research-to-Commercialization Intelligence SaaS and Academic Operating System (OS)** designed to ingest, clean, index, analyze, and synthesize tens of thousands of agricultural, veterinary, fisheries, biotechnology, and food science research publications from Bangladesh's premier agricultural universities and research councils.

### 1.2 Quantitative System Scale (Live Database Metrics)
* **Total Ingested Papers:** 31,726 peer-reviewed and conference publications (1990–2027)
* **Total Academic Citations Tracked:** 541,908 citations
* **Total Unique Authors / Scholars:** 76,626 researchers
* **Verified BAU Faculty Members:** 542 professors, associate professors, and lecturers mapped with departmental affiliations and profile links
* **Institution-Affiliated NARS Scholars:** 9,671 primary institutional researchers
* **Specialized Research Topics:** 199 curated topic areas across 10 Group Codes (Aqua, A, B, C, D, E, F, G, H, I)
* **Partner Institutions & Universities:** 23 agricultural universities and government research institutes
* **AI-Extracted Commercial Opportunities:** 66,702 concrete commercialization vectors
* **Dedicated SaaS Platform Blueprints:** 7,132 pure-play software/SaaS business models
* **Analytical & Statistical Method Instances:** 179,616 extracted method instances (76,403 unique methods, tools, and libraries)
* **Funding & Grant Mentions:** 47,514 funder associations
* **Target Customer Segments Identified:** 92,474 industry, farmer, and enterprise segments
* **Research Tools Commercial Ecosystem:**
  * **11 Core Research Domains**
  * **13 Industrial Software & SaaS Products** (S-Tier, A-Tier, B-Tier)
  * **34 Architectural Modules**
  * **99 Concrete Engineering Features**
  * **4,354 Absorbed Research Idea Mappings** with full end-to-end paper traceability

---

## 2. Full-Stack Technology Stack

### 2.1 Backend Architecture
* **Language & Runtime:** Python 3.10+
* **Web Framework:** FastAPI (`api/main.py`, `api/matrices.py`) with Pydantic v2 schemas and APIRouters
* **Server:** Uvicorn ASGI server running on port `8000` with hot-reload
* **Database Engine:** SQLite 3 (`database/bau_research.db`, ~432 MB) configured with:
  * `PRAGMA journal_mode = WAL` (Write-Ahead Logging for high-concurrency read/write)
  * `PRAGMA busy_timeout = 10000` (10-second wait on table locks)
  * `PRAGMA cache_size = -32768` (32MB dedicated in-memory page cache for CTE performance)
  * `PRAGMA temp_store = MEMORY` (In-memory temporary tables and hash joins)
  * `PRAGMA synchronous = NORMAL` (Safe, low-latency disk sync)
  * `PRAGMA foreign_keys = ON` (Cascading deletes across relational nodes)
* **Search Engine:** SQLite FTS5 (Full-Text Search) with custom automatic synchronization triggers (`papers_ai`, `papers_ad`, `papers_au`) maintaining real-time parity with the `papers` table without index rebuilding.
* **Streaming Protocol:** Server-Sent Events (SSE) via `StreamingResponse(media_type="text/event-stream")` for streaming LLM literature reviews and streaming multi-paper matrix cell extraction.
* **Data Processing & Threading:** `concurrent.futures.ThreadPoolExecutor` for multi-worker parallel LLM extraction and OpenAlex API cursor-based crawling.

### 2.2 Frontend Architecture
* **Framework:** Next.js 16 (App Router)
* **UI Library:** React 19, TypeScript 5
* **Styling System:** Tailwind CSS v4 + Vanilla CSS Custom Design Tokens (`app/src/app/globals.css`)
* **Motion & Animation:** Framer Motion 12 (`framer-motion`) for staggered page transitions, expandable filter drawers, live status pulses, and spring modals.
* **Data Visualization:**
  * **Recharts 3.8.1:** Responsive AreaCharts, BarCharts, LineCharts, and PieCharts for longitudinal trend forecasting, usage statistics, and topic breakdowns.
  * **React-Force-Graph-2D 1.29.1:** Canvas-based interactive 2D physics force graph visualizing co-occurrence links between institutions and research topics.
* **Markdown Rendering:** React-Markdown 10 for publication-ready streaming literature reviews with syntax formatting.
* **Iconography:** Lucide React 1.17.0 (`lucide-react`).

### 2.3 AI & LLM Engine Integrations
* **Google Gemini (`google-genai` SDK):** Powered by `gemini-2.5-flash` with low temperature (`0.1`) for structured JSON extraction, interactive paper Q&A, and streaming literature review generation.
* **OpenAI-Compatible LLM API (Freemodel.dev):** Configured with model `gpt-5.4` (`LLM_BASE_URL=https://api.freemodel.dev/v1`) with near-deterministic temperature (`0.1`) and high-throughput thread pooling for batch analysis.
* **DeepSeek API (`deepseek-chat` / `deepseek-reasoner`):** Integrated with automated regex sanitization stripping `<think>...</think>` tags to output pure JSON.
* **Anthropic Claude Engine:** Legacy fallback client with automatic markdown code-fence removal (`_strip_fences`).

---

## 3. Complete Database Schema & Entity Relationships

```
                                  ┌──────────────┐
                                  │ institutions │
                                  └──────┬───────┘
                                         │
                   ┌─────────────────────┴─────────────────────┐
                   ▼                                           ▼
         ┌───────────────────┐                       ┌───────────────────┐
         │ paper_institutions│                       │author_institutions│
         └─────────┬─────────┘                       └─────────┬─────────┘
                   │                                           │
                   ▼                                           ▼
  ┌──────────┐ ┌─────────┐ ┌───────────────┐ ┌─────────┐ ┌───────────────┐
  │  topics  ├─┤ papers  ├─┤ paper_authors ├─┤ authors ├─┤ scholar_stats │
  └────┬─────┘ └────┬────┘ └───────────────┘ └────┬────┘ └───────────────┘
       │            │                             │
       │            ├──────────────────────────┐  └───────────────┐
       ▼            │                          │                  ▼
┌─────────────┐     ├─► commercialization_opps │         ┌─────────────────┐
│ topic_stats │     ├─► funding_opportunities  │         │  bau_faculty    │
└─────────────┘     ├─► customer_segments      │         └─────────────────┘
                    ├─► statistical_methods    │
                    ├─► paper_keywords         │
                    └─► papers_fts (FTS5)      │
                                               ▼
                                 ┌───────────────────────────┐
                                 │  commercialization_opps   │
                                 └─────────────┬─────────────┘
                                               │
                                               ▼
                                 ┌───────────────────────────┐
                                 │  research_idea_mappings   │
                                 └──────┬──────┬──────┬──────┘
                                        │      │      │
                ┌───────────────────────┘      │      └──────────────────────┐
                ▼                              ▼                             ▼
      ┌──────────────────┐           ┌───────────────────┐         ┌──────────────────┐
      │ research_domains │◄──────────┤ research_products ├────────►│ research_modules │
      └──────────────────┘           └───────────────────┘         └────────┬─────────┘
                                                                            │
                                                                            ▼
                                                                  ┌───────────────────┐
                                                                  │ research_features │
                                                                  └───────────────────┘
```

### 3.1 SQL Table Definitions

```sql
-- 1. Topics Registry
CREATE TABLE topics (
    slug            TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    topic_id        TEXT,               -- OpenAlex Open-Access Topic ID (e.g., T10123)
    group_code      TEXT,               -- Group Code: aqua, A, B, C, D, E, F, G, H, I
    expected_count  INTEGER DEFAULT 0
);

-- 2. Institutions Registry
CREATE TABLE institutions (
    slug            TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    ror             TEXT,               -- Research Organization Registry ID (https://ror.org/...)
    query           TEXT,               -- Raw affiliation search query
    type            TEXT                -- 'ror' or 'raw_affiliation'
);

-- 3. Core Papers Table
CREATE TABLE papers (
    id              TEXT PRIMARY KEY,   -- OpenAlex Work ID (e.g., https://openalex.org/W...)
    title           TEXT NOT NULL,
    year            INTEGER,
    journal         TEXT,
    doi             TEXT,
    citations       INTEGER DEFAULT 0,
    topic_slug      TEXT REFERENCES topics(slug),
    summary         TEXT,
    methodology     TEXT,
    findings        TEXT,               -- JSON Array string: ["Finding 1", "Finding 2"]
    research_gaps   TEXT,               -- JSON Array string: ["Gap 1", "Gap 2"]
    research_to_product_pathway TEXT,
    bangladesh_context TEXT,
    processed_at    TEXT,
    work_type       TEXT,               -- e.g., 'journal-article', 'conference-paper'
    is_peer_reviewed INTEGER DEFAULT 0,
    open_access_status TEXT             -- e.g., 'open', 'closed', 'hybrid', 'bronze'
);

-- 4. Many-to-Many Bridge: Paper <-> Institution
CREATE TABLE paper_institutions (
    paper_id         TEXT REFERENCES papers(id) ON DELETE CASCADE,
    institution_slug TEXT REFERENCES institutions(slug) ON DELETE CASCADE,
    PRIMARY KEY (paper_id, institution_slug)
);

-- 5. Authors Table
CREATE TABLE authors (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    normalized_name TEXT NOT NULL UNIQUE,
    is_bau_faculty  INTEGER DEFAULT 0
);

-- 6. Many-to-Many Bridge: Paper <-> Author
CREATE TABLE paper_authors (
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    author_id   INTEGER REFERENCES authors(id),
    position    INTEGER DEFAULT 0,      -- 0-indexed authorship order
    PRIMARY KEY (paper_id, author_id)
);

-- 7. Author Institution Bridge
CREATE TABLE author_institutions (
    author_id        INTEGER REFERENCES authors(id) ON DELETE CASCADE,
    institution_slug TEXT REFERENCES institutions(slug) ON DELETE CASCADE,
    PRIMARY KEY (author_id, institution_slug)
);

-- 8. Keywords & Bridge
CREATE TABLE keywords (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword     TEXT NOT NULL UNIQUE
);

CREATE TABLE paper_keywords (
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    keyword_id  INTEGER REFERENCES keywords(id),
    PRIMARY KEY (paper_id, keyword_id)
);

-- 9. Commercialization Opportunities
CREATE TABLE commercialization_opps (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id         TEXT REFERENCES papers(id) ON DELETE CASCADE,
    type             TEXT,              -- e.g. 'SaaS platform', 'Physical product', 'Diagnostic kit'
    idea             TEXT,              -- Concrete commercial concept
    target_customers TEXT,
    revenue_model    TEXT,
    tech_stack       TEXT,
    feasibility      TEXT,              -- High | Medium | Low
    impact           TEXT               -- High | Medium | Low
);

CREATE TABLE commercialization_opp_papers (
    opp_id   INTEGER REFERENCES commercialization_opps(id) ON DELETE CASCADE,
    paper_id TEXT REFERENCES papers(id) ON DELETE CASCADE,
    PRIMARY KEY (opp_id, paper_id)
);

-- 10. Funding Opportunities
CREATE TABLE funding_opportunities (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    funder_name TEXT,
    description TEXT
);

-- 11. Customer Segments
CREATE TABLE customer_segments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    description TEXT
);

-- 12. Statistical & Computational Methods
CREATE TABLE statistical_methods (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id    TEXT REFERENCES papers(id) ON DELETE CASCADE,
    category    TEXT,                   -- 'method'|'software'|'r_package'|'python_lib'|'ai_ml'|'gis'|'other'
    method_name TEXT
);

-- 13. BAU Official Faculty Roster
CREATE TABLE bau_faculty (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id     TEXT,
    employee_name   TEXT,
    designation     TEXT,
    department      TEXT,
    email           TEXT
);

-- 14. Computed Scholar Statistics
CREATE TABLE scholar_stats (
    author_id               INTEGER PRIMARY KEY REFERENCES authors(id),
    total_papers            INTEGER DEFAULT 0,
    total_citations         INTEGER DEFAULT 0,
    h_index                 INTEGER DEFAULT 0,
    h_index_5yr             INTEGER DEFAULT 0,
    i10_index               INTEGER DEFAULT 0,
    first_pub_year          INTEGER,
    last_pub_year           INTEGER,
    topic_count             INTEGER DEFAULT 0,
    commercial_impact_score REAL DEFAULT 0,
    velocity_score          REAL DEFAULT 0
);

-- 15. Computed Topic Statistics
CREATE TABLE topic_stats (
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

-- 16. Research Projects Workspace & Evidence Matrices
CREATE TABLE projects (
    id              TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    research_topic  TEXT,
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at      TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE project_notes (
    id              TEXT PRIMARY KEY,
    project_id      TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    content         TEXT NOT NULL,
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE library_papers (
    project_id      TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    paper_id        TEXT NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
    added_at        TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (project_id, paper_id)
);

CREATE TABLE matrices (
    id              TEXT PRIMARY KEY,
    project_id      TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    title           TEXT NOT NULL,
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE matrix_columns (
    id              TEXT PRIMARY KEY,
    matrix_id       TEXT NOT NULL REFERENCES matrices(id) ON DELETE CASCADE,
    column_name     TEXT NOT NULL,
    display_order   INTEGER DEFAULT 0
);

CREATE TABLE matrix_cells (
    id                  TEXT PRIMARY KEY,
    matrix_id           TEXT NOT NULL REFERENCES matrices(id) ON DELETE CASCADE,
    paper_id            TEXT NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
    column_id           TEXT NOT NULL REFERENCES matrix_columns(id) ON DELETE CASCADE,
    extracted_value     TEXT,
    supporting_evidence TEXT,
    confidence          TEXT DEFAULT 'Moderate', -- High | Moderate | Low
    is_verified         INTEGER DEFAULT 0
);

-- 17. Research Tools Commercialization Ecosystem
CREATE TABLE research_domains (
    id              TEXT PRIMARY KEY,   -- e.g. 'dom_agrigenomics'
    name            TEXT NOT NULL,
    slug            TEXT NOT NULL UNIQUE,
    description     TEXT,
    icon            TEXT,               -- Lucide icon string
    display_order   INTEGER
);

CREATE TABLE research_products (
    id                   TEXT PRIMARY KEY, -- e.g. 'prod_varietal_genomics'
    domain_id            TEXT NOT NULL REFERENCES research_domains(id),
    name                 TEXT NOT NULL,
    short_name           TEXT NOT NULL,
    slug                 TEXT NOT NULL UNIQUE,
    tier                 TEXT NOT NULL,    -- S | A | B
    headline             TEXT NOT NULL,
    problem_statement    TEXT NOT NULL,
    target_users         TEXT NOT NULL,
    purpose              TEXT NOT NULL,
    differentiator       TEXT NOT NULL,
    complexity           TEXT NOT NULL,
    commercial_potential TEXT NOT NULL,
    feasibility          TEXT NOT NULL,
    revenue_model        TEXT NOT NULL,
    data_ai_requirements TEXT NOT NULL,
    integrations         TEXT NOT NULL,
    mvp_scope            TEXT NOT NULL,
    expansion_path       TEXT NOT NULL,
    display_order        INTEGER
);

CREATE TABLE research_modules (
    id              TEXT PRIMARY KEY,
    product_id      TEXT NOT NULL REFERENCES research_products(id),
    name            TEXT NOT NULL,
    description     TEXT,
    display_order   INTEGER
);

CREATE TABLE research_features (
    id              TEXT PRIMARY KEY,
    module_id       TEXT NOT NULL REFERENCES research_modules(id),
    name            TEXT NOT NULL,
    description     TEXT,
    display_order   INTEGER
);

CREATE TABLE research_idea_mappings (
    opp_id          INTEGER PRIMARY KEY REFERENCES commercialization_opps(id),
    domain_id       TEXT NOT NULL REFERENCES research_domains(id),
    product_id      TEXT NOT NULL REFERENCES research_products(id),
    module_id       TEXT REFERENCES research_modules(id),
    feature_name    TEXT,
    mapping_status  TEXT NOT NULL,        -- 'FUSED_CORE' | 'EXTENSION_CANDIDATE' | 'FEATURE_SPEC'
    rationale       TEXT NOT NULL
);

-- 18. FTS5 Virtual Table & Real-Time Sync Triggers
CREATE VIRTUAL TABLE papers_fts USING fts5(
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

CREATE TRIGGER papers_ai AFTER INSERT ON papers BEGIN
    INSERT INTO papers_fts(rowid, id, title, summary, methodology,
                           findings, research_gaps, bangladesh_context)
    VALUES (new.rowid, new.id, new.title, new.summary, new.methodology,
            new.findings, new.research_gaps, new.bangladesh_context);
END;

CREATE TRIGGER papers_ad AFTER DELETE ON papers BEGIN
    INSERT INTO papers_fts(papers_fts, rowid, id, title, summary, methodology,
                           findings, research_gaps, bangladesh_context)
    VALUES ('delete', old.rowid, old.id, old.title, old.summary, old.methodology,
            old.findings, old.research_gaps, old.bangladesh_context);
END;

CREATE TRIGGER papers_au AFTER UPDATE ON papers BEGIN
    INSERT INTO papers_fts(papers_fts, rowid, id, title, summary, methodology,
                           findings, research_gaps, bangladesh_context)
    VALUES ('delete', old.rowid, old.id, old.title, old.summary, old.methodology,
            old.findings, old.research_gaps, old.bangladesh_context);
    INSERT INTO papers_fts(rowid, id, title, summary, methodology,
                           findings, research_gaps, bangladesh_context)
    VALUES (new.rowid, new.id, new.title, new.summary, new.methodology,
            new.findings, new.research_gaps, new.bangladesh_context);
END;
```

---

## 4. The 11 Research Domains & 13 Industrial Software Products

The engine features an industrialization layer that fuses **4,354 raw academic research tool ideas** into **13 production-grade software suites** across **11 core bioscience domains**:

```
                                  ┌─────────────────────────────┐
                                  │ ScholarInsyt Product Engine │
                                  └──────────────┬──────────────┘
                                                 │
      ┌──────────────────────────────────────────┼──────────────────────────────────────────┐
      ▼                                          ▼                                          ▼
[S-Tier Flagships]                       [A-Tier Accelerators]                      [B-Tier Platforms]
- VarietaGen (Agrigenomics)              - PhenoVision (Phenotyping)                - SoilBioMetric (Soil SQI)
- StressMatrix (Climate Resilience)      - TissueForge (Micropropagation)           - EcoToxScan (Ecotoxicology)
- PhytoGuard (Pathology & Biocontrol)    - AquaPatho (Aquatic Microbiome)
- AquaBreeder (Aquaculture Genetics)     - RumenOptima (Precision Feed)
- VetImmuno (Livestock Vaccines & AMR)   - NutraMatrix (Food Bioactives)
                                         - AgriStats Studio (Agri-Bio Modeling)
```

### Product Catalog Breakdown

| Tier | Product Name | Domain | Slug | Absorbed Ideas | Modules | Target Market |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S** | **VarietaGen** | Agrigenomics & Crop Breeding | `varietagen` | **1,486** | 3 | National Genebanks (BRRI, BARI, BINA), Commercial Seed Co (Lal Teer, Supreme) |
| **A** | **PhenoVision** | Agrigenomics & Crop Breeding | `phenovision` | **30** | 2 | Agronomists, Research Station Managers, Drone Phenotyping Contractors |
| **S** | **StressMatrix** | Stress Physiology & Resilience | `stressmatrix` | **187** | 3 | Climate-Smart Ag Projects, BINA, BRRI, IRRI, CIMMYT, Stress Labs |
| **S** | **PhytoGuard** | Phytopathology & Crop Protection | `phytoguard` | **321** | 3 | Diagnostic Clinics, Pesticide Formulators, Biocontrol Startups, DAE |
| **A** | **TissueForge** | Plant Biotechnology & In Vitro | `tissueforge` | **184** | 3 | Commercial Floriculture, Seed Potato Multipliers, Forestry Nurseries |
| **S** | **AquaBreeder** | Aquaculture & Marine Biosystems | `aquabreeder` | **314** | 2 | Commercial Hatcheries (Tilapia, Carp, Shrimp), WorldFish, DoF Stations |
| **A** | **AquaPatho** | Aquaculture & Marine Biosystems | `aquapatho` | **146** | 2 | Disease Diagnostic Labs, Feed Mills, Intensive Shrimp/Fish Clusters |
| **S** | **VetImmuno** | Veterinary Medicine & Pathology | `vetimmuno` | **235** | 3 | Vaccine Manufacturers, DLS Research Institutes (BLRI, CDIL), Field Vets |
| **A** | **RumenOptima** | Livestock Genomics & Nutrition | `rumenoptima` | **231** | 3 | Feed Mills, Dairy/Beef Cooperatives, AI Centers, Poultry Integrators |
| **B** | **SoilBioMetric** | Soil Biogeochemistry & Precision | `soilbiometric` | **140** | 2 | Soil Testing Labs (SRDI), Fertilizer Manufacturers, Organic Certifiers |
| **A** | **NutraMatrix** | Food Science & Natural Bioactives | `nutramatrix` | **404** | 3 | Food Processors (PRAN, Square, Akij), Functional Food R&D, Packaging Co |
| **B** | **EcoToxScan** | Ecotoxicology & Pollution | `ecotoxscan` | **123** | 2 | Dept of Environment (DoE), River Research Labs, Industrial ESG Teams |
| **A** | **AgriStats Studio**| Applied Agricultural Biosystems | `agristats-studio` | **553** | 3 | NARS Scientists, Postgraduate Researchers, Agronomy Trial Officers |

---

## 5. Directory Structure & Key Files

```
d:/bau-research-engine
├── .env                                # Production LLM API keys and model parameters
├── requirements.txt                    # Core Python dependencies
├── database/
│   ├── bau_research.db                 # 432MB primary SQLite database (WAL mode)
│   ├── schema.sql                      # DDL schema definition with triggers & FTS5
│   ├── migrate.py                      # Data ingestion & normalization pipeline
│   └── migrate_research_tools.py       # Research tool fusion & product taxonomy migration
├── api/
│   ├── main.py                         # 110KB FastAPI core server (all REST endpoints)
│   └── matrices.py                     # Matrix extraction, projects & streaming endpoints
├── app/                                # Next.js 16 Full-Stack Web Application
│   ├── package.json                    # Node dependencies (React 19, Recharts, Framer Motion)
│   └── src/
│       ├── app/                        # 17 Feature Routes & Page Views
│       │   ├── page.tsx                # Executive Dashboard
│       │   ├── discover/page.tsx       # Scholar Discovery Engine & Concept Search
│       │   ├── projects/page.tsx       # Projects & Research Notes Workspace
│       │   ├── matrix/page.tsx         # Evidence Matrix Extraction Studio
│       │   ├── lit-review/page.tsx     # Streaming AI Literature Review Generator
│       │   ├── papers/page.tsx         # Papers Explorer
│       │   ├── papers/[id]/page.tsx    # Paper Profile & Interactive "Ask Paper" Copilot
│       │   ├── search/page.tsx         # Deep Semantic & FTS5 Search
│       │   ├── topics/page.tsx         # 199 Topics Catalog
│       │   ├── topics/[slug]/page.tsx  # Topic Analytics & Gaps Drawer
│       │   ├── scholars/page.tsx       # 76,626 Researchers Leaderboard
│       │   ├── scholars/[id]/page.tsx  # Scholar Profile, H-Index & Co-Author Graph
│       │   ├── institutions/page.tsx   # 23 Universities & Institutes
│       │   ├── institutions/[slug]/    # Institution Research Deep Dive
│       │   ├── trends/page.tsx         # Longitudinal Time-Series Analytics
│       │   ├── methods/page.tsx        # Analytical Methods & Tools Ecosystem
│       │   ├── methods/[slug]/page.tsx # Specific Method/Library Adoption Profile
│       │   ├── gaps/page.tsx           # National Research Gaps Hub
│       │   ├── business/page.tsx       # Business Intel & 13 Product Catalog
│       │   ├── business/[slug]/page.tsx# Single Opportunity & Product Traceability
│       │   ├── funding/page.tsx        # Funding Intelligence & Grant Discovery
│       │   ├── health/page.tsx         # System Health, DB Telemetry & Index Status
│       │   ├── reports/page.tsx        # Printable Executive Intelligence Dossiers
│       │   └── graph/page.tsx          # 2D Canvas Physics Knowledge Graph
│       ├── components/
│       │   ├── Sidebar.tsx             # Responsive Collapsible Navigation & SVG Vector Logo
│       │   ├── DataTable.tsx           # Generic High-Performance Data Table
│       │   ├── Modal.tsx               # Accessible Spring-Animated Modal
│       │   ├── Pagination.tsx          # Numerical & Range-Based Pagination
│       │   └── StatCard.tsx            # Animated Metric Card
│       └── lib/
│           ├── api.ts                  # Typed Client Fetch Wrapper & SSE Streamers
│           └── logos.ts                # Verified CDN & Wikimedia Logo Resolvers
├── engine/
│   ├── config.py                       # LLM rate limits, model endpoints & paths
│   ├── gemini_client.py                # Google GenAI SDK integration with streaming
│   ├── prompt_builder.py               # Prompt engineering with strict JSON schemas
│   ├── parser.py                       # Robust JSON validator & regex fence cleaner
│   ├── pipeline.py                     # Batch processing engine with resume logic
│   ├── topics.py                       # Master registry of 199 topics and group mappings
│   └── institutions.py                 # Master registry of 23 agricultural institutions
├── crawler/
│   ├── crawl_institutes.py             # Multi-institution OpenAlex work crawler
│   ├── crawl_topics.py                 # Topic-based OpenAlex work crawler
│   └── discover_new_topics.py          # Auto-discovery script for expanding topics
├── analyzer/
│   ├── process_institutes.py           # Raw institution JSON to clean processed JSON
│   └── process_topics.py               # Raw topic JSON to clean processed JSON
├── data/
│   ├── raw/                            # Raw JSON dumps from OpenAlex
│   ├── processed/                      # Cleaned JSON files ready for LLM inference
│   └── intelligence/                   # Completed LLM analysis records (398 JSON files)
└── scripts/                            # 54 Maintenance, Sync, & Repair Utility Scripts
```

---

## 6. Comprehensive Breakdown of All 18 Application Pages

### 1. Executive Dashboard (`/`)
* **Purpose:** Real-time bird's-eye view of Bangladesh's national agro-research corpus.
* **Key Components:**
  * Live status pill (`● Live - Agriculture Universities/Institutes`).
  * 8 Key Metric StatCards with count-up animations: Total Papers, Total Citations, Researchers, Topics, Business Ideas, SaaS Ideas, Research Gaps, and Average Citations per Paper.
  * Recharts interactive AreaChart displaying yearly publications (1990–2027).
  * Top Topic Distribution BarChart with custom tooltips.
  * Quick jump buttons to Deep Search and Topic Browsing.

### 2. Scholar Discovery Engine (`/discover`)
* **Purpose:** Multi-vector natural language search grounded in verified academic metadata.
* **Key Features:**
  * Real-time semantic concept extraction (detects keywords like "Biofloc", "Salinity", "QTL", "Mycotoxin").
  * Topic filtering chips and sorting by Relevance, Citations, or Year.
  * One-click BibTeX citation generator with clipboard confirmation (`@article{...}`).
  * "Save to Project" modal linking any discovered paper directly into user workspace projects.

### 3. Research Projects Workspace (`/projects`)
* **Purpose:** Persistent project memory and research synthesis workspace.
* **Key Features:**
  * Create and organize research projects by domain (e.g., "Climate-Smart Rice Production in Bangladesh").
  * Tabbed project workspace: Overview, Saved Papers Library, Evidence Matrices, Literature Reviews, and Custom Research Notes.
  * Auto-persists notes and paper additions with UUID identifiers in SQLite.

### 4. Evidence Matrix Studio (`/matrix`)
* **Purpose:** LLM-powered structured extraction across arbitrary scientific dimensions.
* **Key Features:**
  * Select arbitrary sets of papers and define custom extraction columns (e.g., "Sample Size", "Target Pathogen", "Biomarker", "Experimental Design", "Limitations", "Quantitative Outcome").
  * Real-time Server-Sent Events (SSE) streaming extracting evidence paper-by-paper using Gemini 2.5 Flash.
  * Cell Inspector drawer revealing the extracted value, direct verbatim supporting quote, AI confidence rating (High / Moderate / Low), and human verification status.
  * Export structured matrix to CSV.

### 5. Literature Review Synthesizer (`/lit-review`)
* **Purpose:** Automated synthesis of multi-paper academic literature reviews.
* **Key Features:**
  * Configurable query parameters: Topic multi-select, publication year bounds (1990–2027), and paper synthesis limit (up to 50,000 papers).
  * Streaming Markdown output with live chunk decoding.
  * Real-time source card carousel showing referenced papers.
  * Publication-ready formatting with numbered citations (`[1]`, `[2]`), overarching themes, comparative methodology tables, and unresolved research gaps.
  * Export to Markdown, Print, or Email.

### 6. Paper Intelligence & Deep Dive (`/papers` & `/papers/[id]`)
* **Purpose:** Deep-dive extraction dossier for all 31,726 papers.
* **Key Features:**
  * Full paper metadata: Title, year, journal, DOI, open-access status, citation count, and author lists.
  * Plain-English 2–3 sentence executive summary.
  * Experimental methodology breakdown.
  * Key findings list and explicitly extracted research gaps.
  * Research-to-Product pathway analysis and specific Bangladesh sectoral context.
  * Extracted statistical methods, software packages, and AI/ML tools.
  * **Interactive "Ask Paper" Copilot:** Chat directly with the paper's findings in English or Bengali (`bn`), powered by Gemini.

### 7. Deep Search Engine (`/search`)
* **Purpose:** Multi-dimensional academic search engine powered by SQLite FTS5.
* **Key Features:**
  * Full-text search matching paper titles, summaries, methodologies, findings, gaps, and author names.
  * Logarithmic citation threshold slider (stops: 0, 5, 10, 25, 50, 100, 250, 500, 1000, 2000+).
  * Filter by Institution, Topic, Funder Name, Author Name, Year Range, and Peer-Reviewed status.
  * Full CSV Export of filtered search results (`/api/export/papers`).

### 8. Topics Catalog & Analytics (`/topics` & `/topics/[slug]`)
* **Purpose:** Comprehensive taxonomy of 199 agricultural topics.
* **Key Features:**
  * Group Code breakdown (Aqua, A through I) with color-coded badges.
  * Topic-level citation velocity, paper counts, and historical publication charts.
  * Methodologies drawer displaying the exact statistical tools and software used within that topic.
  * Research gaps list with one-click paper navigation.

### 9. Scholars & Faculty Directory (`/scholars` & `/scholars/[id]`)
* **Purpose:** National researcher benchmarking and faculty tracking.
* **Key Features:**
  * 76,626 scholar profiles with computed H-index, 5-year H-index, i10-index, total citations, and publication counts.
  * Gold (🥇), Silver (🥈), and Bronze (🥉) leaderboard rankings.
  * **BAU Faculty Verification:** Verified badge linking to official BAU department rosters.
  * **Scholar Profile View:** Publication timeline, top cited works, primary methodology stack, co-author network, and commercial impact score.

### 10. Institutions Analytics Hub (`/institutions` & `/institutions/[slug]`)
* **Purpose:** Comparative benchmarking of 23 universities and national research institutes.
* **Key Features:**
  * ROR ID tracking, official logo integration, and annual paper growth rate calculation (`growth = ((recent - prior) / prior) * 100`).
  * Institutional methodology profiles (e.g., BARI's reliance on Split-Plot vs. BAU's genomic pipelines).
  * Comprehensive roster of affiliated faculty and researchers.

### 11. Trends & Trajectory Analytics (`/trends`)
* **Purpose:** Longitudinal scientific momentum and burst detection.
* **Key Features:**
  * Multi-line Recharts comparisons across topic groups from 1990 to present.
  * Velocity ranking identifying emerging fields (e.g., CRISPR in aquaculture, biofloc technology, nano-fertilizers) vs. mature fields.
  * Custom interactive tooltips displaying year-over-year volume.

### 12. Analytical Methods & Tools Ecosystem (`/methods` & `/methods/[slug]`)
* **Purpose:** Intelligence on 179,616 computational, statistical, and wet-lab methods.
* **Key Features:**
  * Categorization into Python Libraries, R Packages, Dedicated Software, GIS/Remote Sensing, Statistical Methods, and AI/ML Techniques.
  * Yearly adoption curves showing the transition from SPSS/MSTAT-C to R (`ggplot2`, `vegan`, `lme4`) and Python (`scikit-learn`, `pandas`).
  * Method-to-Institution adoption matrix with modal inspection.

### 13. Research Gaps Hub (`/gaps`)
* **Purpose:** National repository of unresolved scientific questions.
* **Key Features:**
  * Direct extraction of limitations and future directions from all 31,726 papers.
  * Filterable by domain group and topic.
  * Modal inspection view with direct linking to original source papers for grant writing.

### 14. Business Intelligence & Research Tools (`/business` & `/business/[slug]`)
* **Purpose:** Commercialization engine and product ecosystem.
* **Key Features:**
  * 66,702 commercial ideas filterable by Market Feasibility (High/Med/Low), Commercial Impact, Opportunity Type (SaaS, Physical Product, Hardware, Diagnostic Kit, etc.), and Topic.
  * **Interactive Idea Merger Tool:** Multi-select 2 to 5 distinct research ideas and fuse them into a cohesive startup enterprise blueprint.
  * **Research Tools Ecosystem View:** Visual explorer for the 11 Domains, 13 Products, 34 Modules, and 99 Features with complete idea traceability.

### 15. Funding Intelligence (`/funding`)
* **Purpose:** Track international donors, national grants, and funded research outputs.
* **Key Features:**
  * 47,514 funding mentions indexed by agency (World Bank, USAID, FAO, JICA, ADB, BARC, UGC, MoST, IFS).
  * Top funded research areas chart and direct link to funded paper lists.

### 16. System Health Hub (`/health`)
* **Purpose:** Real-time database telemetry and ingestion monitor.
* **Key Features:**
  * Live status indicator with 10-second automatic polling toggle.
  * Exact SQLite file size in MB, table row counts, FTS5 sync status, and percentage of papers analyzed with AI.

### 17. Report Generator (`/reports`)
* **Purpose:** Publication-grade printable intelligence dossiers.
* **Key Features:**
  * Print-optimized CSS (`@media print`) generating clean multi-page executive summaries for university vice-chancellors, ministry officials, and grant committees.

### 18. Knowledge Graph Visualizer (`/graph`)
* **Purpose:** 2D Force-directed interactive network graph.
* **Key Features:**
  * Visualizes co-occurrence networks connecting research topics (green nodes) and institutions (blue nodes).
  * Physics simulation with interactive node drag, zoom, search filtering, and node selection camera centering.

---

## 7. Complete API Route & Endpoints Reference

### 7.1 Global & Dashboard Endpoints
* `GET /api/stats/global`: Returns global system counts (`total_papers`, `total_citations`, `total_authors`, `total_topics`, `total_biz_ideas`, `total_saas_ideas`, `total_gaps`, `total_institutions`).
* `GET /api/dashboard`: Returns executive dashboard payload including yearly publications array, top topics distribution, and summary stats.
* `GET /api/health`: Database telemetry, file size in MB, table-by-table row counts, and crawl progress.

### 7.2 Search & Export Endpoints
* `GET /api/search`: FTS5 full-text multi-parameter search (`q`, `topic`, `institution`, `funder`, `author`, `year_from`, `year_to`, `min_citations`, `work_type`, `is_peer_reviewed`, `page`, `limit`).
* `GET /api/export/papers`: Generates and streams a CSV export of filtered research papers.
* `GET /api/papers/{paper_id:path}`: Returns complete intelligence dossier for a single paper by ID.
* `POST /api/papers/ask`: Interactive LLM paper copilot answering questions strictly from paper context in English or Bengali.

### 7.3 Entities & Benchmarking Endpoints
* `GET /api/institutions`: List all 23 institutions with paper counts, citation averages, and growth rates.
* `GET /api/institutions/{slug}`: Single institution profile, top papers, and faculty roster.
* `GET /api/topics`: List all 199 research topics with group codes and paper counts.
* `GET /api/topics/{slug}`: Single topic profile with yearly volume, methodology breakdown, and research gaps.
* `GET /api/scholars`: Ranked researcher directory with sortable columns (`total_citations`, `total_papers`, `h_index`, `velocity_score`, `commercial_impact_score`).
* `GET /api/scholars/{author_id}`: Scholar deep-dive with publication timeline, co-authors, and verified faculty status.
* `GET /api/trends`: Longitudinal trend data for topic groups and institutions.

### 7.4 Methods, Gaps, & Funding Endpoints
* `GET /api/methods`: Paginated catalog of 179,616 method instances grouped by type with yearly usage trends.
* `GET /api/methods/{slug}`: Method detail with co-occurring technologies and institutional adoption breakdown.
* `GET /api/methods/{slug}/institutions/{inst_slug}`: Papers from a specific institution utilizing that method.
* `GET /api/gaps`: Extracted research gaps with group/topic filters and paper linkages.
* `GET /api/funding`: Grant and funder intelligence with paper counts.
* `GET /api/graph`: Returns nodes and links for the 2D Force Graph.

### 7.5 Commercialization & Research Tools Endpoints
* `GET /api/business`: Paginated commercialization opportunities with filters for feasibility, impact, type, and topic.
* `GET /api/business/{opp_id}`: Detail view of a single commercial opportunity with step-by-step roadmap.
* `POST /api/business/merge`: AI fusion endpoint combining multiple opportunity IDs into a unified startup business plan.
* `GET /api/business/research-tools/ecosystem`: Complete ecosystem payload returning 11 domains, 13 products, module summaries, and tier counts.
* `GET /api/business/research-tools/products/{slug_or_id}`: Product deep dive with architectural modules, features, and absorbed idea list.
* `GET /api/business/research-tools/traceability`: Traceability endpoint linking any research tool idea back to its original paper and assigned product module.

### 7.6 Workspace & AI Extraction Endpoints (`api/matrices.py`)
* `GET /api/projects`: List all persistent research projects.
* `POST /api/projects`: Create a new project workspace.
* `GET /api/projects/{project_id}`: Get project details, notes, library papers, and linked matrices.
* `GET /api/projects/{project_id}/notes`: Fetch notes for a project.
* `POST /api/projects/{project_id}/notes`: Add a note to a project.
* `POST /api/projects/{project_id}/papers`: Add a paper to a project's library.
* `POST /api/matrices`: Create an extraction matrix.
* `POST /api/extract`: SSE streaming endpoint performing LLM extraction across custom matrix columns.
* `POST /api/lit-review/generate`: SSE streaming endpoint generating cohesive multi-paper literature reviews.

---

## 8. AI Prompt Engineering & Analysis Engine

### 8.1 Analysis Pipeline Architecture
The analysis engine (`engine/pipeline.py` and `run_parallel_analysis.py`) processes research papers through an information-dense prompt structured for strict JSON output:

```
[Processed Paper JSON]
       │
       ▼
[prompt_builder.py] ──► Builds (System Prompt + User Prompt)
       │
       ▼
[Freemodel.dev / Gemini] ──► GPT-5.4 / Gemini 2.5 Flash Inference (Temp: 0.1)
       │
       ▼
[parser.py] ──────────► Strips Markdown Fences, Validates Schema, Handles Errors
       │
       ▼
[SQLite Migration] ───► Incremental Upsert into bau_research.db + FTS5 Trigger Sync
```

### 8.2 System Prompt Schema Definition
```json
{
  "summary": "2-3 sentence plain-English summary of objective and key findings.",
  "methodology": "Detailed description of research design and laboratory/field methods.",
  "statistical_analysis": {
    "methods": ["List ONLY statistical methods explicitly named in text"],
    "software_tools": ["List ONLY software tools explicitly named"],
    "r_packages": ["List ONLY R packages explicitly named"],
    "python_libraries": ["List ONLY Python libraries explicitly named"],
    "ai_ml_techniques": ["List ONLY AI/ML techniques explicitly named"],
    "gis_remote_sensing": ["List ONLY GIS/RS tools explicitly named"],
    "other_tech": ["Other explicit technologies"]
  },
  "findings": ["Key finding 1", "Key finding 2", "Key finding 3"],
  "research_gaps": ["Specific limitation 1", "Specific gap 2"],
  "commercialization_opportunities": [
    {
      "type": "SaaS platform | Physical product | Diagnostic kit | etc.",
      "idea": "Concrete commercial idea with value proposition",
      "target_customers": "Specific target buyers",
      "revenue_model": "Revenue mechanism",
      "tech_stack_needed": "Required technologies",
      "feasibility": "High | Medium | Low",
      "impact": "High | Medium | Low"
    }
  ],
  "customer_segments": ["Segment 1", "Segment 2"],
  "funding_opportunities": ["Explicit grant names or funding programs"],
  "research_to_product_pathway": "Direct translation pathway from research to product",
  "bangladesh_context": "Relevance to Bangladesh agriculture, climate, or regulatory sector"
}
```

---

## 9. Design System, Tokens, & Aesthetics

ScholarInsyt utilizes a custom light-mode design system built on **emerald green accents**, **slate neutrals**, and **subtle glassmorphism** (`app/src/app/globals.css`):

### Color Tokens
* **Brand Primary (`--green`):** `#10B981` (Emerald 500)
* **Brand Mid (`--green-mid`):** `#059669` (Emerald 600)
* **Brand Dark (`--green-dark`):** `#047857` (Emerald 700)
* **Brand Light (`--green-light`):** `#ecfdf5` (Emerald 50)
* **Brand Glow (`--green-glow`):** `rgba(16, 185, 129, 0.15)`
* **Background (`--background`):** `#FFFFFF`
* **Surface (`--surface`):** `#FFFFFF` / `rgba(255, 255, 255, 0.85)` with `backdrop-filter: blur(12px)`
* **Text Ink (`--ink`):** `#0F172A` (Slate 900)
* **Text Muted (`--slate`):** `#475569` (Slate 600)
* **Border (`--glass-border`):** `rgba(15, 23, 42, 0.08)`

### Typography & Component Tokens
* **Headings:** Outfit / Inter (`font-family: var(--font-outfit), sans-serif`), letter-spacing `-0.025em`.
* **Body:** Inter (`font-family: var(--font-inter), sans-serif`).
* **Radius Tokens:** `--radius: 12px`, `--radius-sm: 8px`, `--radius-xs: 6px`.
* **Shadow Tokens:** Soft elevated shadows (`0 8px 32px rgba(0,0,0,0.04)`).

---

## 10. Operations, Setup, & Developer Guide

### 10.1 Environment Configuration (`.env`)
```bash
# LLM Provider Configuration (OpenAI Compatible)
LLM_API_KEY=fe_oa_...
LLM_BASE_URL=https://api.freemodel.dev/v1
LLM_MODEL=gpt-5.4

# Google Gemini Configuration
GEMINI_API_KEY=AIzaSy...
GEMINI_MODEL=gemini-2.5-flash

# DeepSeek Configuration
DEEPSEEK_API_KEY=sk-...

# Frontend API URL
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

### 10.2 Starting the Servers
```bash
# 1. Start the FastAPI Backend (from root)
uvicorn api.main:app --reload --port 8000

# 2. Start the Next.js Frontend (from app directory)
cd app
npm run dev
```

### 10.3 Database Maintenance & Re-indexing
```bash
# Ingest intelligence files into SQLite
python database/migrate.py

# Re-run Research Tools Product Catalog migration
python database/migrate_research_tools.py

# Verify SQLite schema integrity and counts
python check_db.py
```

---

*This document represents the complete, supermassive technical, domain, and architectural specification for ScholarInsyt.*
