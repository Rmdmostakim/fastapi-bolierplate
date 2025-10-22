from config import env

CORS_CONFIG = {
    # List of allowed origins, default to all
    "origins": env("CORS_ORIGINS", "*").split(",") if env("CORS_ORIGINS") else ["*"],

    # List of allowed HTTP methods
    "methods": env("CORS_METHODS", "GET,POST,PUT,PATCH,DELETE,OPTIONS").split(","),

    # List of allowed headers
    "headers": env("CORS_HEADERS", "Authorization,Content-Type").split(","),

    # Allow credentials (cookies, authorization headers)
    "allow_credentials": env("CORS_ALLOW_CREDENTIALS", "True").lower() == "true",
}
