"""
Favorite model — many-to-many join between users and translations they've
starred, with a uniqueness constraint so the same translation can't be
favorited twice by the same user.
"""
from backend.app.extensions import db
from backend.app.models.base import TimestampMixin, SerializableMixin


class Favorite(db.Model, TimestampMixin, SerializableMixin):
    __tablename__ = "favorites"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    translation_id = db.Column(
        db.Integer, db.ForeignKey("translations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    label = db.Column(db.String(100), nullable=True)  # optional user-given nickname

    __table_args__ = (
        db.UniqueConstraint("user_id", "translation_id", name="uq_user_translation_favorite"),
    )

    def __repr__(self):
        return f"<Favorite user={self.user_id} translation={self.translation_id}>"
