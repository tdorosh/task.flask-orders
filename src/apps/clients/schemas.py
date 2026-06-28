from marshmallow import Schema, fields, validate

from extensions import ma
from utils.validators import not_blank

from .models import Client


class ClientBaseSchema(Schema):
    name = fields.Str(
        required=True,
        validate=[
            not_blank,
            validate.Length(max=100),
        ],
    )
    phone = fields.Str(
        required=False,
        allow_none=True,
        validate=[
            not_blank,
            validate.Length(max=20),
        ],
    )


class CreateClientSchema(ClientBaseSchema):
    user_id = fields.Int(required=True)


class BecomeClientSchema(ClientBaseSchema):
    pass


class OutputClientSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Client
        include_fk = True
        load_instance = False


create_client_schema = CreateClientSchema()
become_client_schema = BecomeClientSchema()
output_client_schema = OutputClientSchema()
