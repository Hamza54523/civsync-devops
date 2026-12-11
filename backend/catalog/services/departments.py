"""LAYER 3 — departments (FR-29). Departments are deactivated, never deleted (officers and history point to them)."""
from catalog.data import repositories as repo
from core.exceptions import NotFoundError, ServiceError
from core.security_log import log_event

FIELDS = ["name", "short_name", "helpline", "website", "description", "is_active"]


def find_active(department_id):
    """Used by other modules (e.g. accounts) to check an officer's department."""
    return repo.find_active("department", department_id)


def list_active():
    return repo.active_departments()


def list_all():
    return repo.all_of("department")


def get(department_id):
    dept = repo.find("department", department_id)
    if dept is None:
        raise NotFoundError("Department not found.")
    return dept


def _check_name(name: str, exclude_id=None) -> str:
    name = name.strip()
    if len(name) < 2:
        raise ServiceError("Enter the department name.", field="name")
    if repo.name_taken("department", name, exclude_id):
        raise ServiceError("A department with this name already exists.", field="name", code="duplicate")
    return name


def create(*, by=None, **data):
    data["name"] = _check_name(data["name"])
    dept = repo.create("department", **{k: v for k, v in data.items() if k in FIELDS})
    log_event("department_created", user_id=getattr(by, "pk", None), department=dept.pk)
    return dept


def update(department_id, *, by=None, **changes):
    dept = get(department_id)
    if "name" in changes:
        changes["name"] = _check_name(changes["name"], exclude_id=dept.pk)
    if changes.get("is_active") is False and repo.has_active_officers(dept):
        raise ServiceError("This department still has active officers. Move or deactivate them first.",
                           field="is_active", code="in_use")
    fields = [k for k in changes if k in FIELDS]
    for key in fields:
        setattr(dept, key, changes[key])
    repo.save(dept, fields)
    log_event("department_updated", user_id=getattr(by, "pk", None), department=dept.pk)
    return dept
