"""
Layer 2 — turns business-rule errors (core.exceptions) into JSON responses.

Response shapes (the React app understands both):
  field error:   {"email": ["An account with this email already exists."], "code": "..."}
  general error: {"detail": "Email or password is incorrect.", "code": "..."}
"""
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from core.exceptions import ServiceError


def civsync_exception_handler(exc, context):
    if isinstance(exc, ServiceError):
        body = {exc.field: [exc.message]} if exc.field else {"detail": exc.message}
        body["code"] = exc.code
        return Response(body, status=exc.status_code)
    return drf_exception_handler(exc, context)
