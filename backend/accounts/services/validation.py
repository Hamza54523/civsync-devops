"""LAYER 3 — shared input rules for the accounts module (used by several use cases)."""
import re

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

from accounts.data import repositories as repo
from core.exceptions import ServiceError

PHONE_RE = re.compile(r"^(\+92|0)3\d{9}$")   # 03XXXXXXXXX or +923XXXXXXXXX


def clean_email(email: str, *, exclude_user_id: int | None = None) -> str:
    """Lower-case the email and refuse it if another account already uses it (any letter case)."""
    email = email.strip().lower()
    if repo.email_exists(email, exclude_user_id):
        raise ServiceError("An account with this email already exists.", field="email", code="email_taken")
    return email


def clean_phone(phone: str) -> str:
    phone = (phone or "").replace(" ", "").replace("-", "")
    if not PHONE_RE.match(phone):
        raise ServiceError("Enter a mobile number like 03001234567 or +923001234567.", field="phone")
    return phone


def check_password_strength(password: str, *, user=None, email: str = "", full_name: str = "",
                            field: str = "password") -> None:
    """Django's password rules: at least 8 characters, not common, not all numbers, not like the name/email."""
    from accounts.data.models import User  # unsaved probe object; nothing is written
    probe = user or User(email=email, full_name=full_name)
    try:
        validate_password(password, user=probe)
    except DjangoValidationError as exc:
        raise ServiceError(" ".join(exc.messages), field=field, code="weak_password")


def check_passwords_match(password: str, confirm: str) -> None:
    if password != confirm:
        raise ServiceError("The two passwords do not match.", field="confirm_password", code="mismatch")
