"""
Registers global error handlers on the Flask app so every error path —
custom APIError subclasses, Marshmallow validation errors, SQLAlchemy
integrity errors, and generic 404/405/500s — returns the same consistent
JSON shape instead of leaking stack traces or default HTML error pages.
"""
import logging
from flask import jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from backend.app.utils.errors import APIError

logger = logging.getLogger("isl_translator")


def register_error_handlers(app):

    @app.errorhandler(APIError)
    def handle_api_error(err):
        if err.status_code >= 500:
            logger.exception("Unhandled APIError: %s", err.message)
        return jsonify(err.to_dict()), err.status_code

    @app.errorhandler(ValidationError)
    def handle_marshmallow_validation(err):
        response = {
            "error": {
                "code": "validation_error",
                "message": "Request failed validation.",
                "details": err.messages,
            }
        }
        return jsonify(response), 400

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(err):
        from backend.app.extensions import db
        db.session.rollback()
        logger.warning("Database integrity error: %s", str(err.orig))
        response = {
            "error": {
                "code": "conflict",
                "message": "A record with conflicting unique data already exists.",
                "details": {},
            }
        }
        return jsonify(response), 409

    @app.errorhandler(404)
    def handle_404(err):
        return jsonify({
            "error": {"code": "not_found", "message": "The requested resource was not found.", "details": {}}
        }), 404

    @app.errorhandler(405)
    def handle_405(err):
        return jsonify({
            "error": {"code": "method_not_allowed", "message": "This HTTP method is not allowed on this endpoint.", "details": {}}
        }), 405

    @app.errorhandler(429)
    def handle_429(err):
        return jsonify({
            "error": {"code": "rate_limited", "message": "Too many requests. Please slow down.", "details": {}}
        }), 429

    @app.errorhandler(HTTPException)
    def handle_http_exception(err):
        return jsonify({
            "error": {"code": err.name.lower().replace(" ", "_"), "message": err.description, "details": {}}
        }), err.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        logger.exception("Unhandled exception")
        return jsonify({
            "error": {"code": "internal_error", "message": "An unexpected error occurred.", "details": {}}
        }), 500
