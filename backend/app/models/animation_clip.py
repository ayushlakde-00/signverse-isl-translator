"""
AnimationClip model.

Metadata for a single animation clip that the frontend avatar (Module 6)
can play. `keyframe_data` stores the actual pose keyframes as JSON
(bone-name -> rotation/position over time) so clips are fully data-driven —
adding a new sign means inserting a row here, not shipping new frontend code.
"""
from backend.app.extensions import db
from backend.app.models.base import TimestampMixin, SerializableMixin


class AnimationClip(db.Model, TimestampMixin, SerializableMixin):
    __tablename__ = "animation_clips"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    duration_ms = db.Column(db.Integer, nullable=False, default=800)
    loopable = db.Column(db.Boolean, nullable=False, default=False)
    keyframe_data = db.Column(db.JSON, nullable=False)
    # e.g. {"bones": {"right_hand": [{"t":0,"rot":[0,0,0]}, {"t":800,"rot":[45,0,90]}], ...}}

    # Relationship back to dictionary entries using this clip
    dictionary_entries = db.relationship("SignDictionaryEntry", backref="animation_clip", lazy="dynamic")

    def __repr__(self):
        return f"<AnimationClip {self.name} ({self.duration_ms}ms)>"
