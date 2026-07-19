"""
Aggregates every model so:
  1. `from backend.app.models import User, Translation, ...` works cleanly.
  2. Flask-Migrate/Alembic sees all tables when autogenerating migrations
     (SQLAlchemy only registers a model with `db.metadata` once its module
     has been imported at least once).
"""
from backend.app.models.user import User, Role
from backend.app.models.translation import Translation, GlossSource
from backend.app.models.feedback import Feedback
from backend.app.models.favorite import Favorite
from backend.app.models.sign_dictionary import SignDictionaryEntry, SignCategory
from backend.app.models.animation_clip import AnimationClip
from backend.app.models.analytics import AnalyticsEvent, EventType
from backend.app.models.audit_log import AuditLog
from backend.app.models.token_blocklist import TokenBlocklist

__all__ = [
    "User", "Role",
    "Translation", "GlossSource",
    "Feedback",
    "Favorite",
    "SignDictionaryEntry", "SignCategory",
    "AnimationClip",
    "AnalyticsEvent", "EventType",
    "AuditLog",
    "TokenBlocklist",
]
