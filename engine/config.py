"""
engine/config.py
================
Central configuration for the Research-to-Business Engine.
All paths, model settings, and rate-limit constants live here.

Provider is OpenAI-compatible and configurable. Defaults to freemodel.dev
(a free OpenAI-compatible API). Set LLM_API_KEY / LLM_BASE_URL / LLM_MODEL in
the environment to point at any OpenAI-compatible endpoint.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ------------------------------------------------------------------
# Load .env from project root
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

# ------------------------------------------------------------------
# LLM provider (OpenAI-compatible)
# ------------------------------------------------------------------
# API key: env LLM_API_KEY, falling back to the legacy FREEMODEL_API_KEY name.
LLM_API_KEY: str = os.environ.get("LLM_API_KEY") or os.environ.get("FREEMODEL_API_KEY")
LEGACY_LLM_API_KEY: str = os.environ.get("LEGACY_LLM_API_KEY") or LLM_API_KEY
LLM_BASE_URL: str = os.environ.get("LLM_BASE_URL", "https://api.freemodel.dev/v1")
LLM_MODEL: str = os.environ.get("LLM_MODEL", "gpt-5.4")
LLM_TEMPERATURE: float = 0.1       # near-deterministic for JSON output
LLM_MAX_TOKENS: int = 2048         # ample for structured JSON response

# Gemini-specific configurations
GEMINI_API_KEY: str = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL: str = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_TEMPERATURE: float = 0.1

# AgentRouter configurations
AGENTROUTER_API_KEY: str = os.environ.get("AGENTROUTER_API_KEY") or os.environ.get("AGENTROUTER_API_KEY ") or "sk-mqmSMWimXbS3oyaVBqws6kM69lEsUR298A2ZvgqjGDuLsFpe"
AGENTROUTER_BASE_URL: str = os.environ.get("AGENTROUTER_BASE_URL", "https://agentrouter.org/v1")
AGENTROUTER_MODEL: str = os.environ.get("AGENTROUTER_MODEL", "deepseek-v4-flash")

# ------------------------------------------------------------------
# Backward-compatible aliases (older modules import these names)
# ------------------------------------------------------------------
FEATHERLESS_API_KEY: str = LLM_API_KEY
FEATHERLESS_BASE_URL: str = LLM_BASE_URL
CLAUDE_MODEL: str = LLM_MODEL
CLAUDE_TEMPERATURE: float = LLM_TEMPERATURE
CLAUDE_MAX_TOKENS: int = LLM_MAX_TOKENS

# ------------------------------------------------------------------
# Rate limiting  (freemodel.dev: free tier, be conservative)
# ------------------------------------------------------------------
REQUEST_DELAY_SECONDS: float = 3.0   # pause between API calls
MAX_RETRIES: int = 3                  # retry attempts on transient error
RETRY_BASE_DELAY: float = 8.0         # seconds before first retry (doubles)

# ------------------------------------------------------------------
# Batch / resume
# ------------------------------------------------------------------
BATCH_SIZE: int = 5   # papers processed per save cycle

# ------------------------------------------------------------------
# File paths  (legacy defaults for backward compat)
# ------------------------------------------------------------------
INPUT_FILE  = ROOT / "data" / "processed" / "fish_processed.json"
OUTPUT_FILE = ROOT / "data" / "intelligence" / "fish_intelligence.json"
LOG_FILE    = ROOT / "data" / "intelligence" / "fish_intelligence_log.json"

# Ensure output directory exists
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------------
# Topic-aware path resolution
# ------------------------------------------------------------------

def get_paths(topic_slug: str) -> dict:
    """
    Return input/output/log paths for a given topic slug.
    Handles legacy fish_biology files that use different naming.
    """
    from engine.topics import get_topic

    topic = get_topic(topic_slug)

    if "legacy_files" in topic:
        lf = topic["legacy_files"]
        return {
            "input":  ROOT / "data" / "processed" / lf["processed"],
            "output": ROOT / "data" / "intelligence" / lf["output"],
            "log":    ROOT / "data" / "intelligence" / lf["log"],
        }

    intel_dir = ROOT / "data" / "intelligence"
    intel_dir.mkdir(parents=True, exist_ok=True)

    return {
        "input":  ROOT / "data" / "processed" / f"{topic_slug}_processed.json",
        "output": intel_dir / f"{topic_slug}_intelligence.json",
        "log":    intel_dir / f"{topic_slug}_intelligence_log.json",
    }
