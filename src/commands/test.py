import os
import subprocess
import sys

import click
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


def quote_ident(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def assert_test_db(db_name: str):
    if not db_name or "test" not in db_name.lower():
        raise click.ClickException(f"Refusing to manage non-test database: {db_name}")


def get_admin_engine(db_url: str):
    url = make_url(db_url)
    admin_url = url.set(database="postgres")

    return create_engine(admin_url, isolation_level="AUTOCOMMIT")


def create_test_db_if_not_exists(db_url: str):
    url = make_url(db_url)
    db_name = url.database

    assert_test_db(db_name)

    engine = get_admin_engine(db_url)

    try:
        with engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :db"),
                {"db": db_name},
            ).fetchone()

            if exists:
                click.echo(f"Using existing test database: {db_name}")
                return

            click.echo(f"Creating test database: {db_name}")
            conn.exec_driver_sql(f"CREATE DATABASE {quote_ident(db_name)}")
    finally:
        engine.dispose()


def drop_test_db_if_exists(db_url: str):
    url = make_url(db_url)
    db_name = url.database

    assert_test_db(db_name)

    engine = get_admin_engine(db_url)

    try:
        with engine.connect() as conn:
            click.echo(f"Dropping test database: {db_name}")

            conn.execute(
                text(
                    """
                    SELECT pg_terminate_backend(pid)
                    FROM pg_stat_activity
                    WHERE datname = :db
                      AND pid <> pg_backend_pid()
                    """
                ),
                {"db": db_name},
            )

            conn.exec_driver_sql(f"DROP DATABASE IF EXISTS {quote_ident(db_name)}")
    finally:
        engine.dispose()


@click.command(
    "test",
    context_settings={"ignore_unknown_options": True},
)
@click.option(
    "--keepdb", is_flag=True, help="Do not drop the test database after tests."
)
@click.option(
    "--recreate-db",
    is_flag=True,
    help="Drop and recreate the test database before tests.",
)
@click.argument("pytest_args", nargs=-1, type=click.UNPROCESSED)
def test(keepdb, recreate_db, pytest_args):
    env = os.environ.copy()

    test_db_url = env.get("TEST_DATABASE_URL")
    if not test_db_url:
        raise click.ClickException("TEST_DATABASE_URL is not set")

    db_name = make_url(test_db_url).database

    click.echo(f"Test database: {db_name}")

    if recreate_db:
        click.echo("Recreating test database")
        drop_test_db_if_exists(test_db_url)

    create_test_db_if_not_exists(test_db_url)

    env["DATABASE_URL"] = test_db_url

    command = ["uv", "run", "pytest", *pytest_args]
    click.echo(f"Running: {' '.join(command)}")

    try:
        rc = subprocess.call(command, env=env)
    finally:
        if keepdb:
            click.echo(f"Keeping test database: {db_name}")
        else:
            drop_test_db_if_exists(test_db_url)

    sys.exit(rc)
