from config import env

CACHE_CONFIG = {
    "default": env("CACHE_TYPE", "simple"),  # simple, redis, memcached
    "timeout": env("CACHE_DEFAULT_TIMEOUT", 86400, int),  # 1 day by default

    "redis": {
        "host": env("REDIS_HOST", "localhost"),
        "port": env("REDIS_PORT", 6379, int),
        "password": env("REDIS_PASSWORD", None),
        "db": env("REDIS_DB", 0, int),
        "prefix": env("CACHE_REDIS_PREFIX", "fastapi_cache_"),
    },

    "memcached": {
        "servers": env("CACHE_MEMCACHED_SERVERS", "127.0.0.1:11211").split(","),
    },

    "simple": {
        "max_entries": env("CACHE_SIMPLE_MAX_ENTRIES", 1000, int),
    },
}
