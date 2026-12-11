"""
LAYER 3 — information citizens can read (FR-05, FR-06).

FR-05: browse active categories and their subcategories, with short descriptions.
FR-06: for a chosen category (and optionally an area), show the configured primary and
       supporting departments and their service information (helpline, website).
       If nothing is configured, CivSync says so; it never guesses a department.
"""
from catalog.data import repositories as repo
from catalog.domain import ResponsibilityType
from core.exceptions import NotFoundError


def categories():
    return repo.active_categories_with_subcategories()


def service_areas():
    return repo.active_service_areas()


def responsible_departments(category_id, service_area_id=None) -> dict:
    category = repo.find_active("category", category_id)
    if category is None:
        raise NotFoundError("This category was not found.")
    rules = list(repo.active_rules(category_id, service_area_id))
    return {
        "category": category,
        "configured": bool(rules),
        "primary": [r for r in rules if r.responsibility == ResponsibilityType.PRIMARY],
        "supporting": [r for r in rules if r.responsibility == ResponsibilityType.SUPPORTING],
    }
