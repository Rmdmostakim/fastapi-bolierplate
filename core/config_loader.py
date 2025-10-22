from config.app import APP_CONFIG
from config.cache import CACHE_CONFIG
from config.storage import STORAGE_CONFIG
from config.log import LOG_CONFIG
from config.database import DATABASES
from config.redis import REDIS_CONFIG

class ConfigLoader:
    app = APP_CONFIG
    cache = CACHE_CONFIG
    storage = STORAGE_CONFIG
    log = LOG_CONFIG
    database = DATABASES
    redis = REDIS_CONFIG

# Global configuration instance
config_data = ConfigLoader()
