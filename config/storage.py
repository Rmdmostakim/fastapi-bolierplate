from config import env

STORAGE_CONFIG = {
    "default": env("STORAGE_TYPE", "local"),  # local, s3, gcs

    "local": {
        "path": env("STORAGE_LOCAL_PATH", "./storage"),
    },

    "s3": {
        "key": env("AWS_ACCESS_KEY_ID", ""),
        "secret": env("AWS_SECRET_ACCESS_KEY", ""),
        "region": env("AWS_DEFAULT_REGION", "us-east-1"),
        "bucket": env("AWS_BUCKET", ""),
        "endpoint": env("AWS_ENDPOINT_URL", None),
    },

    "gcs": {
        "project_id": env("GCS_PROJECT_ID", ""),
        "bucket": env("GCS_BUCKET", ""),
        "credentials_file": env("GCS_CREDENTIALS_FILE", "credentials.json"),
    },
}
