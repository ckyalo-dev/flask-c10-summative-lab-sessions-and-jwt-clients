"""Marshmallow schemas for validation and serialization."""
from marshmallow import Schema, ValidationError, fields, validate, validates_schema

CATEGORIES = ["food", "transport", "rent", "utilities", "school", "other"]


def not_blank(value):
    if not value.strip():
        raise ValidationError("Cannot be blank.")


def fits_bcrypt(value):
    # bcrypt only accepts up to 72 bytes.
    if len(value.encode("utf-8")) > 72:
        raise ValidationError("Must be at most 72 bytes.")


class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True, validate=[validate.Length(min=3, max=30), validate.Regexp(r"^\S+$", error="No spaces allowed.")])
    password = fields.Str(
        required=True, load_only=True, validate=[validate.Length(min=6), fits_bcrypt]
    )
    password_confirmation = fields.Str(required=True, load_only=True)

    @validates_schema
    def passwords_match(self, data, **kwargs):
        if data.get("password") != data.get("password_confirmation"):
            raise ValidationError("Passwords do not match.", "password_confirmation")


class ExpenseSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=[validate.Length(max=100), not_blank])
    amount = fields.Float(required=True, validate=validate.Range(min=0, min_inclusive=False))
    category = fields.Str(required=True, validate=validate.OneOf(CATEGORIES))
    spent_on = fields.Date()
    user_id = fields.Int(dump_only=True)


def error_list(err):
    """Flatten errors into the list of strings the provided client displays."""
    return [
        f"{field}: {message}"
        for field, messages in err.messages.items()
        for message in messages
    ]
