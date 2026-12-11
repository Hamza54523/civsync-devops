"""
Errors raised by the business-logic layer (Layer 3).

Services never build HTTP responses. They raise one of these errors, and the
service layer (Layer 2) turns it into a JSON response in one place:
core/api/exception_handler.py. Cross-cutting: every layer may import this file.
"""


class ServiceError(Exception):
    """A business rule was broken. Default: HTTP 400."""

    status_code = 400
    default_code = "invalid"

    def __init__(self, message: str, *, field: str | None = None, code: str | None = None):
        super().__init__(message)
        self.message = message
        self.field = field            # set when the error belongs to one form field
        self.code = code or self.default_code


class NotFoundError(ServiceError):
    status_code = 404
    default_code = "not_found"


class ForbiddenError(ServiceError):
    status_code = 403
    default_code = "forbidden"
