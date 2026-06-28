from marshmallow import Schema, fields, validate

from extensions import ma
from utils.validators import not_blank

from .models import Product


class CreateProductSchema(Schema):
    title = fields.Str(
        required=True,
        validate=[
            not_blank,
            validate.Length(max=100),
        ],
    )
    price = fields.Decimal(required=True, as_string=True)
    stock = fields.Int(required=True, validate=validate.Range(min=0))


class OutputProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product
        load_instance = False


create_product_schema = CreateProductSchema()
output_product_schema = OutputProductSchema()
