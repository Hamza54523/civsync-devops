"""
LAYER 2 — request formats (input) and response formats (output) of the accounts API.

Input serializers only check the SHAPE of the data (required, type, length).
Business rules (duplicate email, password strength, roles) live in accounts/services/.
"""
from rest_framework import serializers

PASSWORD = {"write_only": True, "trim_whitespace": False}


# ---- output -----------------------------------------------------------------
class UserOut(serializers.Serializer):
    id = serializers.IntegerField()
    email = serializers.EmailField()
    full_name = serializers.CharField()
    phone = serializers.CharField()
    role = serializers.CharField()
    role_display = serializers.CharField(source="get_role_display")
    department = serializers.IntegerField(source="department_id", allow_null=True)
    department_name = serializers.CharField(source="department.name", default=None)
    email_verified = serializers.BooleanField()
    must_change_password = serializers.BooleanField()


class OfficerOut(serializers.Serializer):
    id = serializers.IntegerField()
    email = serializers.EmailField()
    full_name = serializers.CharField()
    phone = serializers.CharField()
    department = serializers.IntegerField(source="department_id")
    department_name = serializers.CharField(source="department.name")
    is_active = serializers.BooleanField()
    must_change_password = serializers.BooleanField()
    date_joined = serializers.DateTimeField()


# ---- input ------------------------------------------------------------------
class RegisterIn(serializers.Serializer):
    full_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)
    password = serializers.CharField(**PASSWORD)
    confirm_password = serializers.CharField(**PASSWORD)


class VerifyEmailIn(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.RegexField(r"^\s*\d{6}\s*$", error_messages={"invalid": "Enter the 6-digit code."})


class EmailIn(serializers.Serializer):
    email = serializers.EmailField()


class LoginIn(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(**PASSWORD)


class ChangePasswordIn(serializers.Serializer):
    current_password = serializers.CharField(**PASSWORD)
    new_password = serializers.CharField(**PASSWORD)
    confirm_password = serializers.CharField(**PASSWORD)


class PasswordResetConfirmIn(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(**PASSWORD)
    confirm_password = serializers.CharField(**PASSWORD)


class OfficerIn(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    department = serializers.IntegerField()
    temporary_password = serializers.CharField(required=False, allow_blank=True, **PASSWORD)
