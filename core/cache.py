import time
from typing import Any, Optional

# optional imports (don't fail if not installed)
try:
    from cachetools import TTLCache as _TTLCache
except Exception:
    _TTLCache = None

try:
    import redis as _redis
except Exception:
    _redis = None

try:
    import pylibmc as _pylibmc
except Exception:
    _pylibmc = None

from core.config import config

# Fallback simple TTL cache if cachetools is not available
class SimpleTTLCache:
    def __init__(self, maxsize=1000, ttl=86400):
        self._store = {}  # key -> (value, expire_at)
        self._ttl = ttl
        self._maxsize = maxsize

    def _purge(self):
        now = time.time()
        keys = [k for k, (_, exp) in self._store.items() if exp is not None and exp <= now]
        for k in keys:
            self._store.pop(k, None)

    def get(self, key, default=None):
        self._purge()
        item = self._store.get(key)
        if item is None:
            return default
        val, _ = item
        return val

    def __setitem__(self, key, value):
        if len(self._store) >= self._maxsize and key not in self._store:
            # simple eviction: remove oldest entry by expiry timestamp
            oldest = min(self._store.items(), key=lambda kv: kv[1][1] or 0)[0]
            self._store.pop(oldest, None)
        self._store[key] = (value, time.time() + self._ttl if self._ttl else None)

    def pop(self, key, default=None):
        item = self._store.pop(key, None)
        return item[0] if item else default

    def __contains__(self, key):
        self._purge()
        return key in self._store

    def set(self, key, value, ttl=None):
        ttl_used = ttl if ttl is not None else self._ttl
        self._store[key] = (value, time.time() + ttl_used if ttl_used else None)

    def delete(self, key):
        self._store.pop(key, None)


class Cache:
    _instance = None

    def __init__(self):
        self.default = config("cache.default", "simple")
        self.timeout = int(config("cache.timeout", 86400))  # default 1 day
        self.cache_backend = None
        self.backend_type = "simple"

        if self.default == "redis" and _redis:
            r_conf = config("cache.redis", {}) or {}
            host = r_conf.get("host", "127.0.0.1")
            port = int(r_conf.get("port", 6379))
            db = int(r_conf.get("db", 0))
            password = r_conf.get("password", None)
            try:
                self.cache_backend = _redis.Redis(
                    host=host,
                    port=port,
                    db=db,
                    password=password,
                    decode_responses=True
                )
                self.backend_type = "redis"
            except Exception:
                self._setup_ttl_fallback()
        elif self.default == "memcached" and _pylibmc:
            servers = config("cache.memcached.servers", ["127.0.0.1"])
            try:
                self.cache_backend = _pylibmc.Client(servers, binary=True)
                self.backend_type = "memcached"
            except Exception:
                self._setup_ttl_fallback()
        else:
            self._setup_ttl_fallback()

    def _setup_ttl_fallback(self):
        if _TTLCache:
            max_entries = int(config("cache.simple.max_entries", 1000))
            self.cache_backend = _TTLCache(maxsize=max_entries, ttl=self.timeout)
            self.backend_type = "ttl"
        else:
            max_entries = int(config("cache.simple.max_entries", 1000))
            self.cache_backend = SimpleTTLCache(maxsize=max_entries, ttl=self.timeout)
            self.backend_type = "ttl"

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # Basic methods
    @classmethod
    def get(cls, key: str, default: Any = None) -> Any:
        inst = cls.instance()
        cache = inst.cache_backend
        backend = inst.backend_type

        if backend == "ttl":
            if hasattr(cache, "get"):
                return cache.get(key, default)
            return default

        if backend == "redis" and _redis:
            try:
                val = cache.get(key)
                return val if val is not None else default
            except Exception:
                return default

        if backend == "memcached" and _pylibmc:
            try:
                val = cache.get(key)
                return val if val is not None else default
            except Exception:
                return default

        return default

    @classmethod
    def put(cls, key: str, value: Any, ttl: Optional[int] = None):
        ttl = ttl or cls.instance().timeout
        inst = cls.instance()
        cache = inst.cache_backend
        backend = inst.backend_type

        if backend == "ttl":
            if hasattr(cache, "set"):
                cache.set(key, value, ttl=ttl)
            else:
                cache[key] = value
        elif backend == "redis" and _redis:
            try:
                cache.set(key, value, ex=ttl)
            except Exception:
                pass
        elif backend == "memcached" and _pylibmc:
            try:
                cache.set(key, value, time=ttl)
            except Exception:
                pass

    @classmethod
    def has(cls, key: str) -> bool:
        inst = cls.instance()
        if inst.backend_type == "ttl":
            cache = inst.cache_backend
            if hasattr(cache, "__contains__"):
                return key in cache
            return cache.get(key) is not None
        return cls.get(key) is not None

    @classmethod
    def forget(cls, key: str):
        inst = cls.instance()
        cache = inst.cache_backend
        backend = inst.backend_type

        if backend == "ttl":
            if hasattr(cache, "pop"):
                cache.pop(key, None)
            elif hasattr(cache, "delete"):
                cache.delete(key)
        elif backend == "redis" and _redis:
            try:
                cache.delete(key)
            except Exception:
                pass
        elif backend == "memcached" and _pylibmc:
            try:
                cache.delete(key)
            except Exception:
                pass

    # Laravel-like "remember" for query caching
    @classmethod
    def remember(cls, key: str, ttl: Optional[int] = None, callback=None):
        """
        Example: Cache.remember("users_all", ttl=3600, callback=lambda: get_users())
        """
        if cls.has(key):
            return cls.get(key)

        if callback and callable(callback):
            result = callback()
            cls.put(key, result, ttl)
            return result
        return None
