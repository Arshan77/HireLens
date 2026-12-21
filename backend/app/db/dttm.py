from datetime import datetime, timezone


def utcnow() -> datetime:
    """Naive UTC timestamp (SQLAlchemy DateTime columns are timezone-less)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
