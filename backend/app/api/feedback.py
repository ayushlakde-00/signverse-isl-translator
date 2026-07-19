"""
Feedback API — implements the spec's feedback-learning loop: after each
translation the user can approve/reject, suggest a corrected gloss, report
a missing sign or animation issue, and leave a comment.

    POST  /api/feedback                        -> submit feedback for a translation
    GET   /api/feedback/translation/<id>        -> list feedback for one translation (owner/admin)
    PATCH /api/feedback/<id>/review             -> admin marks feedback as reviewed
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, current_user
from marshmallow import ValidationError

from backend.app.extensions import db
from backend.app.models import Feedback, Translation, AnalyticsEvent, EventType
from backend.app.utils.schemas import feedback_input_schema
from backend.app.utils.decorators import admin_required
from backend.app.utils.errors import ValidationAPIError, NotFoundError, AuthorizationError

feedback_bp = Blueprint("feedback", __name__, url_prefix="/api/feedback")


@feedback_bp.route("", methods=["POST"])
@jwt_required()
def submit_feedback():
    """
    Submit feedback on a translation: approve/reject, a corrected gloss
    suggestion, a missing-sign report, an animation-issue flag, and/or a
    free-text comment. All fields besides translation_id are optional so a
    single "thumbs down" with no elaboration is still a valid submission.
    ---
    tags: [Feedback]
    """
    payload = request.get_json(silent=True) or {}
    try:
        data = feedback_input_schema.load(payload)
    except ValidationError as err:
        raise ValidationAPIError("Feedback input is invalid.", details=err.messages)

    translation = db.session.get(Translation, data["translation_id"])
    if translation is None:
        raise NotFoundError("Translation not found.")
    if translation.user_id != current_user.id and current_user.role != "admin":
        raise AuthorizationError("You can only submit feedback on your own translations.")

    feedback = Feedback(
        translation_id=data["translation_id"],
        user_id=current_user.id,
        is_correct=data.get("is_correct"),
        corrected_gloss=data.get("corrected_gloss"),
        missing_sign_word=data.get("missing_sign_word"),
        reported_animation_issue=data.get("reported_animation_issue", False),
        comment=data.get("comment"),
    )
    db.session.add(feedback)
    db.session.add(AnalyticsEvent(
        user_id=current_user.id, event_type=EventType.FEEDBACK_SUBMITTED,
        metadata_json={
            "translation_id": data["translation_id"],
            "is_correct": data.get("is_correct"),
            "reported_animation_issue": data.get("reported_animation_issue", False),
            "has_missing_sign": bool(data.get("missing_sign_word")),
        },
    ))
    db.session.commit()
    return jsonify(feedback.to_dict()), 201


@feedback_bp.route("/translation/<int:translation_id>", methods=["GET"])
@jwt_required()
def list_feedback_for_translation(translation_id):
    """
    List all feedback submitted for a given translation.
    ---
    tags: [Feedback]
    """
    translation = db.session.get(Translation, translation_id)
    if translation is None:
        raise NotFoundError("Translation not found.")
    if translation.user_id != current_user.id and current_user.role != "admin":
        raise AuthorizationError("You cannot view feedback on another user's translation.")

    entries = (
        db.session.query(Feedback)
        .filter(Feedback.translation_id == translation_id)
        .order_by(Feedback.created_at.desc())
        .all()
    )
    return jsonify({"items": [f.to_dict() for f in entries]}), 200


@feedback_bp.route("/<int:feedback_id>/review", methods=["PATCH"])
@admin_required
def mark_feedback_reviewed(feedback_id):
    """
    Admin-only: mark a piece of feedback as reviewed/actioned. Used by the
    admin dashboard to track which reports have been triaged.
    ---
    tags: [Feedback, Admin]
    """
    feedback = db.session.get(Feedback, feedback_id)
    if feedback is None:
        raise NotFoundError("Feedback entry not found.")
    feedback.reviewed = True
    db.session.commit()
    return jsonify(feedback.to_dict()), 200
