"""
Translation model.

One row per translation request. Doubles as "history" — the History API
(Module 5) simply queries this table filtered/paginated by user, so there's
no separate history table to keep in sync.

Stores every intermediate pipeline artifact (detected language, English
text, gloss, confidence, which gloss engine won) so the frontend can show
"how" a translation was produced and so this data can later train/improve
the rule-based engine.
"""
from backend.app.extensions import db
from backend.app.models.base import TimestampMixin, SerializableMixin


class GlossSource:
    RULE_BASED = "rule_based"
    LLM_ASSISTED = "llm_assisted"
    HYBRID = "hybrid"  # LLM proposed, rule-based validated/blended
    ALL = (RULE_BASED, LLM_ASSISTED, HYBRID)


class Translation(db.Model, TimestampMixin, SerializableMixin):
    __tablename__ = "translations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Pipeline stage 1-2: input + detected language
    input_text = db.Column(db.Text, nullable=False)
    input_language = db.Column(db.String(10), nullable=False)  # en / hi / mr

    # Pipeline stage 3-6: normalized English (post spell/grammar/translate)
    english_text = db.Column(db.Text, nullable=False)

    # Pipeline stage 7-11 output
    gloss_text = db.Column(db.Text, nullable=False)
    gloss_tokens = db.Column(db.JSON, nullable=False, default=list)  # ordered list of gloss tokens
    unknown_words = db.Column(db.JSON, nullable=False, default=list)  # words with no dictionary match (fingerspelled)

    gloss_source = db.Column(db.String(20), nullable=False, default=GlossSource.RULE_BASED)
    confidence_score = db.Column(db.Float, nullable=False, default=0.0)

    # Pipeline stage 12-14: animation
    animation_sequence = db.Column(db.JSON, nullable=True)  # list of {clip_id, duration, blend_ms}

    processing_time_ms = db.Column(db.Integer, nullable=True)

    # Relationships
    feedback_entries = db.relationship(
        "Feedback", backref="translation", lazy="dynamic", cascade="all, delete-orphan"
    )
    favorited_by = db.relationship(
        "Favorite", backref="translation", lazy="dynamic", cascade="all, delete-orphan"
    )

    __table_args__ = (
        db.CheckConstraint("confidence_score >= 0.0 AND confidence_score <= 1.0", name="ck_confidence_range"),
        db.Index("ix_translations_user_created", "user_id", "created_at"),
    )

    def __repr__(self):
        return f"<Translation #{self.id} '{self.input_text[:30]}...'>"
