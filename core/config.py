from core.config_loader import config_data

def config(key: str = None, default=None):
    """
    Laravel-like config() helper using dot notation.
    Works with dicts only.
    """
    if not key:
        return config_data

    keys = key.split(".")
    value = config_data

    for k in keys:
        # Get attribute if exists
        if hasattr(value, k):
            value = getattr(value, k)
        # Get from dict if possible
        elif isinstance(value, dict) and k in value:
            value = value[k]
        else:
            return default

    return value
