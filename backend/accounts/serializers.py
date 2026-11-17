"""
Serializers = the input checks and output format of the authentication API.

Every rule a user could break by editing a request (role, department,
password strength, duplicate email) is checked here on the server.
"""
import re

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from catalog.models import Department

from .models import Role

User = get_user_model()

# Pakistani mobile number: 03XXXXXXXXX or +923XXXXXXXXX
PHONE_RE = re.compile(r"^(\+92|0)3\d{9}$")


def clean_phone(value: str) -> str:
    value = value.replace(" ", "").replace("-", "")
    if not PHONE_RE.match(value):
        raise serializers.ValidationError("Enter a mobile number like 03001234567 or +923001234567.")
    return value


class UserSerializer(serializers.ModelSerializer):
    """What the frontend receives about the logged-in user."""

    role_display = serializers.CharField(source="get_role_display", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "phone", "role", "role_display",
                  "department", "department_name", "must_change_password"]
        read_only_fields = fields


class RegisterSerializer(serializers.Serializer):
    """UC-01 Register Account. Always creates a Citizen; the role is never read from the request."""

    full_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirm_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_full_name(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("Enter your full name.")
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def validate_phone(self, value):
        return clean_phone(value)

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "The two passwords do not match."})
        # Run Django's password rules (length, common, numeric, similar to name/email).
        probe = User(email=attrs["email"], full_name=attrs["full_name"])
        try:
            validate_password(attrs["password"], user=probe)
        except Exception as exc:  # django.core.exceptions.ValidationError
            raise serializers.ValidationError({"password": list(exc.messages)})
        return attrs

    def create(self, validated):
        validated.pop("confirm_password")
        return User.objects.create_user(role=Role.CITIZEN, **validated)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class ChangePasswordSerializer(serializers.Serializer):
    """UC-04 Change Password."""

    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirm_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_current_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("Your current password is incorrect.")
        return value

    def validate(self, attrs):
        user = self.context["request"].user
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "The two passwords do not match."})
        if attrs["new_password"] == attrs["current_password"]:
            raise serializers.ValidationError({"new_password": "The new password must be different from the current one."})
        try:
            validate_password(attrs["new_password"], user=user)
        except Exception as exc:
            raise serializers.ValidationError({"new_password": list(exc.messages)})
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    """UC-03 step 3."""

    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    """UC-03 steps 6–9."""

    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirm_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "The two passwords do not match."})
        return attrs


class OfficerSerializer(serializers.ModelSerializer):
    """UC-05 Manage Officer Accounts (System Administrator only)."""

    department = serializers.PrimaryKeyRelatedField(queryset=Department.objects.filter(is_active=True))
    department_name = serializers.CharField(source="department.name", read_only=True)
    temporary_password = serializers.CharField(write_only=True, required=False, trim_whitespace=False)

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "phone", "department", "department_name",
                  "is_active", "must_change_password", "date_joined", "temporary_password"]
        read_only_fields = ["id", "is_active", "must_change_password", "date_joined"]

    def validate_email(self, value):
        value = value.strip().lower()
        qs = User.objects.filter(email__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def validate_phone(self, value):
        return clean_phone(value) if value else value

    def validate(self, attrs):
        password = attrs.get("temporary_password")
        if self.instance is None and not password:
            raise serializers.ValidationError({"temporary_password": "A temporary password is required."})
        if password:
            probe = User(email=attrs.get("email", getattr(self.instance, "email", "")),
                         full_name=attrs.get("full_name", getattr(self.instance, "full_name", "")))
            try:
                validate_password(password, user=probe)
            except Exception as exc:
                raise serializers.ValidationError({"temporary_password": list(exc.messages)})
        return attrs

    def create(self, validated):
        password = validated.pop("temporary_password")
        return User.objects.create_user(role=Role.OFFICER, password=password, must_change_password=True, **validated)

    def update(self, instance, validated):
        # Editing never changes the password here; email, name, phone and department can change.
        validated.pop("temporary_password", None)
        return super().update(instance, validated)
