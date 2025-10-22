from config import env

REDIS_CONFIG = {
    "host": env("REDIS_HOST", "localhost"),
    "port": env("REDIS_PORT", 6379, int),
    "password": env("REDIS_PASSWORD", None),
    "db": env("REDIS_DB", 0, int),
}
