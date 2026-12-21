"""Minimal in-process sliding-window rate limiter.

ponytail: per-worker memory only (resets on restart, not shared across Render
instances). Good enough for a single free-tier instance; swap for Redis-backed
limits (slowapi + storage_uri) if the API scales horizontally.
"""
import time
from collections import defaultdict, deque
from threading import Lock
from typing import Deque, Dict, Optional

from fastapi import HTTPException, Request, status


class RateLimiter:
    def __init__(self) -> None:
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, limit: int, window_seconds: int) -> Optional[int]:
        """Record a hit. Returns retry-after seconds if over limit, else None."""
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            hits = self._hits[key]
            while hits and hits[0] <= cutoff:
                hits.popleft()
            if len(hits) >= limit:
                return max(1, int(hits[0] + window_seconds - now) + 1)
            hits.append(now)
            # Opportunistic cleanup so the dict does not grow without bound
            if len(self._hits) > 10_000:
                for k in [k for k, v in self._hits.items() if not v]:
                    del self._hits[k]
        return None

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


limiter = RateLimiter()


def client_ip(request: Request) -> str:
    """Best-effort client IP. Render/Vercel sit behind a proxy, so prefer the
    first X-Forwarded-For hop; fall back to the socket peer."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def rate_limit(scope: str, limit: int, window_seconds: int):
    """FastAPI dependency enforcing `limit` requests per `window_seconds` per IP."""

    def _dependency(request: Request) -> None:
        retry_after = limiter.check(f"{scope}:{client_ip(request)}", limit, window_seconds)
        if retry_after is not None:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please wait and try again.",
                headers={"Retry-After": str(retry_after)},
            )

    return _dependency
