"""
Admin API. Every mutating endpoint here writes an AuditLog row (Module 2)
so admin actions are traceable — see docs/PROGRESS.md security notes.

    GET   /api/admin/users                  -> list all users (paginated)
    PATCH /api/admin/users/<id>              -> change role / activate-deactivate
    GET   /api/admin/audit-logs              -> paginated audit trail
    GET   /api/admin/dictionary              -> list sign dictionary entries
    POST  /api/admin/dictionary              -> add a new sign dictionary entry
    PATCH /api/admin/dictionary/<id>         -> edit an entry
    DELETE /api/admin/dictionary/<id>        -> remove an entry
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import current_user
from marshmallow import ValidationError

from backend.app.extensions import db
from backend.app.models import User, AuditLog, SignDictionaryEntry, AnimationClip
from backend.app.utils.decorators import admin_required
from backend.app.utils.pagination import paginate_query
from backend.app.utils.schemas import admin_user_update_schema, dictionary_entry_schema
from backend.app.utils.errors import ValidationAPIError, NotFoundError, ConflictError

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def _log_admin_action(action, target_type=None, target_id=None, details=None):
    db.session.add(AuditLog(
        admin_id=current_user.id, action=action, target_type=target_type,
        target_id=target_id, details=details or {},
        ip_address=request.remote_addr,
    ))


# --- Users ---

@admin_bp.route("/users", methods=["GET"])
@admin_required
def list_users():
    """
    List all users, paginated. Query params: page, per_page, role, is_active.
    ---
    tags: [Admin]
    """
    query = db.session.query(User)
    role = request.args.get("role")
    if role:
        query = query.filter(User.role == role)
    is_active_param = request.args.get("is_active")
    if is_active_param is not None:
        query = query.filter(User.is_active == (is_active_param.lower() == "true"))
    query = query.order_by(User.created_at.desc())

    result = paginate_query(query)
    return jsonify({
        "items": [u.to_dict() for u in result["items"]],
        "meta": result["meta"],
    }), 200


@admin_bp.route("/users/<int:user_id>", methods=["PATCH"])
@admin_required
def update_user(user_id):
    """
    Change a user's role or active status. Logged to the audit trail.
    ---
    tags: [Admin]
    """
    user = db.session.get(User, user_id)
    if user is None:
        raise NotFoundError("User not found.")

    payload = request.get_json(silent=True) or {}
    try:
        data = admin_user_update_schema.load(payload, partial=True)
    except ValidationError as err:
        raise ValidationAPIError("User update is invalid.", details=err.messages)

    before = {"role": user.role, "is_active": user.is_active}
    for field, value in data.items():
        setattr(user, field, value)

    _log_admin_action(
        "user.updated", target_type="user", target_id=user.id,
        details={"before": before, "after": data},
    )
    db.session.commit()
    return jsonify(user.to_dict()), 200


# --- Audit Logs ---

@admin_bp.route("/audit-logs", methods=["GET"])
@admin_required
def list_audit_logs():
    """
    Paginated audit trail of admin actions.
    ---
    tags: [Admin]
    """
    query = db.session.query(AuditLog).order_by(AuditLog.created_at.desc())
    result = paginate_query(query)
    return jsonify({
        "items": [log.to_dict() for log in result["items"]],
        "meta": result["meta"],
    }), 200


# --- Sign Dictionary CRUD ---

@admin_bp.route("/dictionary", methods=["GET"])
@admin_required
def list_dictionary_entries():
    """
    List all sign dictionary entries, optionally filtered by category.
    ---
    tags: [Admin]
    """
    query = db.session.query(SignDictionaryEntry)
    category = request.args.get("category")
    if category:
        query = query.filter(SignDictionaryEntry.category == category)
    query = query.order_by(SignDictionaryEntry.gloss_token.asc())
    result = paginate_query(query, default_per_page=50)
    return jsonify({
        "items": [entry.to_dict() for entry in result["items"]],
        "meta": result["meta"],
    }), 200


@admin_bp.route("/dictionary", methods=["POST"])
@admin_required
def create_dictionary_entry():
    """
    Add a new gloss token -> animation clip mapping to the sign dictionary.
    ---
    tags: [Admin]
    """
    payload = request.get_json(silent=True) or {}
    try:
        data = dictionary_entry_schema.load(payload)
    except ValidationError as err:
        raise ValidationAPIError("Dictionary entry is invalid.", details=err.messages)

    if db.session.query(SignDictionaryEntry.id).filter_by(gloss_token=data["gloss_token"]).first():
        raise ConflictError(f"Gloss token '{data['gloss_token']}' already exists.")

    clip = db.session.get(AnimationClip, data["animation_clip_id"])
    if clip is None:
        raise ValidationAPIError("animation_clip_id does not reference an existing clip.")

    entry = SignDictionaryEntry(**data)
    db.session.add(entry)
    db.session.flush()
    _log_admin_action(
        "dictionary.entry_added", target_type="sign_dictionary", target_id=entry.id,
        details={"gloss_token": entry.gloss_token, "category": entry.category},
    )
    db.session.commit()
    return jsonify(entry.to_dict()), 201


@admin_bp.route("/dictionary/<int:entry_id>", methods=["PATCH"])
@admin_required
def update_dictionary_entry(entry_id):
    """
    Edit an existing sign dictionary entry.
    ---
    tags: [Admin]
    """
    entry = db.session.get(SignDictionaryEntry, entry_id)
    if entry is None:
        raise NotFoundError("Dictionary entry not found.")

    payload = request.get_json(silent=True) or {}
    try:
        data = dictionary_entry_schema.load(payload, partial=True)
    except ValidationError as err:
        raise ValidationAPIError("Dictionary entry update is invalid.", details=err.messages)

    before = entry.to_dict()
    for field, value in data.items():
        setattr(entry, field, value)

    _log_admin_action(
        "dictionary.entry_updated", target_type="sign_dictionary", target_id=entry.id,
        details={"before": before, "after": data},
    )
    db.session.commit()
    return jsonify(entry.to_dict()), 200


@admin_bp.route("/dictionary/<int:entry_id>", methods=["DELETE"])
@admin_required
def delete_dictionary_entry(entry_id):
    """
    Remove a sign dictionary entry.
    ---
    tags: [Admin]
    """
    entry = db.session.get(SignDictionaryEntry, entry_id)
    if entry is None:
        raise NotFoundError("Dictionary entry not found.")

    _log_admin_action(
        "dictionary.entry_deleted", target_type="sign_dictionary", target_id=entry.id,
        details={"gloss_token": entry.gloss_token},
    )
    db.session.delete(entry)
    db.session.commit()
    return jsonify({"message": "Dictionary entry deleted."}), 200
