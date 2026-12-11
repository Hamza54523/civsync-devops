"""Model and permission-class tests (from the base project, updated for departments)."""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.db import IntegrityError, transaction
from django.test import TestCase
from rest_framework.test import APIRequestFactory

from accounts.api.permissions import IsCitizen, IsOfficer, IsSystemAdmin
from accounts.domain import Role
from catalog.models import Department

User = get_user_model()
PW = "Strong#Pass1"


class UserModelTests(TestCase):
    def test_new_user_is_citizen_and_password_is_hashed(self):
        user = User.objects.create_user(email="Ali@Example.com", password=PW, full_name="Ali Khan")
        self.assertEqual(user.role, Role.CITIZEN)
        self.assertEqual(user.email, "ali@example.com")
        self.assertNotEqual(user.password, PW)
        self.assertTrue(user.check_password(PW))

    def test_superuser_is_system_admin(self):
        admin = User.objects.create_superuser(email="admin@civsync.test", password=PW, full_name="Admin")
        self.assertEqual(admin.role, Role.ADMIN)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.email_verified)   # created by the developer on the command line

    def test_new_citizen_starts_unverified(self):
        self.assertFalse(User.objects.create_user(email="n@x.com", password=PW, full_name="New").email_verified)

    def test_email_must_be_unique(self):
        User.objects.create_user(email="a@x.com", password=PW, full_name="A")
        with self.assertRaises(IntegrityError):
            User.objects.create_user(email="A@X.com", password=PW, full_name="B")


class DepartmentConstraintTests(TestCase):
    """Database rule: an officer must have a department; other roles must not."""

    def setUp(self):
        self.dept = Department.objects.create(name="WASA Rawalpindi")

    def test_officer_without_department_is_rejected_by_database(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(email="o@x.com", password=PW, full_name="O", role=Role.OFFICER)

    def test_citizen_with_department_is_rejected_by_database(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(email="c@x.com", password=PW, full_name="C", department=self.dept)

    def test_officer_with_department_is_accepted(self):
        user = User.objects.create_user(email="o@x.com", password=PW, full_name="O", role=Role.OFFICER, department=self.dept)
        self.assertEqual(user.department, self.dept)


class RolePermissionTests(TestCase):
    """Each role class allows its own role and denies the others (deny by default)."""

    def setUp(self):
        dept = Department.objects.create(name="RWMC")
        self.factory = APIRequestFactory()
        self.users = {
            Role.CITIZEN: User.objects.create_user(email="c@x.com", password=PW, full_name="C"),
            Role.OFFICER: User.objects.create_user(email="o@x.com", password=PW, full_name="O", role=Role.OFFICER, department=dept),
            Role.ADMIN: User.objects.create_user(email="s@x.com", password=PW, full_name="S", role=Role.ADMIN),
        }

    def check(self, permission_class, allowed_role):
        for role, user in self.users.items():
            request = self.factory.get("/"); request.user = user
            self.assertEqual(permission_class().has_permission(request, None), role == allowed_role,
                             f"{permission_class.__name__} wrong for {role}")

    def test_is_citizen(self):
        self.check(IsCitizen, Role.CITIZEN)

    def test_is_officer(self):
        self.check(IsOfficer, Role.OFFICER)

    def test_is_system_admin(self):
        self.check(IsSystemAdmin, Role.ADMIN)

    def test_temporary_password_blocks_role_access_until_changed(self):
        officer = self.users[Role.OFFICER]
        officer.must_change_password = True
        request = self.factory.get("/"); request.user = officer
        self.assertFalse(IsOfficer().has_permission(request, None))
        officer.must_change_password = False
        self.assertTrue(IsOfficer().has_permission(request, None))

    def test_anonymous_user_is_denied(self):
        request = self.factory.get("/"); request.user = AnonymousUser()
        for cls in (IsCitizen, IsOfficer, IsSystemAdmin):
            self.assertFalse(cls().has_permission(request, None))
