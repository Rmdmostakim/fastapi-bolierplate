from config import env

DATABASES = {
    "default": env("DATABASE_CONNECTION", "mysql"),

    "mysql": {
        "driver": "mysql",
        "host": env("DB_HOST", "localhost"),
        "port": env("DB_PORT", 3306, int),
        "user": env("DB_USER", "root"),
        "password": env("DB_PASSWORD", ""),
        "database": env("DB_NAME", "test"),
    },

    "postgres": {
        "driver": "postgresql",
        "host": env("POSTGRES_HOST", "localhost"),
        "port": env("POSTGRES_PORT", 5432, int),
        "user": env("POSTGRES_USER", "postgres"),
        "password": env("POSTGRES_PASSWORD", ""),
        "database": env("POSTGRES_DB", "test"),
    },

    "mongodb": {
        "driver": "mongodb",
        "url": env("MONGODB_URL", "mongodb://localhost:27017"),
        "database": env("MONGODB_DB", "test"),
    },
}
