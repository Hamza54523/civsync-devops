"""
LAYER 4 — Data access: every database query of the accounts module.

The business-logic layer (services) calls these small functions instead of
writing queries itself, so all database access for accounts is in one place.
"""
from datetime import datetime

from django.db.models import QuerySet

from accounts.data.models import EmailVerificationCode, User
from accounts.domain import CodePurpose, Role


# ---- users ---------------------------------------------------------------
def email_exists(email: str, exclude_user_id: int | None = None) -> bool:
    qs = User.objects.filter(email__iexact=email)
    if exclude_user_id:
        qs = qs.exclude(pk=exclude_user_id)
    return qs.exists()


def find_user_by_email(email: str) -> User | None:
    return User.objects.filter(email__iexact=email).first()


def find_active_user_by_email(email: str) -> User | None:
    return User.objects.filter(email__iexact=email, is_active=True).first()


def find_active_user_by_id(user_id) -> User | None:
    return User.objects.filter(pk=user_id, is_active=True).first()


def create_user(**fields) -> User:
    return User.objects.create_user(**fields)


def save_user(user: User, fields: list[str]) -> User:
    user.save(update_fields=fields)
    return user


def officers() -> QuerySet[User]:
    return User.objects.filter(role=Role.OFFICER).select_related("department").order_by("full_name")


def find_officer(officer_id: int) -> User | None:
    return officers().filter(pk=officer_id).first()


# ---- one-time codes --------------------------------------------------------
def latest_code(user: User, purpose: str = CodePurpose.VERIFY_EMAIL) -> EmailVerificationCode | None:
    return EmailVerificationCode.objects.filter(user=user, purpose=purpose).order_by("-created_at").first()


def retire_open_codes(user: User, now: datetime, purpose: str = CodePurpose.VERIFY_EMAIL) -> None:
    EmailVerificationCode.objects.filter(user=user, purpose=purpose, used_at__isnull=True).update(used_at=now)


def create_code(user: User, code_hash: str, expires_at: datetime, purpose: str = CodePurpose.VERIFY_EMAIL):
    return EmailVerificationCode.objects.create(user=user, purpose=purpose, code_hash=code_hash, expires_at=expires_at)


def save_code(code: EmailVerificationCode, fields: list[str]) -> None:
    code.save(update_fields=fields)
