"""
SignDictionaryEntry model.

The authoritative ISL vocabulary: maps a gloss token (e.g. "HOSPITAL",
"WHERE", "THANK-YOU") to a category and to the animation clip that renders
it. The gloss engine (Module 4) checks every generated token against this
table; unmatched tokens fall back to fingerspelling (letter-by-letter clips
from the `category='alphabet'` rows).
"""
from backend.app.extensions import db
from backend.app.models.base import TimestampMixin, SerializableMixin


class SignCategory:
    ALPHABET = "alphabet"
    NUMBER = "number"
    GREETING = "greeting"
    EDUCATION = "education"
    HEALTHCARE = "healthcare"
    GOVERNMENT = "government"
    EMERGENCY = "emergency"
    TRANSPORTATION = "transportation"
    SHOPPING = "shopping"
    FOOD = "food"
    DAILY_CONVERSATION = "daily_conversation"
    QUESTION = "question"
    COMMAND = "command"
    COMMON_SENTENCE = "common_sentence"
    ALL = (
        ALPHABET, NUMBER, GREETING, EDUCATION, HEALTHCARE, GOVERNMENT, EMERGENCY,
        TRANSPORTATION, SHOPPING, FOOD, DAILY_CONVERSATION, QUESTION, COMMAND,
        COMMON_SENTENCE,
    )


class SignDictionaryEntry(db.Model, TimestampMixin, SerializableMixin):
    __tablename__ = "sign_dictionary"

    id = db.Column(db.Integer, primary_key=True)
    gloss_token = db.Column(db.String(100), unique=True, nullable=False, index=True)
    category = db.Column(db.String(30), nullable=False, index=True)
    animation_clip_id = db.Column(
        db.Integer, db.ForeignKey("animation_clips.id", ondelete="RESTRICT"), nullable=False
    )
    description = db.Column(db.String(255), nullable=True)
    synonyms = db.Column(db.JSON, nullable=False, default=list)  # alternate English words mapping to this gloss

    __table_args__ = (
        db.CheckConstraint(
            "category IN ('alphabet','number','greeting','education','healthcare','government',"
            "'emergency','transportation','shopping','food','daily_conversation','question',"
            "'command','common_sentence')",
            name="ck_sign_category_valid",
        ),
    )

    def __repr__(self):
        return f"<SignDictionaryEntry {self.gloss_token} ({self.category})>"
