"""Online only. No database URL, admin credential or logging setup in the ini."""

from alembic import context
from sqlalchemy import inspect

from app.db import metadata
from app.db.audit_release import CLEAN, authorize, origin


def run():
    if context.is_offline_mode():
        raise RuntimeError("An authenticated local migration connection is required")
    # The isolated test runner supplies a live restricted connection, never a URL.
    isolated = context.config.attributes.get("connection")
    if isolated is not None:
        if isolated.in_transaction() or isolated.engine.url.host != "127.0.0.1":
            raise RuntimeError("Expected a clean loopback connection")
        identity = isolated.exec_driver_sql("SELECT DATABASE(), CURRENT_USER(), @@port").one()
        if identity != (
            "careledger_pro_audit_t2", "clp_t2_migrate@127.0.0.1", 3306
        ):
            name, _ = origin(isolated)
            if name == CLEAN and "release" not in context.config.attributes:
                if inspect(isolated).get_table_names():
                    raise RuntimeError("Clean baseline requires a new schema")
            else:
                authorize(isolated, context.config.attributes)
        isolated.rollback()
        context.configure(connection=isolated, target_metadata=metadata, transactional_ddl=False)
        with context.begin_transaction():
            context.run_migrations()
        return
    # Do not let an ordinary CLI command (including stamp) bypass the release gate.
    raise RuntimeError("A scoped migration connection and release procedure are required")


run()
