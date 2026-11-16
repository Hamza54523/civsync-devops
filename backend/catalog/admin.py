from django.contrib import admin

from .models import Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ["name", "short_name", "helpline", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["name", "short_name"]
