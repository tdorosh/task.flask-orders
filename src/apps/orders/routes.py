from flask import Blueprint, g
from flask_jwt_extended import jwt_required

from apps.auth.utils import staff_required
from apps.clients.utils import client_required
from apps.orders.models import Order
from apps.orders.schemas import (
    order_input_schema,
    order_schema,
    orders_schema,
)
from apps.orders.services import order_service
from repositories import order_repo
from utils.pagination import paginate_cursor_by_id
from utils.request import get_json_data
from utils.transaction import transactional

from .dto import OrderItemDTO

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/calculate", methods=["POST"])
@jwt_required()
def calculate_order():
    data = order_input_schema.load(get_json_data())
    items = [OrderItemDTO(**item) for item in data["items"]]
    total = order_service.calculate(items)
    return {"total": str(total)}, 200


@orders_bp.route("/", methods=["POST"])
@jwt_required()
@client_required
@transactional
def create_order():
    data = order_input_schema.load(get_json_data())
    items = [OrderItemDTO(**item) for item in data["items"]]
    order = order_service.place(client_id=g.client.id, items=items)
    return order_schema.jsonify(order), 201


@orders_bp.route("/<int:order_id>/cancel", methods=["POST"])
@jwt_required()
@client_required
@transactional
def cancel_order(order_id: int):
    order = order_service.cancel(order_id=order_id, client_id=g.client.id)
    return order_schema.jsonify(order), 200


@orders_bp.route("/my", methods=["GET"])
@jwt_required()
@client_required
def get_my_orders():
    query = order_repo.get_client_orders_query(g.client.id)

    return paginate_cursor_by_id(
        query=query,
        model=Order,
        schema=orders_schema,
        desc=True,
    )


@orders_bp.route("/client/<int:client_id>", methods=["GET"])
@jwt_required()
@staff_required
def get_client_orders(client_id: int):
    query = order_repo.get_client_orders_query(client_id)

    return paginate_cursor_by_id(
        query=query,
        model=Order,
        schema=orders_schema,
        desc=True,
    )
