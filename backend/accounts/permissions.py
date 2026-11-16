"""
Role-based permission classes (NFR-01).

Every API view will use one of these. The backend decides access;
hiding buttons in React is only a convenience.
"""
from rest_framework.permissions import BasePermission

from .models import Role


class HasRole(BasePermission):
    """
    Allow access only to logged-in users whose role is in `allowed_roles`.

    A user who still has a temporary password (must_change_password) is refused
    until they change it, so every role-protected endpoint enforces UC-05 on the
    server. Change password and log out use IsAuthenticated and stay available.
    """

    allowed_roles: tuple[str, ...] = ()
    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.role in self.allowed_roles):
            return False
        if user.must_change_password:
            self.message = "You must change your temporary password before continuing."
            return False
        return True


class IsCitizen(HasRole):
    allowed_roles = (Role.CITIZEN,)


class IsOfficer(HasRole):
    allowed_roles = (Role.OFFICER,)


class IsSystemAdmin(HasRole):
    allowed_roles = (Role.ADMIN,)
