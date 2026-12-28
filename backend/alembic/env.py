"""Online only. No database URL, admin credential or logging setup in the ini."""

import os

from alembic import context
from dotenv import dotenv_values
from sqlalchemy import URL, inspect, text

from app.db import metadata
from app.db.engine import DEV, TEST, make_engine


def run():
    if context.is_offline_mode():
        raise RuntimeError("An authenticated local migration connection is required")
    # The isolated test runner supplies a live restricted connection, never a URL.
    isolated = context.config.attributes.get("connection")
    if isolated is not None:
        if isolated.in_transaction() or isolated.engine.url.host != "127.0.0.1":
            raise RuntimeError("Expected a clean loopback connection")
        if isolated.exec_driver_sql("SELECT DATABASE(), CURRENT_USER(), @@port").one() != (
            "careledger_pro_audit_t2", "clp_t2_migrate@127.0.0.1", 3306
        ):
            raise RuntimeError("Unexpected disposable migration account")
        isolated.rollback()
        context.configure(connection=isolated, target_metadata=metadata, transactional_ddl=False)
        with context.begin_transaction():
            context.run_migrations()
        return
    args = context.get_x_argument(as_dictionary=True)
    name = args.get("database")
    if name not in (DEV, TEST):
        raise RuntimeError("Explicit project schema required")
    credentials = dotenv_values(os.environ["CLP_MIGRATION_ENV"], interpolate=False)
    if credentials.get("DB_USERNAME") != "clp_migrate":
        raise RuntimeError("Expected the project migration account")
    engine = make_engine(URL.create(
        "mysql+pymysql", host="127.0.0.1", port=3306, database=name,
        username="clp_migrate", password=credentials["DB_PASSWORD"],
    ))
    try:
        with engine.connect() as conn:
            tables = set(inspect(conn).get_table_names())
            if tables:
                if "alembic_version" not in tables:
                    raise RuntimeError("Unversioned tables found. Inspect partial DDL before retrying.")
                revisions = conn.execute(text("SELECT version_num FROM alembic_version")).all()
                if not revisions and tables != {"alembic_version"}:
                    raise RuntimeError("Partial migration detected. Manual recovery required.")
            conn.rollback()
            context.configure(connection=conn, target_metadata=metadata, compare_type=True,
                              transactional_ddl=False, compare_server_default=True)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


run()
