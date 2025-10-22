from config import env

MAIL_CONFIG = {
    "driver": env("MAIL_DRIVER", "smtp"),
    "smtp": {
        "host": env("MAIL_HOST", "localhost"),
        "port": env("MAIL_PORT", 587, int),
        "username": env("MAIL_USERNAME", ""),
        "password": env("MAIL_PASSWORD", ""),
        "encryption": env("MAIL_ENCRYPTION", "tls"),
    },
    "from_email": env("MAIL_FROM_EMAIL", "no-reply@example.com"),
    "from_name": env("MAIL_FROM_NAME", "FastAPI App"),
    "sendgrid_api_key": env("SENDGRID_API_KEY", ""),
    "ses": {
        "access_key": env("SES_ACCESS_KEY", ""),
        "secret_key": env("SES_SECRET_KEY", ""),
        "region": env("SES_REGION", "us-east-1")
    }
}
