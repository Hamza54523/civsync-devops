from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIRequestFactory

from .models import Role
from .permissions import IsCitizen, IsOfficer, IsSystemAdmin

User = get_user_model()


class UserModelTests(TestCase):
    def test_new_user_is_citizen_and_password_is_hashed(self):
        user = User.objects.create_user(email="Ali@Example.com", password="Strong#Pass1",
                                        full_name="Ali Khan")
        self.assertEqual(user.role, Role.CITIZEN)
        self.assertEqual(user.email, "ali@example.com")      # stored in lowercase
        self.assertNotEqual(user.password, "Strong#Pass1")   # never stored as plain text
        self.assertTrue(user.check_password("Strong#Pass1"))

    def test_superuser_is_system_admin(self):
        admin = User.objects.create_superuser(email="admin@civsync.test", password="Strong#Pass1",
                                              full_name="Admin")
        self.assertEqual(admin.role, Role.ADMIN)
        self.assertTrue(admin.is_staff)

    def test_email_must_be_unique(self):
        User.objects.create_user(email="a@x.com", password="Strong#Pass1", full_name="A")
        with self.assertRaises(Exception):
            User.objects.create_user(email="a@x.com", password="Strong#Pass1", full_name="B")


class RolePermissionTests(TestCase):
    """Each role class must allow its own role and deny the other two (deny by default)."""

    def setUp(self):
        self.factory = APIRequestFactory()
        self.users = {
            Role.CITIZEN: User.objects.create_user(email="c@x.com", password="Strong#Pass1",
                                                   full_name="C", role=Role.CITIZEN),
            Role.OFFICER: User.objects.create_user(email="o@x.com", password="Strong#Pass1",
                                                   full_name="O", role=Role.OFFICER),
            Role.ADMIN: User.objects.create_user(email="s@x.com", password="Strong#Pass1",
                                                 full_name="S", role=Role.ADMIN),
        }

    def check(self, permission_class, allowed_role):
        for role, user in self.users.items():
            request = self.factory.get("/")
            request.user = user
            self.assertEqual(permission_class().has_permission(request, None), role == allowed_role,
                             f"{permission_class.__name__} wrong for {role}")

    def test_is_citizen(self):
        self.check(IsCitizen, Role.CITIZEN)

    def test_is_officer(self):
        self.check(IsOfficer, Role.OFFICER)

    def test_is_system_admin(self):
        self.check(IsSystemAdmin, Role.ADMIN)

    def test_anonymous_user_is_denied(self):
        from django.contrib.auth.models import AnonymousUser
        request = self.factory.get("/")
        request.user = AnonymousUser()
        for cls in (IsCitizen, IsOfficer, IsSystemAdmin):
            self.assertFalse(cls().has_permission(request, None))
