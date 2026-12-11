"""Django's built-in admin site (setup and debugging only)."""
from django.contrib import admin

from catalog.data.models import Category, Department, ResponsibilityRule, ServiceArea, Subcategory

admin.site.register(Department, list_display=["name", "short_name", "helpline", "is_active"])
admin.site.register(Category, list_display=["name", "is_active"])
admin.site.register(Subcategory, list_display=["name", "category", "is_active"])
admin.site.register(ServiceArea, list_display=["name", "is_active"])
admin.site.register(ResponsibilityRule,
                    list_display=["category", "service_area", "department", "responsibility", "is_active"])
