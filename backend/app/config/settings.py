"""
Configuration classes, selected by FLASK_ENV. All values are read from the
environment (see .env.example) with sane dev-only fallbacks — production
deployments MUST set SECRET_KEY / JWT_SECRET_KEY / DATABASE_URL explicitly
or create_app() will refuse to boot in prod mode (see backend/app/__init__.py).
"""
import os
from datetime import timedelta

basedir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-secret-key")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-only-insecure-jwt-key")

    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.environ.get("JWT_ACCESS_TOKEN_EXPIRES_MINUTES", 30))
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        days=int(os.environ.get("JWT_REFRESH_TOKEN_EXPIRES_DAYS", 7))
    )
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_TYPE = "Bearer"

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(basedir, 'instance', 'isl_dev.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")

    RATELIMIT_DEFAULT = os.environ.get("RATELIMIT_DEFAULT", "200 per hour")
    RATELIMIT_TRANSLATE = os.environ.get("RATELIMIT_TRANSLATE", "30 per minute")
    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")

    SPACY_MODEL = os.environ.get("SPACY_MODEL", "en_core_web_sm")
    TRANSLATION_MODEL_HI_EN = os.environ.get("TRANSLATION_MODEL_HI_EN", "Helsinki-NLP/opus-mt-hi-en")
    TRANSLATION_MODEL_MR_EN = os.environ.get("TRANSLATION_MODEL_MR_EN", "Helsinki-NLP/opus-mt-mr-en")

    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
    GLOSS_CONFIDENCE_THRESHOLD = float(os.environ.get("GLOSS_CONFIDENCE_THRESHOLD", 0.65))

    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

    SWAGGER = {
        "title": "ISL Translator API",
        "uiversion": 3,
        "specs_route": "/api/docs/",
    }

    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=5)
    RATELIMIT_ENABLED = False


class ProductionConfig(Config):
    DEBUG = False

    @classmethod
    def validate(cls):
        """Called explicitly at boot in prod — fail loudly instead of running insecurely."""
        insecure_defaults = {
            "SECRET_KEY": "dev-only-insecure-secret-key",
            "JWT_SECRET_KEY": "dev-only-insecure-jwt-key",
        }
        for key, insecure_value in insecure_defaults.items():
            if getattr(cls, key) == insecure_value:
                raise RuntimeError(
                    f"Refusing to start in production with default {key}. "
                    f"Set a strong {key} in your environment."
                )


CONFIG_BY_NAME = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
