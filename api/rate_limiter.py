"""
api/rate_limiter.py
===================
Lightweight, thread-safe in-memory sliding-window rate limiter for FastAPI.
Zero external dependencies.
"""

import time
import threading
from typing import Dict, List
from fastapi import Request, HTTPException

class InMemoryRateLimiter:
    def __init__(self):
        self._lock = threading.Lock()
        # Storage: endpoint_key -> {ip -> list of timestamps}
        self._records: Dict[str, Dict[str, List[float]]] = {}

    def check(self, request: Request, endpoint_tag: str, max_requests: int, window_seconds: int = 60):
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        key = f"{endpoint_tag}"

        with self._lock:
            if key not in self._records:
                self._records[key] = {}
            endpoint_dict = self._records[key]

            # Prune old timestamps for this IP
            timestamps = endpoint_dict.get(client_ip, [])
            cutoff = now - window_seconds
            valid_timestamps = [ts for ts in timestamps if ts > cutoff]

            if len(valid_timestamps) >= max_requests:
                retry_after = int(window_seconds - (now - valid_timestamps[0])) + 1
                raise HTTPException(
                    status_code=429,
                    detail=f"Rate limit exceeded. Maximum {max_requests} requests per {window_seconds}s. Try again in {retry_after}s.",
                    headers={"Retry-After": str(max(1, retry_after))}
                )

            valid_timestamps.append(now)
            endpoint_dict[client_ip] = valid_timestamps

            # Periodic cleanup of other stale IPs (if dict is large)
            if len(endpoint_dict) > 1000:
                stale_ips = [ip for ip, times in endpoint_dict.items() if not times or times[-1] <= cutoff]
                for ip in stale_ips:
                    del endpoint_dict[ip]

limiter = InMemoryRateLimiter()
