"""
LAYER 4 — Data access: tables of the citizen reporting module (WBS 5.3).

Report              one citizen's report of a problem (FR-07, FR-08, FR-09)
ReportStatusChange  the history of a report's status, shown to the citizen (FR-10)
EvidencePhoto       up to 3 photos attached to a report (stored privately, see reports/api/views.py)

A Report is NOT an incident and NOT a departmental task. Later modules (5.4 routing,
5.6 related reports) link reports to incidents; a report always stays a separate record.
"""
import uuid
from pathlib import Path

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from reports.domain import ReportStatus


class Report(models.Model):
    reference = models.CharField(max_length=20, unique=True, null=True, blank=True)   # e.g. CS-2026-000123 (FR-09)
    citizen = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reports")
    category = models.ForeignKey("catalog.Category", on_delete=models.PROTECT, related_name="reports")
    subcategory = models.ForeignKey("catalog.Subcategory", null=True, blank=True, on_delete=models.PROTECT,
                                    related_name="reports")
    service_area = models.ForeignKey("catalog.ServiceArea", on_delete=models.PROTECT, related_name="reports")
    description = models.TextField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    location_note = models.CharField(max_length=200, blank=True)   # landmark, e.g. "near Committee Chowk"
    status = models.CharField(max_length=20, choices=ReportStatus.choices, default=ReportStatus.SUBMITTED)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_report"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["citizen", "-created_at"]), models.Index(fields=["status"])]
        constraints = [
            models.CheckConstraint(condition=Q(latitude__gte=-90, latitude__lte=90)
                                   & Q(longitude__gte=-180, longitude__lte=180), name="report_valid_coordinates"),
        ]

    def __str__(self):
        return self.reference or f"Report #{self.pk}"


class ReportStatusChange(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="history")
    status = models.CharField(max_length=20, choices=ReportStatus.choices)
    note = models.CharField(max_length=300, blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                   related_name="+")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "reports_status_change"
        ordering = ["created_at", "id"]


def evidence_path(instance, filename):
    """Random file names: a stored file name never reveals the citizen or the original name."""
    return f"evidence/{timezone.now():%Y/%m}/{uuid.uuid4().hex}{Path(filename).suffix.lower()}"


class EvidencePhoto(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="photos")
    image = models.FileField(upload_to=evidence_path)
    content_type = models.CharField(max_length=30)
    size_bytes = models.PositiveIntegerField()
    uploaded_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "reports_evidence_photo"
        ordering = ["id"]
