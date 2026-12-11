"""
LAYER 4 — Data access: the configuration tables (WBS 5.2).

Department          a government department that resolves problems (FR-29)
Category            a type of civic problem, e.g. "Drainage and sewerage" (FR-05, FR-31)
Subcategory         a more specific type inside a category, e.g. "Blocked drain" (FR-05, FR-31)
ServiceArea         an administrative area, e.g. "Rawalpindi Cantonment" (FR-32)
ResponsibilityRule  "for category C in area A, department D is PRIMARY / SUPPORTING" (FR-33)

The responsibility rules are what CivSync later uses to route a report (FR-14, WBS 5.4).
They solve problem gap 1 (departmental responsibility uncertainty): responsibility is
CONFIGURED by the administrator, never guessed by AI.

Database rules enforced by PostgreSQL:
- department, category and area names are unique ignoring letter case;
- a subcategory name is unique inside its category;
- the same department cannot appear twice for the same category + area;
- each category + area has at most ONE active primary department.
"""
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower

from catalog.domain import ResponsibilityType


class Department(models.Model):
    name = models.CharField(max_length=120)
    short_name = models.CharField(max_length=20, blank=True)
    helpline = models.CharField(max_length=30, blank=True)   # official public number, only if verified
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "catalog_department"
        ordering = ["name"]
        constraints = [models.UniqueConstraint(Lower("name"), name="unique_department_name_ci")]

    def __str__(self):
        return self.short_name or self.name


class Category(models.Model):
    name = models.CharField(max_length=80)
    description = models.TextField(blank=True)   # short text shown to citizens (FR-05)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "catalog_category"
        ordering = ["name"]
        verbose_name_plural = "categories"
        constraints = [models.UniqueConstraint(Lower("name"), name="unique_category_name_ci")]

    def __str__(self):
        return self.name


class Subcategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="subcategories")
    name = models.CharField(max_length=80)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "catalog_subcategory"
        ordering = ["category__name", "name"]
        verbose_name_plural = "subcategories"
        constraints = [
            models.UniqueConstraint("category", Lower("name"), name="unique_subcategory_name_per_category_ci"),
        ]

    def __str__(self):
        return f"{self.category.name} / {self.name}"


class ServiceArea(models.Model):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "catalog_service_area"
        ordering = ["name"]
        constraints = [models.UniqueConstraint(Lower("name"), name="unique_service_area_name_ci")]

    def __str__(self):
        return self.name


class ResponsibilityRule(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="rules")
    service_area = models.ForeignKey(ServiceArea, on_delete=models.PROTECT, related_name="rules")
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="rules")
    responsibility = models.CharField(max_length=10, choices=ResponsibilityType.choices)
    notes = models.CharField(max_length=200, blank=True)   # e.g. which part of the work this department does
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "catalog_responsibility_rule"
        ordering = ["category__name", "service_area__name", "responsibility", "department__name"]
        constraints = [
            models.UniqueConstraint(fields=["category", "service_area", "department"],
                                    name="unique_department_per_category_area"),
            models.UniqueConstraint(fields=["category", "service_area"],
                                    condition=Q(responsibility=ResponsibilityType.PRIMARY, is_active=True),
                                    name="one_active_primary_per_category_area"),
        ]

    def __str__(self):
        return f"{self.category} @ {self.service_area}: {self.department} ({self.responsibility})"
