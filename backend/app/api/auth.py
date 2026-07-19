"""
Authentication API.

    POST   /api/auth/register   -> create account, returns access+refresh tokens
    POST   /api/auth/login      -> authenticate, returns access+refresh tokens
    POST   /api/auth/refresh    -> exchange a valid refresh token for a new access token
    POST   /api/auth/logout     -> revoke the current token (adds jti to blocklist)
    GET    /api/auth/me         -> current authenticated user's profile
"""
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token, jwt_required,
    get_jwt, get_jwt_identity, current_user,
)
from marshmallow import ValidationError

from backend.app.extensions import db, limiter
from backend.app.models import User, TokenBlocklist, AnalyticsEvent, EventType
from backend.app.utils.schemas import register_schema, login_schema
from backend.app.utils.errors import ValidationAPIError, AuthenticationError, ConflictError

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _issue_tokens(user: User):
    access_token = create_access_token(identity=user)
    refresh_token = create_refresh_token(identity=user)
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user.to_dict(),
    }


def _log_event(user_id, event_type, metadata=None):
    db.session.add(AnalyticsEvent(user_id=user_id, event_type=event_type, metadata_json=metadata or {}))


@auth_bp.route("/register", methods=["POST"])
@limiter.limit("10 per hour")
def register():
    payload = request.get_json(silent=True) or {}
    try:
        data = register_schema.load(payload)
    except ValidationError as err:
        raise ValidationAPIError("Registration data is invalid.", details=err.messages)

    if db.session.query(User.id).filter_by(username=data["username"]).first():
        raise ConflictError("That username is already taken.")
    if db.session.query(User.id).filter_by(email=data["email"]).first():
        raise ConflictError("An account with that email already exists.")

    user = User(username=data["username"], email=data["email"], accessibility_options={})
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()  # get user.id before commit for the analytics event
    _log_event(user.id, EventType.LOGIN, {"method": "register"})
    db.session.commit()

    return jsonify(_issue_tokens(user)), 201


@auth_bp.route("/login", methods=["POST"])
@limiter.limit("15 per minute")
def login():
    payload = request.get_json(silent=True) or {}
    try:
        data = login_schema.load(payload)
    except ValidationError as err:
        raise ValidationAPIError("Login data is invalid.", details=err.messages)

    identifier = data["identifier"]
    user = (
        db.session.query(User)
        .filter((User.username == identifier) | (User.email == identifier))
        .first()
    )

    # Checked before password verification (and before revealing whether
    # the account even exists via a differently-worded error) so a locked
    # account can't be used to keep probing passwords.
    if user is not None and user.is_locked():
        raise AuthenticationError(
            "This account is temporarily locked due to repeated failed login attempts. "
            f"Try again in a few minutes.",
        )

    if user is None or not user.check_password(data["password"]):
        if user is not None:
            user.register_failed_login()
            db.session.commit()
        raise AuthenticationError("Invalid username/email or password.")

    if not user.is_active:
        raise AuthenticationError("This account has been deactivated.")

    user.register_successful_login()
    _log_event(user.id, EventType.LOGIN, {"method": "password"})
    db.session.commit()

    return jsonify(_issue_tokens(user)), 200


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    if user is None or not user.is_active:
        raise AuthenticationError("Account is no longer valid.")
    new_access_token = create_access_token(identity=user)
    return jsonify({"access_token": new_access_token}), 200


@auth_bp.route("/logout", methods=["POST"])
@jwt_required(verify_type=False)  # accepts either an access or refresh token
def logout():
    jwt_payload = get_jwt()
    jti = jwt_payload["jti"]
    token_type = jwt_payload["type"]
    expires_at = datetime.fromtimestamp(jwt_payload["exp"], tz=timezone.utc)

    db.session.add(TokenBlocklist(
        jti=jti, token_type=token_type,
        user_id=int(get_jwt_identity()), expires_at=expires_at,
    ))
    _log_event(int(get_jwt_identity()), EventType.LOGOUT, {"token_type": token_type})
    db.session.commit()

    return jsonify({"message": f"{token_type.capitalize()} token revoked. Logged out successfully."}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    return jsonify(current_user.to_dict()), 200
