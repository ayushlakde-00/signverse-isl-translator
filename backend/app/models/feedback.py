"""
Feedback model.

Implements the feedback-learning loop: after each translation, the user can
approve/reject, suggest a corrected gloss, report a missing sign or an
animation issue, and leave a comment. All of it is stored so a future
training/rules-refinement pass (outside the scope of a live request) can
consume it.
"""
from backend.app.extensions import db
from backend.app.models.base import TimestampMixin, SerializableMixin


class Feedback(db.Model, TimestampMixin, SerializableMixin):
    __tablename__ = "feedback"

    id = db.Column(db.Integer, primary_key=True)
    translation_id = db.Column(
        db.Integer, db.ForeignKey("translations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    is_correct = db.Column(db.Boolean, nullable=True)  # null = not yet answered / neutral
    corrected_gloss = db.Column(db.Text, nullable=True)
    missing_sign_word = db.Column(db.String(100), nullable=True)
    reported_animation_issue = db.Column(db.Boolean, nullable=False, default=False)
    comment = db.Column(db.Text, nullable=True)

    # Set true once an admin/maintainer has reviewed & actioned this feedback
    reviewed = db.Column(db.Boolean, nullable=False, default=False)

    __table_args__ = (
        db.Index("ix_feedback_translation", "translation_id"),
    )

    def __repr__(self):
        return f"<Feedback #{self.id} translation={self.translation_id} correct={self.is_correct}>"
