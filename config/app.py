from config import env

import utils.transport
import utils.session
APP_CONFIG = {
    "name": env("APP_NAME", "FastAPI App"),
    "version": env("APP_VERSION", "1.0.0"),
    "env": env("APP_ENV", "development"),
    "host": env("APP_HOST", "localhost"),
    "port": env("APP_PORT", 8000, int),
    "timezone": env("APP_TIMEZONE", "UTC"),
    "debug": env("DEBUG", "False").lower() == "true",
    "ratelimit": {
        "limit": env("RATELIMIT_LIMIT", 60, int),
        "period": env("RATELIMIT_PERIOD", 60, int),
    }
}
