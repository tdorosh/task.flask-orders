from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from utils.exceptions import DomainError


def register_error_handlers(app):
    @app.errorhandler(DomainError)
    def handle_domain_error(e):
        return {"error": e.message}, e.code

    @app.errorhandler(ValidationError)
    def handle_validation_error(e):
        return {"error": e.messages}, 400

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(e):
        return {"error": "Data integrity error"}, 400

    @app.errorhandler(HTTPException)
    def handle_http_exception(e):
        return {"error": e.description}, e.code
