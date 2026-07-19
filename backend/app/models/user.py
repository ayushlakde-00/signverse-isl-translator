"""
User model.

Covers authentication (hashed password, role for RBAC), and per-user
preferences (avatar theme/speed, accessibility, dark/light mode) so the
Settings API (Module 5) has somewhere real to read/write.
"""
import bcrypt
from sqlalchemy.orm import validates
from backend.app.extensions import db
from backend.app.models.base import TimestampMixin, SerializableMixin


class Role:
    USER = "user"
    ADMIN = "admin"
    ALL = (USER, ADMIN)


class User(db.Model, TimestampMixin, SerializableMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=Role.USER)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    # Preferences (Settings API, Module 5)
    preferred_input_language = db.Column(db.String(10), nullable=False, default="en")
    ui_theme = db.Column(db.String(10), nullable=False, default="light")  # light/dark
    avatar_theme = db.Column(db.String(20), nullable=False, default="default")
    avatar_speed = db.Column(db.Float, nullable=False, default=1.0)
    accessibility_options = db.Column(db.JSON, nullable=False, default=dict)
    # e.g. {"high_contrast": true, "large_text": true, "reduce_motion": false}

    # Brute-force login protection (Module 9 security hardening)
    failed_login_attempts = db.Column(db.Integer, nullable=False, default=0)
    locked_until = db.Column(db.DateTime(timezone=True), nullable=True)

    # Relationships
    translations = db.relationship(
        "Translation", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    feedback_entries = db.relationship(
        "Feedback", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    favorites = db.relationship(
        "Favorite", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    analytics_events = db.relationship(
        "AnalyticsEvent", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )

    __table_args__ = (
        db.CheckConstraint("avatar_speed >= 0.25 AND avatar_speed <= 3.0", name="ck_avatar_speed_range"),
    )

    @validates("role")
    def validate_role(self, key, value):
        if value not in Role.ALL:
            raise ValueError(f"Invalid role: {value}")
        return value

    def set_password(self, plain_password: str) -> None:
        self.password_hash = bcrypt.hashpw(
            plain_password.encode("utf-8"), bcrypt.gensalt(rounds=12)
        ).decode("utf-8")

    def check_password(self, plain_password: str) -> bool:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    LOCKOUT_THRESHOLD = 5
    LOCKOUT_DURATION_MINUTES = 15

    def is_locked(self) -> bool:
        from datetime import timezone
        from backend.app.models.base import utcnow
        if self.locked_until is None:
            return False
        locked_until = self.locked_until
        if locked_until.tzinfo is None:
            # SQLite doesn't preserve tzinfo on round-trip even for
            # DateTime(timezone=True) columns — normalize to UTC-aware
            # before comparing so this works identically on SQLite (dev)
            # and MySQL (prod).
            locked_until = locked_until.replace(tzinfo=timezone.utc)
        return locked_until > utcnow()

    def register_failed_login(self) -> None:
        from datetime import timedelta
        from backend.app.models.base import utcnow
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= self.LOCKOUT_THRESHOLD:
            self.locked_until = utcnow() + timedelta(minutes=self.LOCKOUT_DURATION_MINUTES)

    def register_successful_login(self) -> None:
        self.failed_login_attempts = 0
        self.locked_until = None

    def to_dict(self, exclude: tuple = ()):
        # Never serialize the password hash, regardless of caller.
        return super().to_dict(exclude=exclude + ("password_hash",))

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"
