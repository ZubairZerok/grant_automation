"""
engine/prompt_builder.py
========================
Builds the analysis prompt for a single research paper.

Design principles:
- Token-efficient: no fluff, direct JSON-only instruction
- Deep analysis: extracts tech stack, statistical methods, commercialization
  vectors beyond SaaS — hardware, services, products, IP, consulting, etc.
- Structured output validated by parser.py
"""


def build_prompt(paper: dict) -> tuple[str, str]:
    """
    Build a compact, information-dense prompt for the LLM.
    Returns a tuple of (system_prompt, user_prompt).
    System prompt contains the static JSON schema for caching.
    User prompt contains the dynamic paper details.
    """
    title    = paper.get("title")    or "Untitled"
    abstract = paper.get("abstract") or ""
    keywords = paper.get("keywords") or []
    journal  = paper.get("journal")  or "Unknown"
    year     = paper.get("year")     or "?"
    authors  = paper.get("authors")  or []

    kw_str      = ", ".join(keywords[:15]) if keywords else "none"
    authors_str = ", ".join(authors[:4]) if authors else "unknown"
    abstract_str = abstract.strip()[:3000] if abstract else "[no abstract provided — infer from title and keywords]"

    system_prompt = """You are a Research-to-Commercialization Intelligence analyst. Analyze the paper provided by the user and return ONLY a valid JSON object — no markdown, no prose.

Extract and return this exact JSON structure. Be specific, not generic. Use domain knowledge to fill gaps when the abstract is thin.

{
  "summary": "2-3 sentence plain-English summary of the research objective and key findings.",

  "methodology": "Describe the research design and methods used (field surveys, lab experiments, controlled trials, population modeling, GIS mapping, remote sensing, sequencing, review, etc.).",

  "statistical_analysis": {{
    "methods": ["List ONLY statistical/quantitative methods explicitly named in the text, e.g. ANOVA. Do NOT guess."],
    "software_tools": ["List ONLY specific software explicitly named in the text, e.g. SPSS. Do NOT guess."],
    "r_packages": ["List ONLY R packages explicitly named in the text. Do NOT guess."],
    "python_libraries": ["List ONLY Python libraries explicitly named in the text. Do NOT guess."],
    "ai_ml_techniques": ["List ONLY AI/ML techniques explicitly named in the text. Do NOT guess."],
    "gis_remote_sensing": ["List ONLY GIS/RS tools explicitly named in the text. Do NOT guess."],
    "other_tech": ["List ONLY other technologies explicitly named in the text."]
  }},

  "findings": ["Key finding 1", "Key finding 2", "Key finding 3"],

  "research_gaps": ["Specific gap or limitation 1", "Specific gap 2", "Specific gap 3"],

  "commercialization_opportunities": [
    {{
      "type": "One of: SaaS platform | Mobile app | Physical product | Hardware device | Consulting service | Data service | Marketplace | Aquaculture/Agriculture product | Diagnostic kit | Training program | Research tool | IP licensing | Policy advisory",
      "idea": "Specific, concrete commercialization idea with target market and value proposition.",
      "target_customers": "Who buys this (be specific: e.g. shrimp farmers in coastal Bangladesh, fishery regulators, NGOs)",
      "revenue_model": "How money is made: subscription, per-use, product sale, consulting fee, data license, etc.",
      "tech_stack_needed": "What technology is needed to build this: sensors, ML model, mobile app, GIS layers, etc.",
      "feasibility": "High | Medium | Low",
      "impact": "High | Medium | Low"
    }}
  ],

  "customer_segments": ["Segment 1 with specific description", "Segment 2", "Segment 3"],

  "funding_opportunities": ["List ONLY explicit grants, funders, or programs named in the text. If none, return an empty array."],

  "research_to_product_pathway": "1-2 sentences on the most promising direct path from this specific research to a commercially viable product or service. Be concrete.",

  "bangladesh_context": "1-2 sentences on specific relevance to Bangladesh's fisheries sector, regulatory environment, or market opportunity."
}"""

    user_prompt = f"""PAPER:
Title: {title}
Year: {year} | Journal: {journal}
Authors: {authors_str}
Keywords: {kw_str}
Abstract: {abstract_str}"""

    return system_prompt, user_prompt
