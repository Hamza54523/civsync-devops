"""
CivSync user model.

Design decisions (NFR-01, flat Core RBAC):
- Users log in with their email address (FR-01), not a username.
- Each user has exactly ONE role: Citizen, Department Officer or System Administrator.
- A Department Officer belongs to exactly one Department; other roles belong to none.
  This rule is enforced by a database constraint, not only by forms.
- Officers created by the administrator get a temporary password and must change it
  at first login (must_change_password).
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.db.models import Q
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
        """Public registration path: always a Citizen unless a role is given in code."""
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

    def get_by_natural_key(self, username):
        # Log-in is case-insensitive: emails are stored in lowercase.
        return self.get(**{self.model.USERNAME_FIELD: username.lower()})


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CITIZEN)
    department = models.ForeignKey(
        "catalog.Department", null=True, blank=True, on_delete=models.PROTECT, related_name="officers",
    )
    must_change_password = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)  # admin deactivates instead of deleting
    is_staff = models.BooleanField(default=False)  # access to Django's built-in admin site
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        ordering = ["email"]
        constraints = [
            # Officers must have a department; citizens and admins must not.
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

    @property
    def is_citizen(self) -> bool:
        return self.role == Role.CITIZEN

    @property
    def is_officer(self) -> bool:
        return self.role == Role.OFFICER

    @property
    def is_system_admin(self) -> bool:
        return self.role == Role.ADMIN
