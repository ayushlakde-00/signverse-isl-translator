"""
AnalyticsEvent model.

Lightweight event log the Analytics API (Module 5) aggregates over —
translations per day, language breakdown, confidence trends, most-used
gloss tokens, feedback approval rate, etc. Kept as a generic event table
(type + JSON payload) so new metrics don't require schema changes.
"""
from backend.app.extensions import db
from backend.app.models.base import TimestampMixin, SerializableMixin


class EventType:
    TRANSLATION_CREATED = "translation_created"
    TRANSLATION_FAVORITED = "translation_favorited"
    FEEDBACK_SUBMITTED = "feedback_submitted"
    LOGIN = "login"
    LOGOUT = "logout"
    AVATAR_SETTING_CHANGED = "avatar_setting_changed"
    ALL = (
        TRANSLATION_CREATED, TRANSLATION_FAVORITED, FEEDBACK_SUBMITTED,
        LOGIN, LOGOUT, AVATAR_SETTING_CHANGED,
    )


class AnalyticsEvent(db.Model, TimestampMixin, SerializableMixin):
    __tablename__ = "analytics_events"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    event_type = db.Column(db.String(40), nullable=False, index=True)
    metadata_json = db.Column(db.JSON, nullable=False, default=dict)

    __table_args__ = (
        db.Index("ix_analytics_type_created", "event_type", "created_at"),
    )

    def __repr__(self):
        return f"<AnalyticsEvent {self.event_type} user={self.user_id}>"
