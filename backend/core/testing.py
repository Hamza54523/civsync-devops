"""Helpers shared by the test files of all modules (not used by the running application)."""
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.domain import Role
from catalog.models import Category, Department, ResponsibilityRule, ServiceArea, Subcategory

PW = "Strong#Pass1"
User = get_user_model()


class CivSyncTestCase(TestCase):
    """Creates one verified user per role and a small configuration."""

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.wasa = Department.objects.create(name="Water and Sanitation Agency", short_name="WASA", helpline="1334")
        self.rwmc = Department.objects.create(name="Rawalpindi Waste Management Company", short_name="RWMC")
        self.drainage = Category.objects.create(name="Drainage and sewerage", description="Blocked drains")
        self.blocked = Subcategory.objects.create(category=self.drainage, name="Blocked drain")
        self.roads = Category.objects.create(name="Road damage")
        self.area = ServiceArea.objects.create(name="MCR area")
        self.area2 = ServiceArea.objects.create(name="Rawalpindi Cantonment")
        ok = {"password": PW, "email_verified": True}
        self.citizen = User.objects.create_user(email="citizen@x.com", full_name="Sara Ahmed", **ok)
        self.citizen2 = User.objects.create_user(email="citizen2@x.com", full_name="Ali Raza", **ok)
        self.officer = User.objects.create_user(email="officer@x.com", full_name="Bilal Officer", role=Role.OFFICER,
                                                department=self.wasa, **ok)
        self.admin = User.objects.create_user(email="admin@x.com", full_name="Admin User", role=Role.ADMIN, **ok)

    def rule(self, dept, kind="PRIMARY", category=None, area=None):
        return ResponsibilityRule.objects.create(category=category or self.drainage, service_area=area or self.area,
                                                 department=dept, responsibility=kind)

    def as_user(self, user):
        self.client = APIClient()
        self.client.force_authenticate(user)
        return self.client
