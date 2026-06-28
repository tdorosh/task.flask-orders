from flask import Blueprint
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    jwt_required,
)

from utils.request import get_json_data
from utils.transaction import transactional

from .schemas import login_schema, register_schema
from .services import authenticate_user_service, register_user_service

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
@transactional
def register():
    data = register_schema.load(get_json_data())
    user = register_user_service(email=data["email"], password=data["password"])

    return {"id": user.id, "email": user.email}, 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = login_schema.load(get_json_data())
    user = authenticate_user_service(email=data["email"], password=data["password"])

    return {
        "access_token": create_access_token(identity=str(user.id)),
        "refresh_token": create_refresh_token(identity=str(user.id)),
    }, 200


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    return {"access_token": create_access_token(identity=get_jwt_identity())}, 200
