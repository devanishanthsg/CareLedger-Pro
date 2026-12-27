"""Explicit opt-in only. Never fall back to a developer's default database."""

import os

import pytest
from dotenv import dotenv_values

from app.core.config import Settings
from app.db.engine import Database, DEV, TEST


def credentials(variable, schema, username):
    values = dotenv_values(os.environ[variable], interpolate=False)
    if (values.get("DB_NAME"), values.get("DB_USERNAME")) != (schema, username):
        pytest.fail("Wrong project credential scope")
    return Settings(_env_file=None, app_env="test", db_name=schema, db_username=username,
                    db_password=values["DB_PASSWORD"])


@pytest.fixture
def runtime():
    return credentials("CLP_RUNTIME_ENV", DEV, "clp_runtime")


@pytest.fixture
def db():
    database = Database(credentials("CLP_TEST_ENV", TEST, "clp_test"))
    try:
        assert database.ready()
        yield database
    finally:
        database.dispose()


@pytest.fixture
def conn(db):
    with db.engine.connect() as connection:
        with connection.begin() as tx:
            try:
                yield connection
            finally:
                tx.rollback()


@pytest.fixture
def anyio_backend():
    return "asyncio"
