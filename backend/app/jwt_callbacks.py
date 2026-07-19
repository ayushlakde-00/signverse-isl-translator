"""
Flask-JWT-Extended callback registrations. Called once from the app factory
with the initialized `jwt` manager. Wiring these here (rather than inline in
create_app) keeps __init__.py focused on assembly, not JWT internals.
"""
from backend.app.extensions import jwt, db


def register_jwt_callbacks():

    @jwt.user_identity_loader
    def user_identity_lookup(user):
        # `user` passed to create_access_token() is the User model instance;
        # the JWT `sub` claim must be a string.
        return str(user.id)

    @jwt.additional_claims_loader
    def add_claims_to_jwt(identity):
        # `identity` here is whatever was passed to create_access_token(identity=...),
        # i.e. the User model instance itself — this runs BEFORE user_identity_loader
        # converts it to a string `sub` claim.
        from backend.app.models import User
        if isinstance(identity, User):
            return {"role": identity.role, "username": identity.username}
        user = db.session.get(User, int(identity))
        if user is None:
            return {}
        return {"role": user.role, "username": user.username}

    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        from backend.app.models import User
        identity = jwt_data["sub"]
        return db.session.get(User, int(identity))

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(_jwt_header, jwt_payload):
        from backend.app.models import TokenBlocklist
        jti = jwt_payload["jti"]
        token = db.session.query(TokenBlocklist.id).filter_by(jti=jti).scalar()
        return token is not None

    @jwt.expired_token_loader
    def expired_token_callback(_jwt_header, _jwt_payload):
        from flask import jsonify
        return jsonify({"error": {"code": "token_expired", "message": "Token has expired.", "details": {}}}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        from flask import jsonify
        return jsonify({"error": {"code": "invalid_token", "message": reason, "details": {}}}), 422

    @jwt.unauthorized_loader
    def missing_token_callback(reason):
        from flask import jsonify
        return jsonify({"error": {"code": "authorization_required", "message": reason, "details": {}}}), 401

    @jwt.revoked_token_loader
    def revoked_token_callback(_jwt_header, _jwt_payload):
        from flask import jsonify
        return jsonify({"error": {"code": "token_revoked", "message": "Token has been revoked.", "details": {}}}), 401
