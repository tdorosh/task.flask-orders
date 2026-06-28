import click
from flask.cli import with_appcontext

from apps.auth.services import create_user
from extensions import db


def _create_user(email, password, **flags):
    try:
        user = create_user(email, password, **flags)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    click.echo(f"User {user.email} created")


@click.command("createsuperuser")
@click.option("--email", prompt=True)
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
@with_appcontext
def createsuperuser(email, password):
    _create_user(email, password, is_admin=True)


@click.command("createstaff")
@click.option("--email", prompt=True)
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
@with_appcontext
def createstaff(email, password):
    _create_user(email, password, is_staff=True)
