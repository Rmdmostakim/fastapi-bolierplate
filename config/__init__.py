from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

def env(key: str, default=None, cast_type=None):
    """
    Get environment variable with optional type casting.
    """
    value = os.getenv(key, default)
    if cast_type and value is not None:
        try:
            return cast_type(value)
        except ValueError:
            return default
    return value
