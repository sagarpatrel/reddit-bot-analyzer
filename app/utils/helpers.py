from datetime import datetime, timedelta


CACHE_HOURS = 6


def is_cache_expired(last_updated):
    return datetime.utcnow() - last_updated > timedelta(hours=CACHE_HOURS)
