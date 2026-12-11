"""Shared names for the configuration module. Any layer may import this file."""
from django.db.models import TextChoices


class ResponsibilityType(TextChoices):
    PRIMARY = "PRIMARY", "Primary (leads the work)"
    SUPPORTING = "SUPPORTING", "Supporting (helps with part of the work)"
