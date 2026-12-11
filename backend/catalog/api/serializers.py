"""LAYER 2 — request and response formats of the configuration API."""
from rest_framework import serializers

from catalog.domain import ResponsibilityType


# ---- output ------------------------------------------------------------------
class DepartmentOut(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    short_name = serializers.CharField()
    helpline = serializers.CharField()
    website = serializers.CharField()
    description = serializers.CharField()
    is_active = serializers.BooleanField()


class SubcategoryOut(serializers.Serializer):
    id = serializers.IntegerField()
    category = serializers.IntegerField(source="category_id")
    category_name = serializers.CharField(source="category.name")
    name = serializers.CharField()
    description = serializers.CharField()
    is_active = serializers.BooleanField()


class CategoryOut(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    description = serializers.CharField()
    is_active = serializers.BooleanField()


class CategoryWithSubsOut(CategoryOut):
    subcategories = serializers.SerializerMethodField()

    def get_subcategories(self, obj):
        return [{"id": s.id, "name": s.name, "description": s.description} for s in obj.subcategories.all()]


class ServiceAreaOut(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    description = serializers.CharField()
    is_active = serializers.BooleanField()


class RuleOut(serializers.Serializer):
    id = serializers.IntegerField()
    category = serializers.IntegerField(source="category_id")
    category_name = serializers.CharField(source="category.name")
    service_area = serializers.IntegerField(source="service_area_id")
    service_area_name = serializers.CharField(source="service_area.name")
    department = serializers.IntegerField(source="department_id")
    department_name = serializers.CharField(source="department.name")
    responsibility = serializers.CharField()
    responsibility_display = serializers.CharField(source="get_responsibility_display")
    notes = serializers.CharField()
    is_active = serializers.BooleanField()


class ResponsibleDepartmentOut(serializers.Serializer):
    """FR-06: one configured department for a category (+ area)."""
    service_area = serializers.CharField(source="service_area.name")
    department = DepartmentOut()
    responsibility = serializers.CharField()
    notes = serializers.CharField()


# ---- input -------------------------------------------------------------------
class DepartmentIn(serializers.Serializer):
    name = serializers.CharField(max_length=120)
    short_name = serializers.CharField(max_length=20, required=False, allow_blank=True)
    helpline = serializers.RegexField(r"^[0-9+\-\s]{0,30}$", required=False, allow_blank=True,
                                      error_messages={"invalid": "Use digits, spaces, + or - only."})
    website = serializers.URLField(required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True, max_length=1000)
    is_active = serializers.BooleanField(required=False)


class NamedIn(serializers.Serializer):
    name = serializers.CharField(max_length=120)
    description = serializers.CharField(required=False, allow_blank=True, max_length=1000)
    is_active = serializers.BooleanField(required=False)


class CategoryIn(NamedIn):
    name = serializers.CharField(max_length=80)


class SubcategoryIn(CategoryIn):
    category = serializers.IntegerField()


class RuleIn(serializers.Serializer):
    category = serializers.IntegerField()
    service_area = serializers.IntegerField()
    department = serializers.IntegerField()
    responsibility = serializers.ChoiceField(choices=ResponsibilityType.choices)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=200)
    is_active = serializers.BooleanField(required=False)
