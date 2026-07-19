"""
Role-based access control decorators. Roles are embedded in the JWT as a
custom claim (see additional_claims_loader in backend/app/api/auth.py), so
checking a role never needs a DB round-trip.
"""
from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt

from backend.app.utils.errors import AuthorizationError


def role_required(*allowed_roles):
    """Restrict a route to users whose JWT `role` claim is in allowed_roles."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get("role") not in allowed_roles:
                raise AuthorizationError(
                    "You do not have permission to access this resource.",
                    details={"required_roles": list(allowed_roles)},
                )
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def admin_required(fn):
    return role_required("admin")(fn)
