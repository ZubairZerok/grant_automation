"""
scholar_insyt_client.py
========================
Python client SDK for the second Antigravity SaaS codebase.
Enables querying the remote ScholarInsyt Business Intelligence API
without needing any local dataset or database.
"""

from typing import Optional, Dict, Any, List
import requests

class ScholarInsytClient:
    def __init__(self, base_url: str, api_key: Optional[str] = None, timeout: int = 15):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({
                "X-API-Key": self.api_key,
                "Authorization": f"Bearer {self.api_key}"
            })

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        res = self.session.get(url, params=params, timeout=self.timeout)
        res.raise_for_status()
        return res.json()

    def _post(self, path: str, json_data: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        res = self.session.post(url, json=json_data, timeout=self.timeout)
        res.raise_for_status()
        return res.json()

    def get_global_stats(self) -> Dict[str, Any]:
        return self._get("/api/stats/global")

    def get_research_tools_ecosystem(self, domain: str = "", tier: str = "", q: str = "") -> Dict[str, Any]:
        return self._get("/api/business/research-tools/ecosystem", {
            "domain": domain,
            "tier": tier,
            "q": q
        })

    def get_product_detail(self, slug_or_id: str, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        return self._get(f"/api/business/research-tools/products/{slug_or_id}", {
            "page": page,
            "limit": limit
        })

    def get_commercial_opportunities(self, q: str = "", opp_type: str = "", feasibility: str = "", page: int = 1, limit: int = 50) -> Dict[str, Any]:
        return self._get("/api/business", {
            "q": q,
            "opp_type": opp_type,
            "feasibility": feasibility,
            "page": page,
            "limit": limit
        })

    def merge_ideas(self, opp_ids: List[int]) -> Dict[str, Any]:
        return self._post("/api/business/merge", {"opp_ids": opp_ids})

    def search_papers(self, q: str = "", topic: str = "", min_citations: int = 0, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        return self._get("/api/search", {
            "q": q,
            "topic": topic,
            "min_citations": min_citations,
            "page": page,
            "limit": limit
        })
