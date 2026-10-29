"""
Role-based permission classes (NFR-01).

Every API view will use one of these. The backend decides access;
hiding buttons in React is only a convenience.
"""
from rest_framework.permissions import BasePermission

from .models import Role


class HasRole(BasePermission):
    """Allow access only to logged-in users whose role is in `allowed_roles`."""

    allowed_roles: tuple[str, ...] = ()

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role in self.allowed_roles)


class IsCitizen(HasRole):
    allowed_roles = (Role.CITIZEN,)


class IsOfficer(HasRole):
    allowed_roles = (Role.OFFICER,)


class IsSystemAdmin(HasRole):
    allowed_roles = (Role.ADMIN,)
