"""
LAYER 3 — UC-05 Manage Officer Accounts (FR-30). System Administrator only (checked in Layer 2).

Business rules:
- an officer always belongs to exactly one ACTIVE department;
- the administrator sets a temporary password; the officer must change it at first login;
- officers are deactivated, never deleted (their history must stay linked to them).
"""
from accounts.data import repositories as repo
from accounts.domain import Role
from accounts.services.validation import check_password_strength, clean_email, clean_phone
from catalog.services import departments
from core.exceptions import NotFoundError, ServiceError
from core.security_log import log_event


def list_officers():
    return repo.officers()


def get_officer(officer_id: int):
    officer = repo.find_officer(officer_id)
    if officer is None:
        raise NotFoundError("Officer not found.")
    return officer


def _department(department_id):
    department = departments.find_active(department_id)
    if department is None:
        raise ServiceError("Choose an active department.", field="department")
    return department


def create_officer(*, email: str, full_name: str, department: int, temporary_password: str = "",
                   phone: str = "", by=None):
    email = clean_email(email)
    phone = clean_phone(phone) if phone else ""
    dept = _department(department)
    if not temporary_password:
        raise ServiceError("A temporary password is required.", field="temporary_password")
    check_password_strength(temporary_password, email=email, full_name=full_name, field="temporary_password")
    officer = repo.create_user(email=email, full_name=full_name.strip(), phone=phone, department=dept,
                               password=temporary_password, role=Role.OFFICER,
                               must_change_password=True, email_verified=True)   # address given by the admin
    log_event("officer_created", email=email, user_id=officer.pk, by=getattr(by, "pk", "-"))
    return officer


def update_officer(officer_id: int, *, by=None, **changes):
    officer = get_officer(officer_id)
    if "email" in changes:
        officer.email = clean_email(changes["email"], exclude_user_id=officer.pk)
    if "full_name" in changes:
        officer.full_name = changes["full_name"].strip()
    if "phone" in changes:
        officer.phone = clean_phone(changes["phone"]) if changes["phone"] else ""
    if "department" in changes:
        officer.department = _department(changes["department"])
    repo.save_user(officer, ["email", "full_name", "phone", "department"])
    log_event("officer_updated", email=officer.email, user_id=officer.pk, by=getattr(by, "pk", "-"))
    return officer


def set_active(officer_id: int, active: bool, *, by=None):
    officer = get_officer(officer_id)
    officer.is_active = active
    repo.save_user(officer, ["is_active"])   # an inactive user's existing sessions stop working at once
    log_event("officer_activated" if active else "officer_deactivated", email=officer.email,
              user_id=officer.pk, by=getattr(by, "pk", "-"))
    return officer
