"""LAYER 2 — request and response formats of the reports API."""
from django.urls import reverse
from rest_framework import serializers

from reports.domain import DESCRIPTION_MAX


class ReportIn(serializers.Serializer):
    """Sent as multipart/form-data so photos can be included (field name: photos, repeated)."""
    category = serializers.IntegerField()
    subcategory = serializers.IntegerField(required=False, allow_null=True)
    service_area = serializers.IntegerField()
    description = serializers.CharField(max_length=DESCRIPTION_MAX)
    latitude = serializers.DecimalField(max_digits=9, decimal_places=6)
    longitude = serializers.DecimalField(max_digits=9, decimal_places=6)
    location_note = serializers.CharField(max_length=200, required=False, allow_blank=True)


class StatusChangeOut(serializers.Serializer):
    status = serializers.CharField()
    status_display = serializers.CharField(source="get_status_display")
    note = serializers.CharField()
    created_at = serializers.DateTimeField()


class ReportListOut(serializers.Serializer):
    id = serializers.IntegerField()
    reference = serializers.CharField()
    category_name = serializers.CharField(source="category.name")
    subcategory_name = serializers.CharField(source="subcategory.name", default=None)
    service_area_name = serializers.CharField(source="service_area.name")
    status = serializers.CharField()
    status_display = serializers.CharField(source="get_status_display")
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()


class ReportDetailOut(ReportListOut):
    description = serializers.CharField()
    latitude = serializers.DecimalField(max_digits=9, decimal_places=6)
    longitude = serializers.DecimalField(max_digits=9, decimal_places=6)
    location_note = serializers.CharField()
    history = StatusChangeOut(many=True)
    photos = serializers.SerializerMethodField()

    def get_photos(self, report):
        # The URL points to a permission-checked API view, never to a public media folder.
        return [{"id": p.id, "url": reverse("report-photo", args=[report.pk, p.pk])} for p in report.photos.all()]
