"""
LAYER 4 — Data access: the tables of the accounts module.

User                   one row per person (citizen, officer, administrator)
EmailVerificationCode  one-time codes sent to verify an email address (stored only as a hash)

Database rules enforced by PostgreSQL itself (not only by forms):
- email is unique;
- a Department Officer must have a department; other roles must not.
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.db.models import Q
from django.utils import timezone

from accounts.domain import CodePurpose, Role


class UserManager(BaseUserManager):
    """Creates users with email as the login name. Always stores a password HASH."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("role", Role.CITIZEN)
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        """Used by `manage.py createsuperuser` for the System Administrator."""
        extra_fields.setdefault("role", Role.ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("email_verified", True)
        if extra_fields.get("role") != Role.ADMIN:
            raise ValueError("A superuser must have the ADMIN role.")
        return self._create_user(email, password, **extra_fields)

    def get_by_natural_key(self, username):
        return self.get(**{self.model.USERNAME_FIELD: username.lower()})


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CITIZEN)
    department = models.ForeignKey(
        "catalog.Department", null=True, blank=True, on_delete=models.PROTECT, related_name="officers",
    )
    email_verified = models.BooleanField(default=False)        # set after the one-time code is confirmed
    must_change_password = models.BooleanField(default=False)  # officers with a temporary password

    is_active = models.BooleanField(default=True)  # deactivated instead of deleted
    is_staff = models.BooleanField(default=False)  # access to Django's own admin site
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        db_table = "accounts_user"
        ordering = ["email"]
        constraints = [
            models.CheckConstraint(
                condition=(Q(role=Role.OFFICER, department__isnull=False)
                           | (~Q(role=Role.OFFICER) & Q(department__isnull=True))),
                name="officer_has_department_others_none",
            ),
        ]

    def __str__(self):
        return f"{self.email} ({self.get_role_display()})"

    def save(self, *args, **kwargs):
        self.email = (self.email or "").lower()
        super().save(*args, **kwargs)


class EmailVerificationCode(models.Model):
    """A one-time code. Only its keyed hash is stored, never the code itself."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="verification_codes")
    purpose = models.CharField(max_length=20, choices=CodePurpose.choices, default=CodePurpose.VERIFY_EMAIL)
    code_hash = models.CharField(max_length=128)
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    used_at = models.DateTimeField(null=True, blank=True)   # set when used or replaced by a newer code

    class Meta:
        db_table = "accounts_email_verification_code"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "purpose", "-created_at"])]

    def __str__(self):
        return f"code for {self.user.email} ({self.purpose})"
