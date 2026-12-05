from app.db import connect

_cache = {}


def total_sales():
    if "total" not in _cache:
        with connect() as conn:
            _cache["total"] = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM orders").fetchone()[0]
    return _cache["total"]


def clear_cache():
    _cache.clear()
