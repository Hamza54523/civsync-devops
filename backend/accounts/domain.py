"""
Shared names for the accounts module. Any layer may import this file.
(It holds no logic and touches no database.)
"""
from django.db.models import TextChoices


class Role(TextChoices):
    CITIZEN = "CITIZEN", "Citizen"
    OFFICER = "OFFICER", "Department Officer"
    ADMIN = "ADMIN", "System Administrator"


class CodePurpose(TextChoices):
    VERIFY_EMAIL = "VERIFY_EMAIL", "Verify email address"
