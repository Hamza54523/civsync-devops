"""Django's built-in admin site (setup and debugging only; the real admin screens are in React)."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from accounts.data.models import EmailVerificationCode, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ["email"]
    list_display = ["email", "full_name", "role", "department", "email_verified", "is_active"]
    list_filter = ["role", "is_active", "email_verified"]
    search_fields = ["email", "full_name"]
    fieldsets = [
        (None, {"fields": ["email", "password"]}),
        ("Profile", {"fields": ["full_name", "phone", "role", "department", "must_change_password", "email_verified"]}),
        ("Status", {"fields": ["is_active", "is_staff", "is_superuser"]}),
    ]
    add_fieldsets = [
        (None, {"classes": ["wide"],
                "fields": ["email", "full_name", "role", "department", "password1", "password2"]}),
    ]


@admin.register(EmailVerificationCode)
class EmailVerificationCodeAdmin(admin.ModelAdmin):
    list_display = ["user", "purpose", "created_at", "expires_at", "attempts", "used_at"]
    readonly_fields = ["user", "purpose", "code_hash", "created_at", "expires_at", "attempts", "used_at"]
