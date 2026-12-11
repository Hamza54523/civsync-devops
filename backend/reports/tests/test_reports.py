"""
WBS 5.3 Citizen Reporting: FR-07, FR-08, FR-09, FR-10, FR-11 and evidence-photo security.
"""
import re
import shutil
import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image

from core.testing import CivSyncTestCase
from reports.models import EvidencePhoto, Report

MEDIA = tempfile.mkdtemp()
INSIDE = {"latitude": "33.600000", "longitude": "73.050000"}   # Rawalpindi
OUTSIDE = {"latitude": "24.860000", "longitude": "67.010000"}  # Karachi


def image_file(name="drain.jpg", fmt="JPEG", size=(200, 150), exif_gps=False):
    buf = BytesIO()
    img = Image.new("RGB", size, (120, 90, 60))
    kwargs = {}
    if exif_gps:
        exif = Image.Exif(); exif[0x8825] = {2: (33.0, 36.0, 0.0)}   # GPSInfo
        kwargs["exif"] = exif.tobytes()
    img.save(buf, format=fmt, **kwargs)
    return SimpleUploadedFile(name, buf.getvalue(), content_type=f"image/{fmt.lower()}")


@override_settings(MEDIA_ROOT=MEDIA)
class ReportTestCase(CivSyncTestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA, ignore_errors=True)
        super().tearDownClass()

    def payload(self, **kw):
        data = {"category": self.drainage.id, "subcategory": self.blocked.id, "service_area": self.area.id,
                "description": "The drain outside house 12 is blocked and water is on the road.",
                "location_note": "Near Committee Chowk", **INSIDE}
        data.update(kw)
        return data

    def submit(self, user=None, **kw):
        return self.as_user(user or self.citizen).post("/api/reports/", self.payload(**kw), format="multipart")


class SubmitReportTests(ReportTestCase):
    """FR-07 submit, FR-08 location, FR-09 unique reference"""

    def test_citizen_submits_report_and_gets_unique_reference(self):
        r = self.submit()
        self.assertEqual(r.status_code, 201)
        ref = r.json()["report"]["reference"]
        self.assertRegex(ref, r"^CS-\d{4}-\d{6}$")
        self.assertIn(ref, r.json()["detail"])
        self.assertEqual(r.json()["report"]["status"], "SUBMITTED")
        second = self.submit().json()["report"]["reference"]
        self.assertNotEqual(ref, second)

    def test_location_is_saved(self):
        self.submit()
        report = Report.objects.get()
        self.assertEqual(str(report.latitude), "33.600000")
        self.assertEqual(report.location_note, "Near Committee Chowk")

    def test_only_citizens_can_submit(self):
        for user in (self.officer, self.admin):
            self.assertEqual(self.submit(user).status_code, 403)

    def test_must_be_logged_in(self):
        self.client.logout()
        from rest_framework.test import APIClient
        self.assertEqual(APIClient().post("/api/reports/", self.payload(), format="multipart").status_code, 403)

    def test_location_outside_service_region_rejected(self):
        r = self.submit(**OUTSIDE)
        self.assertEqual(r.status_code, 400)
        self.assertIn("location", r.json())

    def test_missing_location_rejected(self):
        r = self.as_user(self.citizen).post("/api/reports/", {k: v for k, v in self.payload().items()
                                                              if k != "latitude"}, format="multipart")
        self.assertEqual(r.status_code, 400)
        self.assertIn("latitude", r.json())

    def test_description_too_short_rejected(self):
        r = self.submit(description="blocked")
        self.assertEqual(r.status_code, 400)
        self.assertIn("description", r.json())

    def test_inactive_category_rejected(self):
        self.drainage.is_active = False; self.drainage.save()
        self.assertEqual(self.submit().status_code, 400)

    def test_subcategory_must_belong_to_category(self):
        r = self.submit(category=self.roads.id)
        self.assertEqual(r.status_code, 400)
        self.assertIn("subcategory", r.json())

    def test_status_history_starts_with_submitted(self):
        history = self.submit().json()["report"]["history"]
        self.assertEqual([h["status"] for h in history], ["SUBMITTED"])


class EvidencePhotoTests(ReportTestCase):
    def test_up_to_three_photos_are_saved(self):
        r = self.submit(photos=[image_file(), image_file("b.png", "PNG"), image_file("c.webp", "WEBP")])
        self.assertEqual(r.status_code, 201)
        self.assertEqual(len(r.json()["report"]["photos"]), 3)

    def test_fourth_photo_rejected_and_nothing_saved(self):
        r = self.submit(photos=[image_file() for _ in range(4)])
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Report.objects.count(), 0)

    def test_fake_image_rejected(self):
        fake = SimpleUploadedFile("virus.jpg", b"MZ this is not an image", content_type="image/jpeg")
        r = self.submit(photos=[fake])
        self.assertEqual(r.status_code, 400)
        self.assertIn("photos", r.json())

    def test_gif_rejected(self):
        self.assertEqual(self.submit(photos=[image_file("a.gif", "GIF")]).status_code, 400)

    def test_file_over_5_mb_rejected(self):
        big = SimpleUploadedFile("big.jpg", b"0" * (5 * 1024 * 1024 + 1), content_type="image/jpeg")
        self.assertEqual(self.submit(photos=[big]).status_code, 400)

    def test_gps_metadata_is_removed(self):
        self.submit(photos=[image_file(exif_gps=True)])
        with Image.open(EvidencePhoto.objects.get().image.path) as img:
            self.assertNotIn(0x8825, img.getexif())

    def test_stored_file_name_is_random(self):
        self.submit(photos=[image_file("sara_house_12.jpg")])
        self.assertNotIn("sara", EvidencePhoto.objects.get().image.name)

    def test_owner_can_download_photo_but_other_citizen_and_officer_cannot(self):
        url = self.submit(photos=[image_file()]).json()["report"]["photos"][0]["url"]
        self.assertEqual(self.as_user(self.citizen).get(url).status_code, 200)
        self.assertEqual(self.as_user(self.admin).get(url).status_code, 200)
        self.assertEqual(self.as_user(self.citizen2).get(url).status_code, 404)
        self.assertEqual(self.as_user(self.officer).get(url).status_code, 404)   # until WBS 5.5 assigns tasks

    def test_media_folder_is_not_public(self):
        self.submit(photos=[image_file()])
        path = EvidencePhoto.objects.get().image.name
        self.assertEqual(self.client.get(f"/media/{path}").status_code, 404)


class MyReportsTests(ReportTestCase):
    """FR-10 status and progress, FR-11 previous reports"""

    def test_citizen_sees_only_own_reports_newest_first(self):
        self.submit(description="First report about the blocked drain on Main Road.")
        self.submit(description="Second report about the blocked drain on Main Road.")
        self.submit(self.citizen2)
        data = self.as_user(self.citizen).get("/api/reports/mine/").json()
        self.assertEqual(len(data), 2)
        self.assertGreater(data[0]["id"], data[1]["id"])

    def test_other_citizens_report_is_hidden(self):
        report_id = self.submit(self.citizen2).json()["report"]["id"]
        self.assertEqual(self.as_user(self.citizen).get(f"/api/reports/{report_id}/").status_code, 404)

    def test_detail_shows_status_history(self):
        report_id = self.submit().json()["report"]["id"]
        data = self.as_user(self.citizen).get(f"/api/reports/{report_id}/").json()
        self.assertEqual(data["status_display"], "Submitted")
        self.assertEqual(data["history"][0]["note"], "Report submitted by the citizen.")
