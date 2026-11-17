"""
Authentication API (WBS 5.1) — one view per use case.

UC-01 Register        POST /api/auth/register/
UC-02 Log in          POST /api/auth/login/
Log out               POST /api/auth/logout/          (ends a UC-02 session; not a separate use case)
UC-03 Reset password  POST /api/auth/password-reset/          (request a link)
                      POST /api/auth/password-reset/confirm/  (set new password)
UC-04 Change password POST /api/auth/password-change/
UC-05 Officers        /api/admin/officers/  (System Administrator only)
Helpers               GET /api/auth/csrf/  (sets the CSRF cookie)
                      GET /api/auth/me/    (who is logged in, or null)
"""
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.decorators import method_decorator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import Role
from .permissions import IsSystemAdmin
from .serializers import (ChangePasswordSerializer, LoginSerializer, OfficerSerializer,
                          PasswordResetConfirmSerializer, PasswordResetRequestSerializer,
                          RegisterSerializer, UserSerializer)

User = get_user_model()

GENERIC_LOGIN_ERROR = "Email or password is incorrect."
RESET_SENT_MESSAGE = "If this email is registered, a password reset link has been sent."
INVALID_LINK_MESSAGE = "This reset link is invalid or has expired. Please request a new one."


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    """The React app calls this once on start so the browser holds a CSRF cookie."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"detail": "CSRF cookie set."})


class MeView(APIView):
    """Returns the logged-in user, or null. The role always comes from the database."""

    permission_classes = [AllowAny]

    def get(self, request):
        user = request.user if request.user.is_authenticated else None
        return Response({"user": UserSerializer(user).data if user else None})


@method_decorator(csrf_protect, name="dispatch")
class RegisterView(APIView):
    """UC-01: self-registration always creates a Citizen."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "register"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({"detail": "Account created. You can now log in.", "user": UserSerializer(user).data},
                        status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    """UC-02: one generic message for a wrong email or password (alternative flow 3a)."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        password = serializer.validated_data["password"]

        user = authenticate(request, username=email, password=password)
        if user is None:
            # Alternative flow 4a: correct password but deactivated account.
            inactive = User.objects.filter(email=email, is_active=False).first()
            if inactive and inactive.check_password(password):
                return Response({"detail": "Your account is deactivated. Please contact the System Administrator."},
                                status=status.HTTP_403_FORBIDDEN)
            return Response({"detail": GENERIC_LOGIN_ERROR}, status=status.HTTP_400_BAD_REQUEST)

        login(request, user)  # creates the session and rotates the session key
        return Response({"user": UserSerializer(user).data})


class LogoutView(APIView):
    """Log out (ends a UC-02 session): the session is destroyed on the server, not only in the browser."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({"detail": "You have been logged out."})


class ChangePasswordView(APIView):
    """UC-04: user stays logged in after changing the password."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password"])
        update_session_auth_hash(request, user)  # keep this session valid
        return Response({"detail": "Your password has been changed.", "user": UserSerializer(user).data})


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetRequestView(APIView):
    """UC-03 steps 1–5: the same answer whether or not the email exists (BR-2)."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_reset"

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        user = User.objects.filter(email=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}"
            send_mail(
                subject="CivSync password reset",
                message=(f"Hello {user.full_name},\n\nUse this link to set a new CivSync password:\n{link}\n\n"
                         "The link works once and expires in 1 hour. If you did not ask for this, ignore this email."),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
            )
        return Response({"detail": RESET_SENT_MESSAGE})


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetConfirmView(APIView):
    """UC-03 steps 6–10. The token stops working once the password changes (one-time use)."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_reset"

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            user = User.objects.get(pk=force_str(urlsafe_base64_decode(data["uid"])), is_active=True)
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            user = None
        if user is None or not default_token_generator.check_token(user, data["token"]):
            return Response({"detail": INVALID_LINK_MESSAGE}, status=status.HTTP_400_BAD_REQUEST)
        try:
            validate_password(data["new_password"], user=user)
        except Exception as exc:
            return Response({"new_password": list(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(data["new_password"])
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password"])
        return Response({"detail": "Your password has been reset. You can now log in."})


class OfficerViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                     mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """UC-05: list, create, edit, deactivate and reactivate officers. No delete (BR-2)."""

    serializer_class = OfficerSerializer
    permission_classes = [IsSystemAdmin]

    def get_queryset(self):
        return User.objects.filter(role=Role.OFFICER).select_related("department").order_by("full_name")

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        officer = self.get_object()
        officer.is_active = False
        officer.save(update_fields=["is_active"])
        return Response(OfficerSerializer(officer).data)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        officer = self.get_object()
        officer.is_active = True
        officer.save(update_fields=["is_active"])
        return Response(OfficerSerializer(officer).data)
