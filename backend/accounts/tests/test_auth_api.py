"""
API tests for the authentication module (WBS 5.1), one class per use case UC-01 to UC-05.
Test names say what is checked, so the output can go straight into Chapter 6.
"""
import re

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.domain import Role
from catalog.models import Department

User = get_user_model()
PW = "Strong#Pass1"
NEW_PW = "Better#Pass2"


class AuthTestCase(TestCase):
    def setUp(self):
        cache.clear()  # reset throttling counters between tests
        self.client = APIClient()
        self.dept = Department.objects.create(name="Water and Sanitation Agency", short_name="WASA")
        ok = {"email_verified": True}
        self.citizen = User.objects.create_user(email="citizen@x.com", password=PW, full_name="Sara Ahmed", **ok)
        self.admin = User.objects.create_user(email="admin@x.com", password=PW, full_name="Admin User", role=Role.ADMIN, **ok)
        self.officer = User.objects.create_user(email="officer@x.com", password=PW, full_name="Bilal Officer",
                                                role=Role.OFFICER, department=self.dept, **ok)

    def login(self, email, password=PW):
        return self.client.post(reverse("auth-login"), {"email": email, "password": password}, format="json")


class RegisterTests(AuthTestCase):
    """UC-01 Register Account"""

    def payload(self, **kw):
        data = {"full_name": "Usman Tariq", "email": "usman@x.com", "phone": "03001234567",
                "password": PW, "confirm_password": PW}
        data.update(kw); return data

    def test_valid_registration_creates_unverified_citizen_and_emails_a_code(self):
        r = self.client.post(reverse("auth-register"), self.payload(), format="json")
        self.assertEqual(r.status_code, 201)
        user = User.objects.get(email="usman@x.com")
        self.assertEqual(user.role, Role.CITIZEN)
        self.assertTrue(user.check_password(PW))
        self.assertFalse(user.email_verified)
        self.assertEqual(len(mail.outbox), 1)
        self.assertRegex(mail.outbox[0].body, r"\b\d{6}\b")

    def test_role_in_request_is_ignored(self):
        r = self.client.post(reverse("auth-register"), self.payload(role="ADMIN"), format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(User.objects.get(email="usman@x.com").role, Role.CITIZEN)

    def test_duplicate_email_rejected_ignoring_case(self):
        r = self.client.post(reverse("auth-register"), self.payload(email="CITIZEN@X.com"), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("email", r.json())

    def test_weak_password_rejected(self):
        r = self.client.post(reverse("auth-register"), self.payload(password="12345678", confirm_password="12345678"), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("password", r.json())

    def test_password_mismatch_rejected(self):
        r = self.client.post(reverse("auth-register"), self.payload(confirm_password="Other#Pass9"), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("confirm_password", r.json())

    def test_invalid_phone_rejected(self):
        r = self.client.post(reverse("auth-register"), self.payload(phone="12345"), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("phone", r.json())

    def test_missing_fields_rejected(self):
        r = self.client.post(reverse("auth-register"), {}, format="json")
        self.assertEqual(r.status_code, 400)
        for field in ("full_name", "email", "phone", "password", "confirm_password"):
            self.assertIn(field, r.json())


class LoginLogoutTests(AuthTestCase):
    """UC-02 Log In, including logging out (end of the session)"""

    def test_login_returns_role(self):
        for user, role in ((self.citizen, "CITIZEN"), (self.officer, "OFFICER"), (self.admin, "ADMIN")):
            self.client = APIClient()
            r = self.login(user.email)
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json()["user"]["role"], role)

    def test_login_email_is_case_insensitive(self):
        self.assertEqual(self.login("CITIZEN@X.COM").status_code, 200)

    def test_wrong_password_gives_generic_message(self):
        r = self.login(self.citizen.email, "Wrong#Pass1")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["detail"], "Email or password is incorrect.")

    def test_unknown_email_gives_same_generic_message(self):
        r = self.login("nobody@x.com")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["detail"], "Email or password is incorrect.")

    def test_deactivated_account_cannot_log_in(self):
        self.officer.is_active = False; self.officer.save()
        r = self.login(self.officer.email)
        self.assertEqual(r.status_code, 403)
        self.assertIn("deactivated", r.json()["detail"])

    def test_me_returns_null_when_logged_out_and_user_when_logged_in(self):
        self.assertIsNone(self.client.get(reverse("auth-me")).json()["user"])
        self.login(self.citizen.email)
        self.assertEqual(self.client.get(reverse("auth-me")).json()["user"]["email"], self.citizen.email)

    def test_logout_ends_session_on_server(self):
        self.login(self.citizen.email)
        self.assertEqual(self.client.post(reverse("auth-logout")).status_code, 200)
        self.assertIsNone(self.client.get(reverse("auth-me")).json()["user"])
        self.assertEqual(self.client.post(reverse("auth-logout")).status_code, 403)  # no longer logged in

    def test_login_is_throttled_after_ten_attempts(self):
        codes = [self.login(self.citizen.email, "Wrong#Pass1").status_code for _ in range(11)]
        self.assertEqual(codes[-1], 429)


class CsrfTests(AuthTestCase):
    """NFR-01: state-changing requests need a CSRF token, even for login."""

    def test_login_without_csrf_token_is_rejected(self):
        client = APIClient(enforce_csrf_checks=True)
        r = client.post(reverse("auth-login"), {"email": self.citizen.email, "password": PW}, format="json")
        self.assertEqual(r.status_code, 403)

    def test_login_with_csrf_token_succeeds(self):
        client = APIClient(enforce_csrf_checks=True)
        client.get(reverse("auth-csrf"))
        token = client.cookies["csrftoken"].value
        r = client.post(reverse("auth-login"), {"email": self.citizen.email, "password": PW}, format="json",
                        HTTP_X_CSRFTOKEN=token)
        self.assertEqual(r.status_code, 200)


class ChangePasswordTests(AuthTestCase):
    """UC-04 Change Password"""

    def change(self, current=PW, new=NEW_PW, confirm=None):
        return self.client.post(reverse("auth-password-change"),
                                {"current_password": current, "new_password": new, "confirm_password": confirm or new}, format="json")

    def test_requires_login(self):
        self.assertEqual(self.change().status_code, 403)

    def test_wrong_current_password_rejected(self):
        self.login(self.citizen.email)
        r = self.change(current="Wrong#Pass1")
        self.assertEqual(r.status_code, 400)
        self.assertIn("current_password", r.json())

    def test_same_as_current_rejected(self):
        self.login(self.citizen.email)
        self.assertEqual(self.change(new=PW).status_code, 400)

    def test_success_keeps_user_logged_in_and_old_password_stops_working(self):
        self.login(self.citizen.email)
        self.assertEqual(self.change().status_code, 200)
        self.assertIsNotNone(self.client.get(reverse("auth-me")).json()["user"])  # still logged in
        self.client = APIClient()
        self.assertEqual(self.login(self.citizen.email, PW).status_code, 400)
        self.assertEqual(self.login(self.citizen.email, NEW_PW).status_code, 200)

    def test_change_clears_must_change_password(self):
        self.officer.must_change_password = True; self.officer.save()
        self.login(self.officer.email)
        self.change()
        self.officer.refresh_from_db()
        self.assertFalse(self.officer.must_change_password)


class PasswordResetTests(AuthTestCase):
    """UC-03 Reset Forgotten Password"""

    def request_reset(self, email):
        return self.client.post(reverse("auth-password-reset"), {"email": email}, format="json")

    def link_parts(self):
        m = re.search(r"/reset-password/([^/\s]+)/([^/\s]+)", mail.outbox[-1].body)
        return m.group(1), m.group(2)

    def confirm(self, uid, token, pw=NEW_PW):
        return self.client.post(reverse("auth-password-reset-confirm"),
                                {"uid": uid, "token": token, "new_password": pw, "confirm_password": pw}, format="json")

    def test_registered_and_unknown_emails_get_identical_response(self):
        a = self.request_reset(self.citizen.email); b = self.request_reset("nobody@x.com")
        self.assertEqual(a.status_code, b.status_code)
        self.assertEqual(a.json(), b.json())
        self.assertEqual(len(mail.outbox), 1)  # only the registered email received a link

    def test_full_reset_flow(self):
        self.request_reset(self.citizen.email)
        uid, token = self.link_parts()
        self.assertEqual(self.confirm(uid, token).status_code, 200)
        self.assertEqual(self.login(self.citizen.email, NEW_PW).status_code, 200)

    def test_reset_link_works_only_once(self):
        self.request_reset(self.citizen.email)
        uid, token = self.link_parts()
        self.assertEqual(self.confirm(uid, token).status_code, 200)
        self.assertEqual(self.confirm(uid, token, "Another#Pass3").status_code, 400)

    def test_invalid_token_rejected(self):
        self.request_reset(self.citizen.email)
        uid, _ = self.link_parts()
        self.assertEqual(self.confirm(uid, "bad-token").status_code, 400)

    def test_weak_new_password_rejected(self):
        self.request_reset(self.citizen.email)
        uid, token = self.link_parts()
        self.assertEqual(self.confirm(uid, token, "12345678").status_code, 400)

    def test_email_never_contains_the_password(self):
        self.request_reset(self.citizen.email)
        self.assertNotIn(PW, mail.outbox[-1].body)


class OfficerManagementTests(AuthTestCase):
    """UC-05 Manage Officer Accounts"""

    url = "/api/admin/officers/"

    def new_officer(self, **kw):
        data = {"full_name": "Hina Officer", "email": "hina@x.com", "phone": "03111234567",
                "department": self.dept.id, "temporary_password": "Temp#Pass77"}
        data.update(kw); return data

    def test_citizen_and_officer_cannot_manage_officers(self):
        for user in (self.citizen, self.officer):
            self.client = APIClient(); self.login(user.email)
            self.assertEqual(self.client.get(self.url).status_code, 403)
            self.assertEqual(self.client.post(self.url, self.new_officer(), format="json").status_code, 403)

    def test_anonymous_cannot_manage_officers(self):
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_admin_creates_officer_with_department_and_must_change_password(self):
        self.login(self.admin.email)
        r = self.client.post(self.url, self.new_officer(), format="json")
        self.assertEqual(r.status_code, 201)
        officer = User.objects.get(email="hina@x.com")
        self.assertEqual(officer.role, Role.OFFICER)
        self.assertEqual(officer.department, self.dept)
        self.assertTrue(officer.must_change_password)
        self.assertNotIn("temporary_password", r.json())

    def test_department_is_required(self):
        self.login(self.admin.email)
        r = self.client.post(self.url, self.new_officer(department=None), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("department", r.json())

    def test_duplicate_email_rejected(self):
        self.login(self.admin.email)
        r = self.client.post(self.url, self.new_officer(email="CITIZEN@x.com"), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("email", r.json())

    def test_department_must_be_active(self):
        self.dept.is_active = False; self.dept.save()
        self.login(self.admin.email)
        r = self.client.post(self.url, self.new_officer(), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("department", r.json())

    def test_admin_created_officer_can_log_in_without_email_code(self):
        self.login(self.admin.email)
        self.client.post(self.url, self.new_officer(), format="json")
        self.client = APIClient()
        self.assertEqual(self.login("hina@x.com", "Temp#Pass77").status_code, 200)

    def test_list_contains_only_officers(self):
        self.login(self.admin.email)
        emails = [o["email"] for o in self.client.get(self.url).json()]
        self.assertEqual(emails, [self.officer.email])

    def test_admin_edits_officer_department(self):
        other = Department.objects.create(name="Rawalpindi Waste Management Company")
        self.login(self.admin.email)
        r = self.client.patch(f"{self.url}{self.officer.id}/", {"department": other.id}, format="json")
        self.assertEqual(r.status_code, 200)
        self.officer.refresh_from_db()
        self.assertEqual(self.officer.department, other)

    def test_deactivation_blocks_login_and_ends_existing_session(self):
        officer_client = APIClient()
        officer_client.post(reverse("auth-login"), {"email": self.officer.email, "password": PW}, format="json")
        self.login(self.admin.email)
        self.assertEqual(self.client.post(f"{self.url}{self.officer.id}/deactivate/").status_code, 200)
        self.assertIsNone(officer_client.get(reverse("auth-me")).json()["user"])  # session no longer valid
        self.client = APIClient()
        self.assertEqual(self.login(self.officer.email).status_code, 403)

    def test_reactivation_allows_login_again(self):
        self.officer.is_active = False; self.officer.save()
        self.login(self.admin.email)
        self.client.post(f"{self.url}{self.officer.id}/activate/")
        self.client = APIClient()
        self.assertEqual(self.login(self.officer.email).status_code, 200)

    def test_admin_with_temporary_password_is_blocked_on_server(self):
        self.admin.must_change_password = True; self.admin.save()
        self.login(self.admin.email)
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 403)
        self.assertIn("temporary password", r.json()["detail"])

    def test_officers_cannot_be_deleted(self):
        self.login(self.admin.email)
        self.assertEqual(self.client.delete(f"{self.url}{self.officer.id}/").status_code, 405)
