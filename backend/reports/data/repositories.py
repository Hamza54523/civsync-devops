"""LAYER 4 — every database query of the reports module."""
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import QuerySet

from reports.data.models import EvidencePhoto, Report, ReportStatusChange
from reports.domain import ReportStatus


def _with_links(qs: QuerySet) -> QuerySet:
    return qs.select_related("category", "subcategory", "service_area", "citizen").prefetch_related("photos", "history")


@transaction.atomic   # report, history and photos are saved together, or not at all
def create_report(*, citizen, photos: list[tuple[bytes, str, str]], **fields) -> Report:
    report = Report.objects.create(citizen=citizen, status=ReportStatus.SUBMITTED, **fields)
    report.reference = f"CS-{report.created_at:%Y}-{report.pk:06d}"
    report.save(update_fields=["reference"])
    ReportStatusChange.objects.create(report=report, status=ReportStatus.SUBMITTED, changed_by=citizen,
                                      note="Report submitted by the citizen.")
    for content, extension, content_type in photos:
        photo = EvidencePhoto(report=report, content_type=content_type, size_bytes=len(content))
        photo.image.save(f"photo.{extension}", ContentFile(content), save=False)
        photo.save()
    return report


def reports_of(citizen) -> QuerySet[Report]:
    return _with_links(Report.objects.filter(citizen=citizen))


def find_report(report_id) -> Report | None:
    return _with_links(Report.objects.filter(pk=report_id)).first()


def find_photo(report_id, photo_id) -> EvidencePhoto | None:
    return EvidencePhoto.objects.filter(pk=photo_id, report_id=report_id).select_related("report").first()
