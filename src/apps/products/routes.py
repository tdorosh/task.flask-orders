from flask import Blueprint
from flask_jwt_extended import jwt_required

from apps.auth.utils import staff_required
from utils.request import get_json_data
from utils.transaction import transactional

from .dto import CreateProductDTO
from .schemas import create_product_schema, output_product_schema
from .services import create_product_service

products_bp = Blueprint("products", __name__)


@products_bp.route("/", methods=["POST"])
@jwt_required()
@staff_required
@transactional
def create_product():
    data = create_product_schema.load(get_json_data())
    product = create_product_service(CreateProductDTO(**data))
    return output_product_schema.jsonify(product), 201
