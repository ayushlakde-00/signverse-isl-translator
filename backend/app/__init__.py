"""
Application factory. This is the single place that assembles:
  - configuration (backend/app/config/settings.py)
  - extensions: db, migrate, jwt, cors, limiter (backend/app/extensions.py)
  - JWT callbacks (backend/app/jwt_callbacks.py)
  - blueprints (backend/app/api/*)
  - error handlers (backend/app/utils/error_handlers.py)
  - logging (backend/app/utils/logging_config.py)

Using the factory pattern (rather than a module-level `app = Flask(...)`)
is what lets TestingConfig spin up an isolated in-memory-DB app per test
(Module 10) without any global state leaking between tests.
"""
import os
from flask import Flask, jsonify

from backend.app.config.settings import CONFIG_BY_NAME
from backend.app.extensions import db, migrate, jwt, cors, limiter
from backend.app.jwt_callbacks import register_jwt_callbacks
from backend.app.utils.error_handlers import register_error_handlers
from backend.app.utils.logging_config import configure_logging


def create_app(config_name: str = None) -> Flask:
    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    config_class = CONFIG_BY_NAME.get(config_name, CONFIG_BY_NAME["development"])

    if config_name == "production":
        config_class.validate()

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    os.makedirs(app.instance_path, exist_ok=True)

    # --- Extensions ---
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {
        "origins": app.config["CORS_ORIGINS"],
        "methods": ["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "supports_credentials": False,  # Bearer-token auth only; no cookies to protect/leak
    }})
    limiter.init_app(app)

    register_jwt_callbacks()

    # --- Logging ---
    configure_logging(app)

    # --- Blueprints ---
    from backend.app.api.auth import auth_bp
    from backend.app.api.translation import translation_bp
    from backend.app.api.history import history_bp
    from backend.app.api.favorites import favorites_bp
    from backend.app.api.feedback import feedback_bp
    from backend.app.api.analytics import analytics_bp
    from backend.app.api.settings import settings_bp
    from backend.app.api.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(translation_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(favorites_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(admin_bp)

    # --- Swagger / API docs (http://localhost:5000/api/docs/) ---
    from flasgger import Swagger
    Swagger(app, config={
        "headers": [],
        "specs": [{"endpoint": "apispec", "route": "/api/apispec.json", "rule_filter": lambda rule: True,
                   "model_filter": lambda tag: True}],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/api/docs/",
    })

    # --- Error handlers ---
    register_error_handlers(app)

    # --- Security headers (Module 9) ---
    from backend.app.utils.security_headers import register_security_headers
    register_security_headers(app)

    # --- Health check (used by Docker HEALTHCHECK and uptime monitors) ---
    @app.route("/api/health", methods=["GET"])
    def health_check():
        return jsonify({"status": "ok", "service": "isl-translator-backend"}), 200

    app.logger.info("ISL Translator backend created (env=%s)", config_name)
    return app
