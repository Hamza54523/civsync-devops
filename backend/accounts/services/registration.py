"""
LAYER 3 — UC-01 Register Account (FR-04) and email verification (FR-36, proposed).

Main flow: the citizen registers -> account created as NOT verified -> a 6-digit code
is emailed -> the citizen enters the code -> email_verified = True -> the citizen can log in.
"""
from accounts.data import repositories as repo
from accounts.domain import Role
from accounts.services import notifications, otp
from accounts.services.validation import (check_password_strength, check_passwords_match, clean_email,
                                          clean_phone)
from core.exceptions import ServiceError
from core.security_log import log_event

INVALID_CODE = "The code is incorrect or has expired. Check the latest email or request a new code."
RESEND_MESSAGE = "If this email belongs to an unverified account, a new code has been sent."


def register_citizen(*, full_name: str, email: str, phone: str, password: str, confirm_password: str, ip: str = ""):
    """Create a Citizen account. The role is fixed here; it is never taken from the request."""
    full_name = full_name.strip()
    if len(full_name) < 3:
        raise ServiceError("Enter your full name.", field="full_name")
    email = clean_email(email)
    phone = clean_phone(phone)
    check_passwords_match(password, confirm_password)
    check_password_strength(password, email=email, full_name=full_name)

    user = repo.create_user(email=email, full_name=full_name, phone=phone, password=password,
                            role=Role.CITIZEN, email_verified=False)
    notifications.send_verification_code(user, otp.issue_code(user))
    log_event("register", email=email, user_id=user.pk, ip=ip)
    return user


def verify_email(*, email: str, code: str, ip: str = ""):
    """Mark the email as verified if the code is right. Same message for every failure (no account probing)."""
    user = repo.find_active_user_by_email(email.strip())
    if user is None or user.email_verified or not otp.check_code(user, code.strip()):
        log_event("verify_email_failed", email=email, ip=ip)
        raise ServiceError(INVALID_CODE, code="invalid_code")
    user.email_verified = True
    repo.save_user(user, ["email_verified"])
    log_event("verify_email_ok", email=user.email, user_id=user.pk, ip=ip)
    return user


def resend_code(*, email: str, ip: str = "") -> str:
    """Send a new code. The answer is the same whether or not the email exists or the cooldown is running."""
    user = repo.find_active_user_by_email(email.strip())
    if user and not user.email_verified:
        code = otp.issue_code(user)
        if code:
            notifications.send_verification_code(user, code)
            log_event("verify_email_resend", email=user.email, user_id=user.pk, ip=ip)
    return RESEND_MESSAGE
