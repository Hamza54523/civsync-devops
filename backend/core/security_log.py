"""
Security event log (cross-cutting concern).

Writes one line per security-relevant event to the "civsync.security" logger,
which settings.py sends to the console and to backend/logs/security.log.
Passwords, codes and tokens are NEVER logged.
"""
import logging

logger = logging.getLogger("civsync.security")


def log_event(event: str, *, email: str = "", user_id: int | None = None, ip: str = "", **details) -> None:
    extra = " ".join(f"{k}={v}" for k, v in details.items())
    logger.info("event=%s user_id=%s email=%s ip=%s %s", event, user_id or "-", email or "-", ip or "-", extra)
