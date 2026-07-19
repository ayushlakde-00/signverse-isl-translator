"""
Custom exception hierarchy for API errors. Raising one of these anywhere in
a view/service is caught by the global error handler (registered in
backend/app/utils/error_handlers.py) and turned into a consistent JSON
response: {"error": {"code": ..., "message": ..., "details": ...}}.
"""


class APIError(Exception):
    status_code = 500
    error_code = "internal_error"

    def __init__(self, message: str, status_code: int = None, details: dict = None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.details = details or {}

    def to_dict(self):
        return {
            "error": {
                "code": self.error_code,
                "message": self.message,
                "details": self.details,
            }
        }


class ValidationAPIError(APIError):
    status_code = 400
    error_code = "validation_error"


class AuthenticationError(APIError):
    status_code = 401
    error_code = "authentication_error"


class AuthorizationError(APIError):
    status_code = 403
    error_code = "authorization_error"


class NotFoundError(APIError):
    status_code = 404
    error_code = "not_found"


class ConflictError(APIError):
    status_code = 409
    error_code = "conflict"


class RateLimitedError(APIError):
    status_code = 429
    error_code = "rate_limited"
