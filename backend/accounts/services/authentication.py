"""
LAYER 3 — UC-02 Log In (FR-01).

Checks the email and password and returns the user. Creating the session cookie
is HTTP work, so the API layer does it after this function succeeds.
"""
from django.contrib.auth import authenticate

from accounts.data import repositories as repo
from core.exceptions import ForbiddenError, ServiceError
from core.security_log import log_event

GENERIC_LOGIN_ERROR = "Email or password is incorrect."
DEACTIVATED = "Your account is deactivated. Please contact the System Administrator."
NOT_VERIFIED = "Please verify your email address first. Enter the 6-digit code we emailed you."


def check_credentials(*, email: str, password: str, ip: str = ""):
    email = email.strip().lower()
    # Django's authenticate() hashes the password even for unknown emails, so the
    # response time does not reveal which emails are registered.
    user = authenticate(username=email, password=password)
    if user is None:
        inactive = repo.find_user_by_email(email)
        if inactive and not inactive.is_active and inactive.check_password(password):
            log_event("login_blocked_inactive", email=email, user_id=inactive.pk, ip=ip)
            raise ForbiddenError(DEACTIVATED, code="account_inactive")      # UC-02 alt. flow 4a
        log_event("login_failed", email=email, ip=ip)
        raise ServiceError(GENERIC_LOGIN_ERROR, code="invalid_credentials")  # UC-02 alt. flow 3a
    if not user.email_verified:
        log_event("login_blocked_unverified", email=email, user_id=user.pk, ip=ip)
        raise ForbiddenError(NOT_VERIFIED, code="email_not_verified")      # UC-02 alt. flow 4b (new)
    log_event("login_ok", email=email, user_id=user.pk, ip=ip)
    return user
