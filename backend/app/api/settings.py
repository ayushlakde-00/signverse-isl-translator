"""
Settings API.

    GET   /api/settings  -> current user's preferences
    PATCH /api/settings  -> update one or more preference fields
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, current_user
from marshmallow import ValidationError

from backend.app.extensions import db
from backend.app.models import AnalyticsEvent, EventType
from backend.app.utils.schemas import settings_update_schema
from backend.app.utils.errors import ValidationAPIError

settings_bp = Blueprint("settings", __name__, url_prefix="/api/settings")

SETTINGS_FIELDS = (
    "preferred_input_language", "ui_theme", "avatar_theme",
    "avatar_speed", "accessibility_options",
)


@settings_bp.route("", methods=["GET"])
@jwt_required()
def get_settings():
    """
    Fetch the current user's preference settings.
    ---
    tags: [Settings]
    """
    return jsonify({field: getattr(current_user, field) for field in SETTINGS_FIELDS}), 200


@settings_bp.route("", methods=["PATCH"])
@jwt_required()
def update_settings():
    """
    Update one or more of the current user's preference settings. All
    fields optional — only supplied fields are changed.
    ---
    tags: [Settings]
    """
    payload = request.get_json(silent=True) or {}
    try:
        data = settings_update_schema.load(payload, partial=True)
    except ValidationError as err:
        raise ValidationAPIError("Settings update is invalid.", details=err.messages)

    changed_fields = {}
    for field, value in data.items():
        setattr(current_user, field, value)
        changed_fields[field] = value

    if changed_fields:
        db.session.add(AnalyticsEvent(
            user_id=current_user.id, event_type=EventType.AVATAR_SETTING_CHANGED,
            metadata_json={"changed_fields": list(changed_fields.keys())},
        ))
    db.session.commit()

    return jsonify({field: getattr(current_user, field) for field in SETTINGS_FIELDS}), 200
