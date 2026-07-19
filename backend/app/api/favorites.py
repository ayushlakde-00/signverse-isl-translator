"""
Favorites API.

    POST   /api/favorites          -> favorite a translation (optional label)
    GET    /api/favorites          -> paginated list of the current user's favorites
    PATCH  /api/favorites/<id>     -> rename a favorite's label
    DELETE /api/favorites/<id>     -> unfavorite
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, current_user
from marshmallow import ValidationError

from backend.app.extensions import db
from backend.app.models import Favorite, Translation, AnalyticsEvent, EventType
from backend.app.utils.pagination import paginate_query
from backend.app.utils.schemas import favorite_input_schema, favorite_update_schema
from backend.app.utils.errors import ValidationAPIError, NotFoundError, AuthorizationError, ConflictError

favorites_bp = Blueprint("favorites", __name__, url_prefix="/api/favorites")


@favorites_bp.route("", methods=["POST"])
@jwt_required()
def add_favorite():
    """
    Favorite a translation.
    ---
    tags: [Favorites]
    """
    payload = request.get_json(silent=True) or {}
    try:
        data = favorite_input_schema.load(payload)
    except ValidationError as err:
        raise ValidationAPIError("Favorite input is invalid.", details=err.messages)

    translation = db.session.get(Translation, data["translation_id"])
    if translation is None:
        raise NotFoundError("Translation not found.")
    if translation.user_id != current_user.id:
        raise AuthorizationError("You can only favorite your own translations.")

    existing = db.session.query(Favorite).filter_by(
        user_id=current_user.id, translation_id=data["translation_id"]
    ).first()
    if existing:
        raise ConflictError("This translation is already in your favorites.")

    favorite = Favorite(
        user_id=current_user.id, translation_id=data["translation_id"], label=data.get("label"),
    )
    db.session.add(favorite)
    db.session.add(AnalyticsEvent(
        user_id=current_user.id, event_type=EventType.TRANSLATION_FAVORITED,
        metadata_json={"translation_id": data["translation_id"]},
    ))
    db.session.commit()
    return jsonify(favorite.to_dict()), 201


@favorites_bp.route("", methods=["GET"])
@jwt_required()
def list_favorites():
    """
    List the current user's favorites, newest first, with the linked translation embedded.
    ---
    tags: [Favorites]
    """
    query = (
        db.session.query(Favorite)
        .filter(Favorite.user_id == current_user.id)
        .order_by(Favorite.created_at.desc())
    )
    result = paginate_query(query)
    items = []
    for fav in result["items"]:
        item = fav.to_dict()
        item["translation"] = fav.translation.to_dict()
        items.append(item)
    return jsonify({"items": items, "meta": result["meta"]}), 200


@favorites_bp.route("/<int:favorite_id>", methods=["PATCH"])
@jwt_required()
def update_favorite(favorite_id):
    """
    Rename a favorite's label.
    ---
    tags: [Favorites]
    """
    favorite = db.session.get(Favorite, favorite_id)
    if favorite is None:
        raise NotFoundError("Favorite not found.")
    if favorite.user_id != current_user.id:
        raise AuthorizationError("You cannot modify another user's favorite.")

    payload = request.get_json(silent=True) or {}
    try:
        data = favorite_update_schema.load(payload)
    except ValidationError as err:
        raise ValidationAPIError("Favorite update is invalid.", details=err.messages)

    favorite.label = data["label"]
    db.session.commit()
    return jsonify(favorite.to_dict()), 200


@favorites_bp.route("/<int:favorite_id>", methods=["DELETE"])
@jwt_required()
def remove_favorite(favorite_id):
    """
    Unfavorite a translation.
    ---
    tags: [Favorites]
    """
    favorite = db.session.get(Favorite, favorite_id)
    if favorite is None:
        raise NotFoundError("Favorite not found.")
    if favorite.user_id != current_user.id:
        raise AuthorizationError("You cannot remove another user's favorite.")

    db.session.delete(favorite)
    db.session.commit()
    return jsonify({"message": "Removed from favorites."}), 200
