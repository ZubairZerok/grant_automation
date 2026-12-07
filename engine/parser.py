"""
engine/parser.py
================
Parses Claude's raw response text into a validated Python dict.

Claude sometimes wraps JSON in markdown code fences even when asked not to.
This parser strips fences and validates all expected fields robustly.
"""

import json
import re
import logging

logger = logging.getLogger(__name__)

# Top-level keys required in every valid response
REQUIRED_TOP_KEYS = {
    "summary",
    "methodology",
    "statistical_analysis",
    "findings",
    "research_gaps",
    "commercialization_opportunities",
    "customer_segments",
    "funding_opportunities",
    "research_to_product_pathway",
    "bangladesh_context",
}

# Sub-keys required within statistical_analysis
STAT_ANALYSIS_KEYS = {
    "methods",
    "software_tools",
    "r_packages",
    "python_libraries",
    "ai_ml_techniques",
    "gis_remote_sensing",
    "other_tech",
}

# Keys that should be lists of strings
STRING_LIST_FIELDS = {
    "findings",
    "research_gaps",
    "customer_segments",
    "funding_opportunities",
}

# Keys that should be strings
STRING_FIELDS = {
    "summary",
    "methodology",
    "research_to_product_pathway",
    "bangladesh_context",
}


class ParseError(Exception):
    """Raised when the Claude response cannot be parsed into valid JSON."""
    pass


def _strip_fences(text: str) -> str:
    """Remove markdown code fences if present."""
    # Strip <think> tags from reasoning models like DeepSeek R1
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    match = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def _ensure_list(value, default=None) -> list:
    """Coerce value to list."""
    if isinstance(value, list):
        return value
    if isinstance(value, str) and value:
        return [value]
    return default if default is not None else []


def _ensure_str(value, default="") -> str:
    """Coerce value to string."""
    if isinstance(value, str):
        return value
    if value is not None:
        return str(value)
    return default


def _validate_stat_analysis(data: dict) -> dict:
    """Ensure statistical_analysis has all required sub-keys as lists."""
    sa = data.get("statistical_analysis", {})
    if not isinstance(sa, dict):
        sa = {}
    for key in STAT_ANALYSIS_KEYS:
        sa[key] = _ensure_list(sa.get(key))
    return sa


def _validate_commercialization(ops) -> list:
    """Ensure commercialization_opportunities is a list of proper dicts."""
    if not isinstance(ops, list):
        ops = []
    cleaned = []
    for item in ops:
        if not isinstance(item, dict):
            continue
        cleaned.append({
            "type":             _ensure_str(item.get("type"), "Unknown"),
            "idea":             _ensure_str(item.get("idea")),
            "target_customers": _ensure_str(item.get("target_customers")),
            "revenue_model":    _ensure_str(item.get("revenue_model")),
            "tech_stack_needed":_ensure_str(item.get("tech_stack_needed")),
            "feasibility":      _ensure_str(item.get("feasibility"), "Medium"),
            "impact":           _ensure_str(item.get("impact"), "Medium"),
        })
    return cleaned


def parse_response(raw_text: str) -> dict:
    """
    Parse a Claude response string into a fully validated dict.

    Args:
        raw_text: Raw text from Claude's response.

    Returns:
        A validated dict containing all analysis fields.

    Raises:
        ParseError: if the response cannot be parsed or all fields are empty.
    """
    if not raw_text:
        raise ParseError("Empty response from Claude.")

    cleaned = _strip_fences(raw_text)

    # Primary parse attempt
    data = None
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: find first {...} block
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
            except json.JSONDecodeError as exc2:
                raise ParseError(
                    f"Could not parse JSON from response.\nError: {exc2}\n\nRaw (first 600 chars):\n{raw_text[:600]}"
                )
        else:
            raise ParseError(
                f"No JSON object found in response.\n\nRaw (first 600 chars):\n{raw_text[:600]}"
            )

    if not isinstance(data, dict):
        raise ParseError(f"Response is valid JSON but not a dict (got {type(data).__name__}).")

    # Fill missing top-level keys
    missing = REQUIRED_TOP_KEYS - set(data.keys())
    if missing:
        logger.warning("Response missing keys: %s — filling with empty defaults", missing)

    # Normalize string fields
    for key in STRING_FIELDS:
        data[key] = _ensure_str(data.get(key))

    # Normalize string-list fields
    for key in STRING_LIST_FIELDS:
        data[key] = _ensure_list(data.get(key))

    # Normalize statistical_analysis
    data["statistical_analysis"] = _validate_stat_analysis(data)

    # Normalize commercialization_opportunities
    data["commercialization_opportunities"] = _validate_commercialization(
        data.get("commercialization_opportunities")
    )

    # Legacy compatibility: return empty arrays instead of synthesizing them
    if "business_ideas" not in data:
        data["business_ideas"] = []

    if "saas_ideas" not in data:
        data["saas_ideas"] = []

    return data
