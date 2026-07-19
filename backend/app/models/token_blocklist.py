"""
TokenBlocklist model.

JWTs are stateless by design, which normally means "logout" can't actually
invalidate a token before it expires. This table closes that gap: on
logout, the token's JTI (JWT ID) is stored here, and Flask-JWT-Extended's
`@jwt.token_in_blocklist_loader` (wired in Module 3) checks it on every
request.
"""
from backend.app.extensions import db
from backend.app.models.base import TimestampMixin


class TokenBlocklist(db.Model, TimestampMixin):
    __tablename__ = "token_blocklist"

    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(36), nullable=False, unique=True, index=True)
    token_type = db.Column(db.String(10), nullable=False)  # "access" or "refresh"
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)

    def __repr__(self):
        return f"<TokenBlocklist jti={self.jti}>"
