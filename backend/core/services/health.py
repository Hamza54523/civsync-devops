"""Layer 3 — business logic: the system health check."""
from core.data.health import ping_database


def system_status() -> dict:
    return {"status": "ok", "service": "civsync-api", "database": ping_database()}
