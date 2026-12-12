"""One place to get 'now', so tests can control time easily."""
from datetime import datetime, timezone


def utc_now() -> datetime:
    """Current time as a naive UTC datetime (how we store dates in SQLite)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
