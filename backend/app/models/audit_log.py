"""
AuditLog model.

Every admin-privileged action (deleting a user, editing the sign dictionary,
reviewing feedback, changing another user's role) is recorded here. Used by
the Admin API/dashboard (Module 5) and referenced in the security section of
the documentation (Module 11).
"""
from backend.app.extensions import db
from backend.app.models.base import TimestampMixin, SerializableMixin


class AuditLog(db.Model, TimestampMixin, SerializableMixin):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action = db.Column(db.String(100), nullable=False)  # e.g. "user.role_changed", "dictionary.entry_added"
    target_type = db.Column(db.String(50), nullable=True)  # e.g. "user", "sign_dictionary", "feedback"
    target_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.JSON, nullable=False, default=dict)
    ip_address = db.Column(db.String(45), nullable=True)  # supports IPv6

    __table_args__ = (
        db.Index("ix_audit_admin_created", "admin_id", "created_at"),
    )

    def __repr__(self):
        return f"<AuditLog {self.action} by admin={self.admin_id}>"
