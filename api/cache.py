"""
api/cache.py
============
Tiny thread-safe TTL cache for expensive, read-mostly aggregate endpoints.

The corpus only changes when the offline pipelines run, yet every dashboard /
topics / trends request re-aggregated hundreds of thousands of rows.  Under 30
concurrent users that pushed tail latency to ~13s.  Caching the computed JSON
for a few minutes (with single-flight so a cold key is computed once, not N
times in parallel) brings repeat requests down to microseconds.
"""

from __future__ import annotations

import functools
import threading
import time
from typing import Any, Callable, Dict, Hashable, Tuple

_store: Dict[Hashable, Tuple[float, Any]] = {}
_store_lock = threading.Lock()
_key_locks: Dict[Hashable, threading.Lock] = {}
_MAX_ENTRIES = 2048


def _key_lock(key: Hashable) -> threading.Lock:
    with _store_lock:
        lock = _key_locks.get(key)
        if lock is None:
            lock = _key_locks[key] = threading.Lock()
        return lock


def get_or_compute(key: Hashable, ttl: float, compute: Callable[[], Any]) -> Any:
    now = time.monotonic()
    hit = _store.get(key)
    if hit and hit[0] > now:
        return hit[1]
    with _key_lock(key):  # single-flight per key
        hit = _store.get(key)
        if hit and hit[0] > time.monotonic():
            return hit[1]
        value = compute()
        with _store_lock:
            if len(_store) >= _MAX_ENTRIES:
                # Drop expired entries first, then the oldest quarter.
                now = time.monotonic()
                for k in [k for k, (exp, _) in _store.items() if exp <= now]:
                    _store.pop(k, None)
                if len(_store) >= _MAX_ENTRIES:
                    for k in sorted(_store, key=lambda k: _store[k][0])[: _MAX_ENTRIES // 4]:
                        _store.pop(k, None)
            _store[key] = (time.monotonic() + ttl, value)
        return value


def cached(ttl: float = 300.0):
    """Cache a plain function's return value keyed by its (hashable) arguments."""

    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            key = (fn.__module__, fn.__qualname__, args, tuple(sorted(kwargs.items())))
            return get_or_compute(key, ttl, lambda: fn(*args, **kwargs))

        wrapper.cache_clear = clear  # type: ignore[attr-defined]
        return wrapper

    return decorator


def clear() -> None:
    with _store_lock:
        _store.clear()
