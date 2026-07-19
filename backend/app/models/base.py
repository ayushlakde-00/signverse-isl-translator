"""
Shared base classes/mixins for all SQLAlchemy models.

Kept separate from `extensions.py` (which will hold the actual `db = SQLAlchemy()`
instance in Module 3) so models can be imported without triggering app factory
side effects during testing/migrations.
"""
from datetime import datetime, timezone
from backend.app.extensions import db


def utcnow():
    """Timezone-aware UTC now — avoids naive-datetime bugs across SQLite/MySQL."""
    return datetime.now(timezone.utc)


class TimestampMixin:
    """Adds created_at / updated_at columns to any model that inherits it."""
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class SerializableMixin:
    """Generic to_dict() so API layers don't hand-roll serialization per model."""

    def to_dict(self, exclude: tuple = ()):
        result = {}
        for column in self.__table__.columns:
            if column.name in exclude:
                continue
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.isoformat()
            result[column.name] = value
        return result
