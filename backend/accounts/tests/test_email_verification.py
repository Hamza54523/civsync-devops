"""
Email verification by one-time code (FR-36, proposed) — UC-01 steps after registration.
Each test proves one rule written in accounts/services/otp.py.
"""
import re
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import EmailVerificationCode

User = get_user_model()
PW = "Strong#Pass1"


@override_settings(OTP_RESEND_COOLDOWN_SECONDS=0)
class EmailVerificationTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.client.post(reverse("auth-register"), {"full_name": "Usman Tariq", "email": "usman@x.com",
                         "phone": "03001234567", "password": PW, "confirm_password": PW}, format="json")
        self.user = User.objects.get(email="usman@x.com")

    def last_code(self):
        return re.search(r"\b(\d{6})\b", mail.outbox[-1].body).group(1)

    def verify(self, code, email="usman@x.com"):
        return self.client.post(reverse("auth-verify-email"), {"email": email, "code": code}, format="json")

    def login(self):
        return self.client.post(reverse("auth-login"), {"email": "usman@x.com", "password": PW}, format="json")

    def wrong(self, code):
        return "000000" if code != "000000" else "111111"

    def test_login_is_refused_until_email_is_verified(self):
        r = self.login()
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.json()["code"], "email_not_verified")

    def test_correct_code_verifies_and_then_login_works(self):
        self.assertEqual(self.verify(self.last_code()).status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.email_verified)
        self.assertEqual(self.login().status_code, 200)

    def test_code_is_stored_only_as_a_hash(self):
        code = self.last_code()
        record = EmailVerificationCode.objects.get(user=self.user)
        self.assertNotIn(code, record.code_hash)
        self.assertEqual(len(record.code_hash), 64)   # SHA-256 hex

    def test_wrong_code_is_rejected_with_generic_message(self):
        r = self.verify(self.wrong(self.last_code()))
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["code"], "invalid_code")

    def test_unknown_email_gets_the_same_message_as_a_wrong_code(self):
        a = self.verify(self.wrong(self.last_code()))
        b = self.verify("123456", email="nobody@x.com")
        self.assertEqual((a.status_code, a.json()), (b.status_code, b.json()))

    def test_code_can_be_used_only_once(self):
        code = self.last_code()
        self.assertEqual(self.verify(code).status_code, 200)
        self.assertEqual(self.verify(code).status_code, 400)

    def test_expired_code_is_rejected(self):
        code = self.last_code()
        EmailVerificationCode.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.verify(code).status_code, 400)

    def test_code_dies_after_five_wrong_attempts(self):
        code = self.last_code()
        for _ in range(5):
            self.verify(self.wrong(code))
        self.assertEqual(self.verify(code).status_code, 400)   # even the right code no longer works

    def test_new_code_cancels_the_old_one(self):
        old = self.last_code()
        self.client.post(reverse("auth-verify-resend"), {"email": "usman@x.com"}, format="json")
        new = self.last_code()
        if old != new:
            self.assertEqual(self.verify(old).status_code, 400)
        self.assertEqual(self.verify(new).status_code, 200)

    def test_code_format_is_checked(self):
        r = self.verify("12ab")
        self.assertEqual(r.status_code, 400)
        self.assertIn("code", r.json())

    def test_resend_gives_same_answer_for_unknown_and_verified_emails(self):
        url = reverse("auth-verify-resend")
        a = self.client.post(url, {"email": "usman@x.com"}, format="json")
        b = self.client.post(url, {"email": "nobody@x.com"}, format="json")
        self.assertEqual(a.json(), b.json())
        self.assertEqual(len(mail.outbox), 2)   # registration + one resend; none for the unknown email


class ResendCooldownTests(TestCase):
    def test_resend_is_ignored_during_cooldown(self):
        cache.clear()
        client = APIClient()
        client.post(reverse("auth-register"), {"full_name": "Usman Tariq", "email": "usman@x.com",
                    "phone": "03001234567", "password": PW, "confirm_password": PW}, format="json")
        r = client.post(reverse("auth-verify-resend"), {"email": "usman@x.com"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)   # no second email within 60 seconds

    def test_verify_endpoint_is_rate_limited(self):
        cache.clear()
        client = APIClient()
        codes = [client.post(reverse("auth-verify-email"), {"email": "a@x.com", "code": "123456"},
                             format="json").status_code for _ in range(11)]
        self.assertEqual(codes[-1], 429)
