"""
WBS 5.2 Configuration: FR-05, FR-06, FR-29, FR-31, FR-32, FR-33.
"""
from django.db import IntegrityError, transaction

from catalog.models import ResponsibilityRule
from core.testing import CivSyncTestCase


class AdminOnlyTests(CivSyncTestCase):
    """Only the System Administrator can change configuration (FR-03, NFR-01)."""

    urls = ["/api/admin/departments/", "/api/admin/categories/", "/api/admin/subcategories/",
            "/api/admin/service-areas/", "/api/admin/rules/"]

    def test_citizen_and_officer_cannot_read_or_change_configuration(self):
        for user in (self.citizen, self.officer):
            client = self.as_user(user)
            for url in self.urls:
                self.assertEqual(client.get(url).status_code, 403, url)
                self.assertEqual(client.post(url, {"name": "X"}, format="json").status_code, 403, url)

    def test_admin_can_list_everything(self):
        client = self.as_user(self.admin)
        for url in self.urls:
            self.assertEqual(client.get(url).status_code, 200, url)


class DepartmentTests(CivSyncTestCase):
    """FR-29"""

    def test_create_department(self):
        r = self.as_user(self.admin).post("/api/admin/departments/", {"name": "Municipal Corporation Rawalpindi",
                                          "short_name": "MCR"}, format="json")
        self.assertEqual(r.status_code, 201)

    def test_duplicate_name_rejected_ignoring_case(self):
        r = self.as_user(self.admin).post("/api/admin/departments/", {"name": "WATER and sanitation agency"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("name", r.json())

    def test_invalid_helpline_rejected(self):
        r = self.as_user(self.admin).post("/api/admin/departments/", {"name": "New Dept", "helpline": "call me"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_department_with_active_officers_cannot_be_deactivated(self):
        r = self.as_user(self.admin).patch(f"/api/admin/departments/{self.wasa.id}/", {"is_active": False}, format="json")
        self.assertEqual(r.status_code, 400)
        r = self.as_user(self.admin).patch(f"/api/admin/departments/{self.rwmc.id}/", {"is_active": False}, format="json")
        self.assertEqual(r.status_code, 200)

    def test_departments_cannot_be_deleted(self):
        self.assertEqual(self.as_user(self.admin).delete(f"/api/admin/departments/{self.rwmc.id}/").status_code, 405)


class CategoryAndAreaTests(CivSyncTestCase):
    """FR-31, FR-32"""

    def test_create_category_and_subcategory(self):
        client = self.as_user(self.admin)
        r = client.post("/api/admin/categories/", {"name": "Streetlights", "description": "Lights not working"}, format="json")
        self.assertEqual(r.status_code, 201)
        r = client.post("/api/admin/subcategories/", {"name": "Light off", "category": r.json()["id"]}, format="json")
        self.assertEqual(r.status_code, 201)

    def test_same_subcategory_name_allowed_in_different_categories_only(self):
        client = self.as_user(self.admin)
        self.assertEqual(client.post("/api/admin/subcategories/", {"name": "blocked DRAIN", "category": self.drainage.id},
                                     format="json").status_code, 400)
        self.assertEqual(client.post("/api/admin/subcategories/", {"name": "Blocked drain", "category": self.roads.id},
                                     format="json").status_code, 201)

    def test_create_and_deactivate_service_area(self):
        client = self.as_user(self.admin)
        r = client.post("/api/admin/service-areas/", {"name": "Chaklala Cantonment"}, format="json")
        self.assertEqual(r.status_code, 201)
        r = client.patch(f"/api/admin/service-areas/{r.json()['id']}/", {"is_active": False}, format="json")
        self.assertFalse(r.json()["is_active"])

    def test_duplicate_area_name_rejected(self):
        r = self.as_user(self.admin).post("/api/admin/service-areas/", {"name": "mcr AREA"}, format="json")
        self.assertEqual(r.status_code, 400)


class ResponsibilityRuleTests(CivSyncTestCase):
    """FR-33 — this is what solves problem gap 1 (responsibility uncertainty)."""

    def post_rule(self, dept, kind="PRIMARY", **kw):
        data = {"category": self.drainage.id, "service_area": self.area.id, "department": dept.id,
                "responsibility": kind, **kw}
        return self.as_user(self.admin).post("/api/admin/rules/", data, format="json")

    def test_primary_plus_supporting_department(self):
        self.assertEqual(self.post_rule(self.wasa).status_code, 201)
        self.assertEqual(self.post_rule(self.rwmc, "SUPPORTING").status_code, 201)

    def test_second_primary_department_rejected(self):
        self.post_rule(self.wasa)
        r = self.post_rule(self.rwmc)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["code"], "primary_exists")

    def test_same_department_twice_rejected(self):
        self.post_rule(self.wasa)
        self.assertEqual(self.post_rule(self.wasa, "SUPPORTING").status_code, 400)

    def test_inactive_department_cannot_be_used(self):
        self.rwmc.is_active = False; self.rwmc.save()
        r = self.post_rule(self.rwmc)
        self.assertEqual(r.status_code, 400)
        self.assertIn("department", r.json())

    def test_database_also_blocks_two_primaries(self):
        self.rule(self.wasa)
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.rule(self.rwmc)

    def test_rule_can_be_deleted(self):
        rule = self.rule(self.wasa)
        self.assertEqual(self.as_user(self.admin).delete(f"/api/admin/rules/{rule.id}/").status_code, 204)
        self.assertFalse(ResponsibilityRule.objects.exists())


class CitizenInformationTests(CivSyncTestCase):
    """FR-05 browse categories, FR-06 see responsible departments."""

    def test_citizen_sees_only_active_categories_with_subcategories(self):
        self.roads.is_active = False; self.roads.save()
        data = self.as_user(self.citizen).get("/api/catalog/categories/").json()
        self.assertEqual([c["name"] for c in data], ["Drainage and sewerage"])
        self.assertEqual(data[0]["subcategories"][0]["name"], "Blocked drain")
        self.assertEqual(data[0]["description"], "Blocked drains")

    def test_citizen_sees_primary_and_supporting_departments(self):
        self.rule(self.wasa); self.rule(self.rwmc, "SUPPORTING")
        data = self.as_user(self.citizen).get(f"/api/catalog/categories/{self.drainage.id}/departments/"
                                              f"?area={self.area.id}").json()
        self.assertTrue(data["configured"])
        self.assertEqual(data["primary"][0]["department"]["short_name"], "WASA")
        self.assertEqual(data["primary"][0]["department"]["helpline"], "1334")
        self.assertEqual(data["supporting"][0]["department"]["short_name"], "RWMC")

    def test_nothing_configured_is_reported_honestly(self):
        data = self.as_user(self.citizen).get(f"/api/catalog/categories/{self.roads.id}/departments/").json()
        self.assertFalse(data["configured"])
        self.assertEqual(data["primary"], [])

    def test_other_area_rules_are_not_mixed_in(self):
        self.rule(self.wasa)
        data = self.as_user(self.citizen).get(f"/api/catalog/categories/{self.drainage.id}/departments/"
                                              f"?area={self.area2.id}").json()
        self.assertFalse(data["configured"])
