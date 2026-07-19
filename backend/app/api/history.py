"""
Translation History API. Queries the same `translations` table the
Translation API writes to (see Module 2 design notes — no separate history
table by design).

    GET    /api/history            -> paginated list, filterable by language/search
    DELETE /api/history/<id>       -> delete one of the user's own translations
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, current_user

from backend.app.extensions import db
from backend.app.models import Translation
from backend.app.utils.pagination import paginate_query
from backend.app.utils.errors import NotFoundError, AuthorizationError

history_bp = Blueprint("history", __name__, url_prefix="/api/history")


@history_bp.route("", methods=["GET"])
@jwt_required()
def list_history():
    """
    List the current user's translation history, newest first.
    Query params: page, per_page, language (en/hi/mr), q (search input_text/gloss_text)
    ---
    tags: [History]
    """
    query = db.session.query(Translation).filter(Translation.user_id == current_user.id)

    language = request.args.get("language")
    if language:
        query = query.filter(Translation.input_language == language)

    search_term = request.args.get("q")
    if search_term:
        like_pattern = f"%{search_term}%"
        query = query.filter(
            db.or_(
                Translation.input_text.ilike(like_pattern),
                Translation.gloss_text.ilike(like_pattern),
            )
        )

    query = query.order_by(Translation.created_at.desc())
    result = paginate_query(query)

    return jsonify({
        "items": [t.to_dict() for t in result["items"]],
        "meta": result["meta"],
    }), 200


@history_bp.route("/<int:translation_id>", methods=["DELETE"])
@jwt_required()
def delete_history_item(translation_id):
    """
    Delete a translation from history. Cascades to any linked
    feedback/favorites (see Module 2 FK cascade rules).
    ---
    tags: [History]
    """
    translation = db.session.get(Translation, translation_id)
    if translation is None:
        raise NotFoundError("Translation not found.")
    if translation.user_id != current_user.id and current_user.role != "admin":
        raise AuthorizationError("You cannot delete another user's translation.")

    db.session.delete(translation)
    db.session.commit()
    return jsonify({"message": "Translation deleted."}), 200
