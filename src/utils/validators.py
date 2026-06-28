from marshmallow import ValidationError


def not_blank(value: str):
    if value.strip() == "":
        raise ValidationError("Field must not be blank.")
