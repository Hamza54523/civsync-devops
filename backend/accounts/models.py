"""
CivSync user model.

Why a custom user model now: Django only lets you swap the user model
before the first migration. Doing it in the base project avoids a painful
database reset later.

Design decisions (see NFR-01, flat Core RBAC):
- Users log in with their email address (FR-01), not a username.
- Each user has exactly ONE role: Citizen, Department Officer or
  System Administrator.
- Linking an officer to a Department is added in the next module, once
  the Department model exists.
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class Role(models.TextChoices):
    CITIZEN = "CITIZEN", "Citizen"
    OFFICER = "OFFICER", "Department Officer"
    ADMIN = "ADMIN", "System Administrator"


class UserManager(BaseUserManager):
    """Creates users with email as the login identifier."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)  # stores a hash, never the plain password
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        """Public registration path: always a Citizen (FR-04)."""
        extra_fields.setdefault("role", Role.CITIZEN)
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        """Used by `manage.py createsuperuser` to create the System Administrator."""
        extra_fields.setdefault("role", Role.ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if extra_fields.get("role") != Role.ADMIN:
            raise ValueError("A superuser must have the ADMIN role.")
        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CITIZEN)

    is_active = models.BooleanField(default=True)  # admin can deactivate instead of deleting
    is_staff = models.BooleanField(default=False)  # access to Django's built-in admin site
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        ordering = ["email"]

    def __str__(self):
        return f"{self.email} ({self.get_role_display()})"

    @property
    def is_citizen(self) -> bool:
        return self.role == Role.CITIZEN

    @property
    def is_officer(self) -> bool:
        return self.role == Role.OFFICER

    @property
    def is_system_admin(self) -> bool:
        return self.role == Role.ADMIN
