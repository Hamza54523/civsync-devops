"""LAYER 4 — every database query of the configuration module."""
from django.db.models import Prefetch, QuerySet

from catalog.data.models import Category, Department, ResponsibilityRule, ServiceArea, Subcategory
from catalog.domain import ResponsibilityType

MODELS = {"department": Department, "category": Category, "subcategory": Subcategory,
          "service_area": ServiceArea, "rule": ResponsibilityRule}


# ---- generic helpers (used by the admin CRUD services) ----------------------
def all_of(kind: str) -> QuerySet:
    qs = MODELS[kind].objects.all()
    if kind == "subcategory":
        qs = qs.select_related("category")
    if kind == "rule":
        qs = qs.select_related("category", "service_area", "department")
    return qs


def find(kind: str, pk) -> object | None:
    return all_of(kind).filter(pk=pk).first()


def find_active(kind: str, pk) -> object | None:
    return all_of(kind).filter(pk=pk, is_active=True).first()


def name_taken(kind: str, name: str, exclude_id=None, **scope) -> bool:
    qs = MODELS[kind].objects.filter(name__iexact=name.strip(), **scope)
    if exclude_id:
        qs = qs.exclude(pk=exclude_id)
    return qs.exists()


def create(kind: str, **fields):
    return MODELS[kind].objects.create(**fields)


def save(obj, fields: list[str]):
    obj.save(update_fields=fields)
    return obj


def delete(obj) -> None:
    obj.delete()


# ---- citizen-facing reads ------------------------------------------------------
def active_categories_with_subcategories() -> QuerySet[Category]:
    return Category.objects.filter(is_active=True).prefetch_related(
        Prefetch("subcategories", queryset=Subcategory.objects.filter(is_active=True).order_by("name")))


def active_service_areas() -> QuerySet[ServiceArea]:
    return ServiceArea.objects.filter(is_active=True)


def active_departments() -> QuerySet[Department]:
    return Department.objects.filter(is_active=True)


def active_rules(category_id, service_area_id=None) -> QuerySet[ResponsibilityRule]:
    qs = ResponsibilityRule.objects.filter(category_id=category_id, is_active=True, department__is_active=True,
                                           service_area__is_active=True)
    if service_area_id:
        qs = qs.filter(service_area_id=service_area_id)
    return qs.select_related("department", "service_area")


def other_active_primary(category_id, service_area_id, exclude_id=None) -> ResponsibilityRule | None:
    qs = ResponsibilityRule.objects.filter(category_id=category_id, service_area_id=service_area_id,
                                           responsibility=ResponsibilityType.PRIMARY, is_active=True)
    if exclude_id:
        qs = qs.exclude(pk=exclude_id)
    return qs.select_related("department").first()


def rule_exists(category_id, service_area_id, department_id, exclude_id=None) -> bool:
    qs = ResponsibilityRule.objects.filter(category_id=category_id, service_area_id=service_area_id,
                                           department_id=department_id)
    if exclude_id:
        qs = qs.exclude(pk=exclude_id)
    return qs.exists()


def has_active_officers(department: Department) -> bool:
    return department.officers.filter(is_active=True).exists()
