import re
from datetime import datetime


def slugify(value: str) -> str:
    """
    Create filesystem-friendly slug from human text.
    """
    value = value.lower().strip()
    value = re.sub(r"[^\w\s-]", "", value)
    value = re.sub(r"[\s_-]+", "-", value)
    return value.strip("-") or "untitled"


def timestamp_id() -> str:
    """
    Returns compact timestamp (YYYYMMDD-HHMMSS) for dataset folders.
    """
    return datetime.utcnow().strftime("%Y%m%d-%H%M%S")

