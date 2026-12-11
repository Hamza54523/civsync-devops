"""
LAYER 3 — UC "Submit Report" (FR-07, FR-08, FR-09) and "View My Reports" (FR-10, FR-11).

Business rules:
- only an ACTIVE category, subcategory (of that category) and service area can be chosen;
- the description must be 15–2000 characters;
- the map location must be inside the demo map area (settings.REPORT_MAP_BOUNDS);
- 0–3 evidence photos, each a real JPEG/PNG/WebP image of at most 5 MB;
- the report is saved with a unique reference (CS-YYYY-NNNNNN) and status Submitted;
- a citizen can only ever see their OWN reports.
Routing to departments is WBS 5.4 and is not done here.
"""
from decimal import Decimal

from django.conf import settings

from accounts.domain import Role
from catalog.services import configuration
from core.exceptions import NotFoundError, ServiceError
from core.security_log import log_event
from reports.data import repositories as repo
from reports.domain import DESCRIPTION_MAX, DESCRIPTION_MIN
from reports.services.evidence import clean_photos


def _check_location(latitude: Decimal, longitude: Decimal) -> None:
    b = settings.REPORT_MAP_BOUNDS
    if not (b["south"] <= float(latitude) <= b["north"] and b["west"] <= float(longitude) <= b["east"]):
        raise ServiceError("The location must be inside the CivSync service region (Rawalpindi demo area). "
                           "Move the pin onto the map area.", field="location", code="out_of_area")


def _active(kind, pk, field, message):
    try:
        obj = configuration.get(kind, pk)
    except NotFoundError:
        obj = None
    if obj is None or not obj.is_active:
        raise ServiceError(message, field=field)
    return obj


def submit_report(citizen, *, category: int, service_area: int, description: str, latitude: Decimal,
                  longitude: Decimal, subcategory: int | None = None, location_note: str = "", photos=None):
    category_obj = _active("category", category, "category", "Choose an available category.")
    sub_obj = None
    if subcategory:
        sub_obj = _active("subcategory", subcategory, "subcategory", "Choose an available subcategory.")
        if sub_obj.category_id != category_obj.pk:
            raise ServiceError("This subcategory does not belong to the chosen category.", field="subcategory")
    area_obj = _active("service_area", service_area, "service_area", "Choose an available service area.")

    description = description.strip()
    if not DESCRIPTION_MIN <= len(description) <= DESCRIPTION_MAX:
        raise ServiceError(f"Describe the problem in {DESCRIPTION_MIN}–{DESCRIPTION_MAX} characters.",
                           field="description")
    _check_location(latitude, longitude)
    cleaned_photos = clean_photos(photos)

    report = repo.create_report(citizen=citizen, category=category_obj, subcategory=sub_obj, service_area=area_obj,
                                description=description, latitude=latitude, longitude=longitude,
                                location_note=location_note.strip(), photos=cleaned_photos)
    log_event("report_submitted", user_id=citizen.pk, report=report.reference, photos=len(cleaned_photos))
    return report


def my_reports(citizen):
    return repo.reports_of(citizen)


def can_view(user, report) -> bool:
    """Owner citizen or System Administrator. (Officers get access through their tasks in WBS 5.5.)"""
    return report.citizen_id == user.pk or user.role == Role.ADMIN


def get_report_for(user, report_id):
    report = repo.find_report(report_id)
    # 404 (not 403) for other people's reports, so their existence is not revealed.
    if report is None or not can_view(user, report):
        raise NotFoundError("Report not found.")
    return report


def get_photo_for(user, report_id, photo_id):
    photo = repo.find_photo(report_id, photo_id)
    if photo is None or not can_view(user, photo.report):
        raise NotFoundError("Photo not found.")
    return photo
