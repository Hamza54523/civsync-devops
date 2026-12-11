"""
LAYER 3 — one-time email verification codes (FR-36, proposed).

Rules (each one is tested in accounts/tests/test_email_verification.py):
- 6 random digits from a cryptographically secure generator (secrets module);
- only a keyed hash (HMAC-SHA256 with the server SECRET_KEY) is stored, never the code;
- expires after OTP_EXPIRY_MINUTES (10);
- at most OTP_MAX_ATTEMPTS (5) wrong tries, then the code is dead;
- used once; asking for a new code cancels the old one;
- a new code can be sent only every OTP_RESEND_COOLDOWN_SECONDS (60).
"""
import hashlib
import hmac
import secrets
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from accounts.data import repositories as repo


def _hash(user_id: int, code: str) -> str:
    message = f"{user_id}:{code}".encode()
    return hmac.new(settings.SECRET_KEY.encode(), message, hashlib.sha256).hexdigest()


def issue_code(user) -> str | None:
    """Create a new code for `user` and return it, or None while the resend cooldown is running."""
    now = timezone.now()
    last = repo.latest_code(user)
    if last and (now - last.created_at).total_seconds() < settings.OTP_RESEND_COOLDOWN_SECONDS:
        return None
    repo.retire_open_codes(user, now)
    code = f"{secrets.randbelow(10 ** 6):06d}"
    repo.create_code(user, _hash(user.pk, code), now + timedelta(minutes=settings.OTP_EXPIRY_MINUTES))
    return code


def check_code(user, code: str) -> bool:
    """True only for the latest, unused, unexpired code with attempts left. Each wrong try is counted."""
    record = repo.latest_code(user)
    now = timezone.now()
    if record is None or record.used_at or record.expires_at <= now or record.attempts >= settings.OTP_MAX_ATTEMPTS:
        return False
    if hmac.compare_digest(record.code_hash, _hash(user.pk, code)):  # constant-time comparison
        record.used_at = now
        repo.save_code(record, ["used_at"])
        return True
    record.attempts += 1
    repo.save_code(record, ["attempts"])
    return False
