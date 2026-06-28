from flask import Blueprint
from flask_jwt_extended import jwt_required

from apps.auth.utils import get_current_user_id, staff_required
from utils.request import get_json_data
from utils.transaction import transactional

from .dto import CreateClientDTO
from .schemas import become_client_schema, create_client_schema, output_client_schema
from .services import create_client_service

clients_bp = Blueprint("clients", __name__)


@clients_bp.route("/", methods=["POST"])
@jwt_required()
@staff_required
@transactional
def create_client():
    data = create_client_schema.load(get_json_data())
    client = create_client_service(CreateClientDTO(**data))
    return output_client_schema.jsonify(client), 201


@clients_bp.route("/become", methods=["POST"])
@jwt_required()
@transactional
def become_client():
    user_id = get_current_user_id()
    data = become_client_schema.load(get_json_data())
    client = create_client_service(CreateClientDTO(user_id=user_id, **data))
    return output_client_schema.jsonify(client), 201
