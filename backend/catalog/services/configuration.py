"""
LAYER 3 — categories, subcategories, service areas and responsibility rules
(FR-31, FR-32, FR-33). System Administrator only (checked in Layer 2).

Rules enforced here (and again by database constraints):
- names unique ignoring letter case (subcategory: unique inside its category);
- a rule may only use ACTIVE categories, areas and departments;
- the same department cannot be added twice to the same category + area;
- each category + area has at most one PRIMARY department.
Nothing is deleted except responsibility rules; other items are deactivated so
that old reports keep their category and area.
"""
from catalog.data import repositories as repo
from catalog.domain import ResponsibilityType
from core.exceptions import NotFoundError, ServiceError
from core.security_log import log_event

EDITABLE = {
    "category": ["name", "description", "is_active"],
    "subcategory": ["name", "description", "is_active", "category"],
    "service_area": ["name", "description", "is_active"],
    "rule": ["category", "service_area", "department", "responsibility", "notes", "is_active"],
}
LABEL = {"category": "category", "subcategory": "subcategory", "service_area": "service area", "rule": "rule",
         "department": "department"}


def list_all(kind: str):
    return repo.all_of(kind)


def get(kind: str, pk):
    obj = repo.find(kind, pk)
    if obj is None:
        raise NotFoundError(f"This {LABEL[kind]} was not found.")
    return obj


def _active(kind: str, pk, field: str):
    obj = repo.find_active(kind, pk)
    if obj is None:
        raise ServiceError(f"Choose an active {LABEL[kind]}.", field=field)
    return obj


def _check_name(kind: str, name: str, exclude_id=None, **scope) -> str:
    name = (name or "").strip()
    if len(name) < 2:
        raise ServiceError("Enter a name.", field="name")
    if repo.name_taken(kind, name, exclude_id, **scope):
        where = " in this category" if kind == "subcategory" else ""
        raise ServiceError(f"A {LABEL[kind]} with this name already exists{where}.", field="name", code="duplicate")
    return name


def _check_rule(data: dict, exclude_id=None) -> None:
    category, area, dept = data["category"], data["service_area"], data["department"]
    if repo.rule_exists(category.pk, area.pk, dept.pk, exclude_id):
        raise ServiceError(f"{dept} is already linked to {category} in {area}.", field="department", code="duplicate")
    if data["responsibility"] == ResponsibilityType.PRIMARY and data.get("is_active", True):
        other = repo.other_active_primary(category.pk, area.pk, exclude_id)
        if other:
            raise ServiceError(f"{other.department} is already the primary department for {category} in {area}. "
                               "Make this department supporting, or change the existing rule first.",
                               field="responsibility", code="primary_exists")


def _resolve_links(kind: str, data: dict) -> dict:
    """Turn ids from the request into active objects (category, area, department)."""
    if kind in ("subcategory", "rule") and "category" in data:
        data["category"] = _active("category", data["category"], "category")
    if kind == "rule":
        if "service_area" in data:
            data["service_area"] = _active("service_area", data["service_area"], "service_area")
        if "department" in data:
            data["department"] = _active("department", data["department"], "department")
    return data


def create(kind: str, *, by=None, **data):
    data = _resolve_links(kind, {k: v for k, v in data.items() if k in EDITABLE[kind]})
    if kind == "rule":
        _check_rule(data)
    else:
        scope = {"category": data["category"]} if kind == "subcategory" else {}
        data["name"] = _check_name(kind, data.get("name"), **scope)
    obj = repo.create(kind, **data)
    log_event(f"{kind}_created", user_id=getattr(by, "pk", None), id=obj.pk)
    return obj


def update(kind: str, pk, *, by=None, **changes):
    obj = get(kind, pk)
    changes = _resolve_links(kind, {k: v for k, v in changes.items() if k in EDITABLE[kind]})
    merged = {f: changes.get(f, getattr(obj, f)) for f in EDITABLE[kind]}
    if kind == "rule":
        _check_rule(merged, exclude_id=obj.pk)
    elif "name" in changes or "category" in changes:
        scope = {"category": merged["category"]} if kind == "subcategory" else {}
        changes["name"] = _check_name(kind, merged["name"], exclude_id=obj.pk, **scope)
    for key, value in changes.items():
        setattr(obj, key, value)
    repo.save(obj, list(changes))
    log_event(f"{kind}_updated", user_id=getattr(by, "pk", None), id=obj.pk)
    return obj


def delete_rule(pk, *, by=None) -> None:
    repo.delete(get("rule", pk))
    log_event("rule_deleted", user_id=getattr(by, "pk", None), id=pk)
