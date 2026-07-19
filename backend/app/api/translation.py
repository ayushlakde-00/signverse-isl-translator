"""
Translation API.

    POST /api/translations       -> run the full pipeline (Module 4), persist, return result
    GET  /api/translations/<id>  -> fetch a single translation (owner or admin only)
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, current_user
from marshmallow import ValidationError

from backend.app.extensions import db, limiter
from backend.app.models import Translation, AnalyticsEvent, EventType
from backend.app.services.translation_pipeline import run_translation_pipeline
from backend.app.utils.schemas import translation_input_schema
from backend.app.utils.errors import ValidationAPIError, NotFoundError, AuthorizationError

translation_bp = Blueprint("translation", __name__, url_prefix="/api/translations")


@translation_bp.route("", methods=["POST"])
@jwt_required()
@limiter.limit("30 per minute")
def create_translation():
    """
    Run text through the full pipeline: language detection -> translation
    (if hi/mr) -> spell/grammar correction -> hybrid gloss generation ->
    dictionary matching -> animation sequence -> confidence scoring.
    ---
    tags: [Translation]
    """
    payload = request.get_json(silent=True) or {}
    try:
        data = translation_input_schema.load(payload)
    except ValidationError as err:
        raise ValidationAPIError("Translation input is invalid.", details=err.messages)

    result = run_translation_pipeline(data["input_text"]).to_dict()

    translation = Translation(
        user_id=current_user.id,
        input_text=result["input_text"],
        input_language=result["input_language"],
        english_text=result["english_text"],
        gloss_text=result["gloss_text"],
        gloss_tokens=result["gloss_tokens"],
        unknown_words=result["unknown_words"],
        gloss_source=result["gloss_source"],
        confidence_score=result["confidence_score"],
        animation_sequence=result["animation_sequence"],
        processing_time_ms=result["processing_time_ms"],
    )
    db.session.add(translation)
    db.session.flush()

    db.session.add(AnalyticsEvent(
        user_id=current_user.id,
        event_type=EventType.TRANSLATION_CREATED,
        metadata_json={
            "input_language": result["input_language"],
            "confidence_score": result["confidence_score"],
            "gloss_source": result["gloss_source"],
            "unknown_word_count": len(result["unknown_words"]),
        },
    ))
    db.session.commit()

    response = translation.to_dict()
    response["pipeline_notes"] = result["pipeline_notes"]
    response["language_detection_confidence"] = result["language_detection_confidence"]
    return jsonify(response), 201


@translation_bp.route("/<int:translation_id>", methods=["GET"])
@jwt_required()
def get_translation(translation_id):
    """
    Fetch a single translation by id. Owners can fetch their own; admins can fetch any.
    ---
    tags: [Translation]
    """
    translation = db.session.get(Translation, translation_id)
    if translation is None:
        raise NotFoundError("Translation not found.")
    if translation.user_id != current_user.id and current_user.role != "admin":
        raise AuthorizationError("You do not have access to this translation.")
    return jsonify(translation.to_dict()), 200
