import os

import pytest
from flask_migrate import upgrade

from app import create_app
from extensions import db as _db

from .fixtures import *  # noqa: F403


@pytest.fixture(scope="session")
def app():
    test_db_url = os.getenv("TEST_DATABASE_URL")

    if test_db_url:
        os.environ["DATABASE_URL"] = test_db_url

    app = create_app()
    app.config["TESTING"] = True

    return app


@pytest.fixture(scope="session")
def db(app):
    with app.app_context():
        upgrade()
        _db.session.remove()
        yield _db


@pytest.fixture(autouse=True)
def db_session(app, db, monkeypatch):
    with app.app_context():
        db.session.remove()

        connection = db.engine.connect()
        transaction = connection.begin()

        monkeypatch.setattr(
            "flask_sqlalchemy.session.Session.get_bind",
            lambda self, mapper=None, clause=None, bind=None, **kwargs: connection,
        )

        db.session.configure(join_transaction_mode="create_savepoint")

        try:
            yield db.session
        finally:
            db.session.remove()

            if transaction.is_active:
                transaction.rollback()

            connection.close()
