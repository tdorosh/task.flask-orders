from marshmallow import fields, validate

from extensions import ma


class OrderItemSchema(ma.Schema):
    id = fields.Int()
    product_id = fields.Int()
    quantity = fields.Int()
    price = fields.Decimal(as_string=True)
    total = fields.Function(lambda item: str(item.domain.total))


class OrderSchema(ma.Schema):
    id = fields.Int()
    client_id = fields.Int()
    status = fields.Function(lambda order: order.status.value)
    created_at = fields.DateTime()
    items = fields.List(fields.Nested(OrderItemSchema))
    total = fields.Function(lambda order: str(order.domain.total))


class OrderItemInputSchema(ma.Schema):
    product_id = fields.Int(required=True)
    quantity = fields.Int(required=True, validate=validate.Range(min=1))


class OrderInputSchema(ma.Schema):
    items = fields.List(
        fields.Nested(OrderItemInputSchema),
        required=True,
        validate=validate.Length(min=1),
    )


order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)
order_input_schema = OrderInputSchema()
