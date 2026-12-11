"""
LAYER 2 — Service layer (REST API) of the accounts module. One view per use case.

Each view: (1) checks who may call it, (2) checks the request format,
(3) calls ONE business-logic function in accounts/services/, (4) returns JSON.
No view contains business rules or database queries.

UC-01 Register            POST /api/auth/register/
      Verify email (OTP)  POST /api/auth/verify-email/          POST /api/auth/verify-email/resend/
UC-02 Log in / out        POST /api/auth/login/                 POST /api/auth/logout/
UC-03 Reset password      POST /api/auth/password-reset/        POST /api/auth/password-reset/confirm/
UC-04 Change password     POST /api/auth/password-change/
UC-05 Manage officers     /api/admin/officers/  (+ /<id>/deactivate/, /<id>/activate/)
Helpers                   GET  /api/auth/csrf/                  GET  /api/auth/me/
"""
from django.contrib.auth import login, logout, update_session_auth_hash
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.api import serializers as s
from accounts.api.permissions import IsSystemAdmin
from accounts.services import authentication, officers, passwords, registration
from core.api.utils import client_ip


def valid(serializer_class, request) -> dict:
    serializer = serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


class PublicView(APIView):
    """Base for the public auth endpoints: CSRF-protected and rate-limited per IP address."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]

    @method_decorator(csrf_protect)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    """React calls this once on start so the browser holds a CSRF cookie."""
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"detail": "CSRF cookie set."})


class MeView(APIView):
    """Who is logged in (or null). The role always comes from the database, never from the browser."""
    permission_classes = [AllowAny]

    def get(self, request):
        user = request.user if request.user.is_authenticated else None
        return Response({"user": s.UserOut(user).data if user else None})


class RegisterView(PublicView):
    throttle_scope = "register"

    def post(self, request):
        user = registration.register_citizen(**valid(s.RegisterIn, request), ip=client_ip(request))
        return Response({"detail": "Account created. We emailed you a 6-digit code to verify your email address.",
                         "email": user.email}, status=status.HTTP_201_CREATED)


class VerifyEmailView(PublicView):
    throttle_scope = "otp_verify"

    def post(self, request):
        registration.verify_email(**valid(s.VerifyEmailIn, request), ip=client_ip(request))
        return Response({"detail": "Your email is verified. You can now log in."})


class ResendCodeView(PublicView):
    throttle_scope = "otp_resend"

    def post(self, request):
        return Response({"detail": registration.resend_code(**valid(s.EmailIn, request), ip=client_ip(request))})


class LoginView(PublicView):
    throttle_scope = "login"

    def post(self, request):
        user = authentication.check_credentials(**valid(s.LoginIn, request), ip=client_ip(request))
        login(request, user)   # creates the session and gives it a NEW id (prevents session fixation)
        return Response({"user": s.UserOut(user).data})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)   # the session is deleted on the server, not only in the browser
        return Response({"detail": "You have been logged out."})


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]   # NOT HasRole: users with a temporary password must reach this

    def post(self, request):
        user = passwords.change_password(request.user, **valid(s.ChangePasswordIn, request), ip=client_ip(request))
        update_session_auth_hash(request, user)   # keep THIS session; other sessions end
        return Response({"detail": "Your password has been changed.", "user": s.UserOut(user).data})


class PasswordResetRequestView(PublicView):
    throttle_scope = "password_reset"

    def post(self, request):
        return Response({"detail": passwords.request_reset(**valid(s.EmailIn, request), ip=client_ip(request))})


class PasswordResetConfirmView(PublicView):
    throttle_scope = "password_reset"

    def post(self, request):
        passwords.confirm_reset(**valid(s.PasswordResetConfirmIn, request), ip=client_ip(request))
        return Response({"detail": "Your password has been reset. You can now log in."})


class OfficerViewSet(viewsets.ViewSet):
    """UC-05. There is deliberately no delete endpoint: officers are deactivated instead."""

    permission_classes = [IsSystemAdmin]

    def list(self, request):
        return Response(s.OfficerOut(officers.list_officers(), many=True).data)

    def retrieve(self, request, pk=None):
        return Response(s.OfficerOut(officers.get_officer(pk)).data)

    def create(self, request):
        officer = officers.create_officer(**valid(s.OfficerIn, request), by=request.user)
        return Response(s.OfficerOut(officer).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        data = s.OfficerIn(data=request.data, partial=True)
        data.is_valid(raise_exception=True)
        changes = {k: v for k, v in data.validated_data.items() if k != "temporary_password"}
        return Response(s.OfficerOut(officers.update_officer(pk, by=request.user, **changes)).data)

    def update(self, request, pk=None):
        return self.partial_update(request, pk)

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        return Response(s.OfficerOut(officers.set_active(pk, False, by=request.user)).data)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        return Response(s.OfficerOut(officers.set_active(pk, True, by=request.user)).data)
