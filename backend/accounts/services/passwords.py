"""
LAYER 3 — UC-03 Reset Forgotten Password (FR-02) and UC-04 Change Password.
"""
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from accounts.data import repositories as repo
from accounts.services import notifications
from accounts.services.validation import check_password_strength, check_passwords_match
from core.exceptions import ServiceError
from core.security_log import log_event

RESET_SENT_MESSAGE = "If this email is registered, a password reset link has been sent."
INVALID_LINK_MESSAGE = "This reset link is invalid or has expired. Please request a new one."


# ---- UC-04 Change Password --------------------------------------------------
def change_password(user, *, current_password: str, new_password: str, confirm_password: str, ip: str = ""):
    if not user.check_password(current_password):
        raise ServiceError("Your current password is incorrect.", field="current_password")
    check_passwords_match(new_password, confirm_password)
    if new_password == current_password:
        raise ServiceError("The new password must be different from the current one.", field="new_password")
    check_password_strength(new_password, user=user, field="new_password")
    user.set_password(new_password)
    user.must_change_password = False
    repo.save_user(user, ["password", "must_change_password"])
    # Changing the password also ends every OTHER session of this user (Django checks a password hash in each session).
    log_event("password_changed", email=user.email, user_id=user.pk, ip=ip)
    return user


# ---- UC-03 Reset Forgotten Password ------------------------------------------
def request_reset(*, email: str, ip: str = "") -> str:
    """Email a one-time link. The same answer is returned for unknown emails (no account probing)."""
    user = repo.find_active_user_by_email(email.strip())
    if user:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)   # becomes invalid once the password changes
        notifications.send_password_reset_link(user, f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}")
        log_event("password_reset_requested", email=user.email, user_id=user.pk, ip=ip)
    return RESET_SENT_MESSAGE


def confirm_reset(*, uid: str, token: str, new_password: str, confirm_password: str, ip: str = ""):
    check_passwords_match(new_password, confirm_password)
    try:
        user = repo.find_active_user_by_id(force_str(urlsafe_base64_decode(uid)))
    except (ValueError, TypeError, OverflowError):
        user = None
    if user is None or not default_token_generator.check_token(user, token):
        log_event("password_reset_bad_link", ip=ip)
        raise ServiceError(INVALID_LINK_MESSAGE, code="invalid_link")
    check_password_strength(new_password, user=user, field="new_password")
    user.set_password(new_password)
    user.must_change_password = False
    user.email_verified = True   # the reset link proves the user controls this email
    repo.save_user(user, ["password", "must_change_password", "email_verified"])
    log_event("password_reset_done", email=user.email, user_id=user.pk, ip=ip)
    return user
