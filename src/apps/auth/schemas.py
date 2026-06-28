from marshmallow import Schema, fields, validate

from utils.validators import not_blank


class RegisterSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(
        required=True,
        validate=[
            not_blank,
            validate.Length(min=6),
        ],
    )


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=not_blank)


register_schema = RegisterSchema()
login_schema = LoginSchema()
