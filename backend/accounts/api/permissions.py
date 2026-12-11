"""
LAYER 2 — role-based access control (FR-03, NFR-01).

Every protected endpoint uses one of these classes. The SERVER decides access;
hiding buttons in React is only a convenience.
"""
from rest_framework.permissions import BasePermission

from accounts.domain import Role


class HasRole(BasePermission):
    """
    Allow only logged-in users whose role is in `allowed_roles`.
    A user who still has a temporary password is refused until they change it (UC-04),
    so this rule is enforced on the server, not only by the React redirect.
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


class IsAnyRole(HasRole):
    """Any logged-in user (Citizen, Officer or Administrator) without a temporary password."""
    allowed_roles = (Role.CITIZEN, Role.OFFICER, Role.ADMIN)
