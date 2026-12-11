"""
LAYER 3 — emails sent by the accounts module.

Development: Django prints emails in the terminal (console email backend).
Production: set EMAIL_BACKEND/EMAIL_HOST in .env to send real email.
No email ever contains a password.
"""
from django.conf import settings
from django.core.mail import send_mail


def send_verification_code(user, code: str) -> None:
    minutes = settings.OTP_EXPIRY_MINUTES
    send_mail(
        subject="Your CivSync verification code",
        message=(f"Hello {user.full_name},\n\nYour CivSync verification code is: {code}\n\n"
                 f"It expires in {minutes} minutes and can be used once.\n"
                 "CivSync staff will never ask you for this code. If you did not create an account, ignore this email."),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )


def send_password_reset_link(user, link: str) -> None:
    send_mail(
        subject="CivSync password reset",
        message=(f"Hello {user.full_name},\n\nUse this link to set a new CivSync password:\n{link}\n\n"
                 "The link works once and expires in 1 hour. If you did not ask for this, ignore this email."),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )
