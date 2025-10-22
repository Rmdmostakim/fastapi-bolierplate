from config import env

LOG_CONFIG = {
    "stack": env("LOG_STACK", "daily"),  # daily, single, stack
    "storage": env("LOG_STORAGE", "file"),  # file, stdout, database

    "file": {
        "path": env("LOG_FILE_PATH", "./storage/logs/app.log"),
        "max_size": env("LOG_FILE_MAX_SIZE", 10_000_000, int),  # in bytes
        "backup_count": env("LOG_FILE_BACKUP_COUNT", 7, int),
    },

    "stdout": {
        "level": env("LOG_STDOUT_LEVEL", "info"),  # info, warning, error, debug
    },

    "database": {
        "table": env("LOG_DB_TABLE", "logs"),
        "connection": env("LOG_DB_CONNECTION", "mysql"),
    },
}
