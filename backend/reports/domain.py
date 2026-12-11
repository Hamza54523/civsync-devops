"""Shared names for the reports module. Any layer may import this file."""
from django.db.models import TextChoices


class ReportStatus(TextChoices):
    # Only SUBMITTED is produced so far (WBS 5.3). Routing (5.4), the officer workflow (5.5)
    # and citizen confirmation (5.7) will add their statuses when they are built.
    SUBMITTED = "SUBMITTED", "Submitted"


MAX_PHOTOS = 3
MAX_PHOTO_BYTES = 5 * 1024 * 1024           # 5 MB
ALLOWED_IMAGE_FORMATS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}
DESCRIPTION_MIN, DESCRIPTION_MAX = 15, 2000
