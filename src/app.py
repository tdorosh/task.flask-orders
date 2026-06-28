from flask import Flask

from apps.auth.routes import auth_bp
from apps.clients.routes import clients_bp
from apps.orders.routes import orders_bp
from apps.products.routes import products_bp
from commands.test import test
from commands.user import createstaff, createsuperuser
from config import Config
from extensions import db, jwt, ma, migrate
from utils.error_handlers import register_error_handlers


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    ma.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    app.cli.add_command(createsuperuser)
    app.cli.add_command(createstaff)
    app.cli.add_command(test)

    register_error_handlers(app)

    prefix = app.config["API_PREFIX"]

    app.register_blueprint(auth_bp, url_prefix=f"{prefix}/auth")
    app.register_blueprint(clients_bp, url_prefix=f"{prefix}/clients")
    app.register_blueprint(products_bp, url_prefix=f"{prefix}/products")
    app.register_blueprint(orders_bp, url_prefix=f"{prefix}/orders")

    return app


app = create_app()
