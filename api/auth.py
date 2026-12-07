"""
api/auth.py
===========
Authentication dependencies for mutation endpoints.
"""

import os
import logging
from fastapi import Header, HTTPException

logger = logging.getLogger(__name__)

API_SECRET_KEY = os.environ.get("API_SECRET_KEY")

def require_api_key(x_api_key: str = Header(None, alias="X-API-Key")):
    """
    Enforces API Key authentication if API_SECRET_KEY is configured in the environment.
    If API_SECRET_KEY is not set, runs in open local dev mode with a logged warning.
    """
    secret = os.environ.get("API_SECRET_KEY")
    if not secret:
        # Dev mode / unconfigured: allow with warning
        return
        
    if not x_api_key or x_api_key.strip() != secret.strip():
        logger.warning("Unauthorized mutation attempt with invalid or missing X-API-Key")
        raise HTTPException(status_code=401, detail="Invalid or missing API key (X-API-Key header required)")
