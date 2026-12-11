"""Security features that are not tied to one use case (NFR-01, NFR-02)."""
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()
PW = "Strong#Pass1"


class SecurityTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.user = User.objects.create_user(email="c@x.com", password=PW, full_name="Sara Ahmed", email_verified=True)

    def login(self, client=None, password=PW):
        return (client or self.client).post(reverse("auth-login"), {"email": "c@x.com", "password": password},
                                            format="json")

    def test_password_is_stored_as_pbkdf2_hash(self):
        self.assertTrue(self.user.password.startswith("pbkdf2_sha256$"))

    def test_security_headers_are_sent(self):
        r = self.client.get(reverse("health"))
        self.assertEqual(r["X-Frame-Options"], "DENY")
        self.assertEqual(r["X-Content-Type-Options"], "nosniff")
        self.assertEqual(r["Referrer-Policy"], "same-origin")

    def test_session_cookie_is_httponly(self):
        r = self.login()
        self.assertTrue(r.cookies["sessionid"]["httponly"])

    def test_login_gives_a_new_session_id(self):
        self.client.get(reverse("auth-csrf"))
        self.client.session.save()
        before = self.client.session.session_key
        self.login()
        self.assertNotEqual(before, self.client.cookies["sessionid"].value)

    def test_changing_password_ends_other_sessions(self):
        other_device = APIClient()
        self.login(other_device)
        self.login()
        self.client.post(reverse("auth-password-change"), {"current_password": PW, "new_password": "Better#Pass2",
                         "confirm_password": "Better#Pass2"}, format="json")
        self.assertIsNotNone(self.client.get(reverse("auth-me")).json()["user"])      # this device stays in
        self.assertIsNone(other_device.get(reverse("auth-me")).json()["user"])        # the other is logged out

    def test_security_log_records_failed_login_without_the_password(self):
        with self.assertLogs("civsync.security", level="INFO") as logs:
            self.login(password="Wrong#Pass9")
        text = "\n".join(logs.output)
        self.assertIn("event=login_failed", text)
        self.assertNotIn("Wrong#Pass9", text)

    def test_api_denies_by_default(self):
        self.assertEqual(self.client.get("/api/admin/officers/").status_code, 403)
        self.assertEqual(self.client.get("/api/catalog/categories/").status_code, 403)
        self.assertEqual(self.client.get("/api/reports/mine/").status_code, 403)
