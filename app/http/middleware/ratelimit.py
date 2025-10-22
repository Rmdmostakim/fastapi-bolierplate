import time
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from core.config import config
from core.dependencies.storage import _throttle_storage

class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Global rate limit middleware for all requests.
    """

    def __init__(self, app, limit: int = None, period: int = None):
        super().__init__(app)
        self.limit = limit or config("app.ratelimit.limit", 60)
        self.period = period or config("app.ratelimit.period", 60)

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host
        now = time.time()
        window_start = now - self.period

        timestamps = _throttle_storage.get(client_ip, [])
        timestamps = [t for t in timestamps if t > window_start]

        if len(timestamps) >= self.limit:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded. Max {self.limit} requests per {self.period} seconds."
            )

        timestamps.append(now)
        _throttle_storage[client_ip] = timestamps

        return await call_next(request)
