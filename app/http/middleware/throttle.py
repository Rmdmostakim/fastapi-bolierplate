import time
from fastapi import Request, HTTPException, Depends
from core.config import config
from core.dependencies.storage import _throttle_storage

def throttle(limit: int = None, period: int = None):
    """
    Route-specific throttle dependency.
    Usage: Depends(throttle(limit=5, period=60))
    """
    limit = limit or config("app.throttle.limit", 60)
    period = period or config("app.throttle.period", 60)

    async def _throttle_dep(request: Request):
        client_ip = request.client.host
        now = time.time()
        window_start = now - period

        timestamps = _throttle_storage.get(client_ip, [])
        timestamps = [t for t in timestamps if t > window_start]

        if len(timestamps) >= limit:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded. Max {limit} requests per {period} seconds."
            )

        timestamps.append(now)
        _throttle_storage[client_ip] = timestamps

    return _throttle_dep
