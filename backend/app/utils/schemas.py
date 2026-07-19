"""
Marshmallow schemas for validating incoming auth requests. Kept in
backend/app/utils/ (rather than duplicated per blueprint) since schemas for
other modules (translation, feedback, settings — Module 5) will follow the
same pattern.
"""
import re
from marshmallow import Schema, fields, validate, validates, ValidationError


PASSWORD_RULES = (
    "Password must be at least 8 characters and include at least one letter "
    "and one number."
)


def _validate_password_strength(value):
    if len(value) < 8 or not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
        raise ValidationError(PASSWORD_RULES)


class RegisterSchema(Schema):
    username = fields.String(
        required=True, validate=validate.Length(min=3, max=50)
    )
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)

    @validates("password")
    def validate_password(self, value, **kwargs):
        _validate_password_strength(value)

    @validates("username")
    def validate_username(self, value, **kwargs):
        if not re.match(r"^[A-Za-z0-9_]+$", value):
            raise ValidationError("Username may only contain letters, numbers, and underscores.")


class LoginSchema(Schema):
    # Accept either username or email as the identifier.
    identifier = fields.String(required=True)
    password = fields.String(required=True, load_only=True)


register_schema = RegisterSchema()
login_schema = LoginSchema()


class TranslationInputSchema(Schema):
    input_text = fields.String(required=True, validate=validate.Length(min=1, max=2000))


class FeedbackInputSchema(Schema):
    translation_id = fields.Integer(required=True)
    is_correct = fields.Boolean(required=False, allow_none=True)
    corrected_gloss = fields.String(required=False, allow_none=True, validate=validate.Length(max=2000))
    missing_sign_word = fields.String(required=False, allow_none=True, validate=validate.Length(max=100))
    reported_animation_issue = fields.Boolean(required=False, load_default=False)
    comment = fields.String(required=False, allow_none=True, validate=validate.Length(max=2000))


class FavoriteInputSchema(Schema):
    translation_id = fields.Integer(required=True)
    label = fields.String(required=False, allow_none=True, validate=validate.Length(max=100))


class FavoriteUpdateSchema(Schema):
    label = fields.String(required=True, validate=validate.Length(max=100))


class SettingsUpdateSchema(Schema):
    preferred_input_language = fields.String(required=False, validate=validate.OneOf(["en", "hi", "mr"]))
    ui_theme = fields.String(required=False, validate=validate.OneOf(["light", "dark"]))
    avatar_theme = fields.String(required=False, validate=validate.Length(min=1, max=20))
    avatar_speed = fields.Float(required=False, validate=validate.Range(min=0.25, max=3.0))
    accessibility_options = fields.Dict(required=False)


class AdminUserUpdateSchema(Schema):
    role = fields.String(required=False, validate=validate.OneOf(["user", "admin"]))
    is_active = fields.Boolean(required=False)


class DictionaryEntrySchema(Schema):
    gloss_token = fields.String(required=True, validate=validate.Length(min=1, max=100))
    category = fields.String(required=True, validate=validate.OneOf([
        "alphabet", "number", "greeting", "education", "healthcare", "government",
        "emergency", "transportation", "shopping", "food", "daily_conversation",
        "question", "command", "common_sentence",
    ]))
    animation_clip_id = fields.Integer(required=True)
    description = fields.String(required=False, allow_none=True, validate=validate.Length(max=255))
    synonyms = fields.List(fields.String(), required=False, load_default=list)


translation_input_schema = TranslationInputSchema()
feedback_input_schema = FeedbackInputSchema()
favorite_input_schema = FavoriteInputSchema()
favorite_update_schema = FavoriteUpdateSchema()
settings_update_schema = SettingsUpdateSchema()
admin_user_update_schema = AdminUserUpdateSchema()
dictionary_entry_schema = DictionaryEntrySchema()
