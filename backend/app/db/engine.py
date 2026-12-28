"""One lazy connection pool per application lifespan. Never retry writes here."""

from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import Request
from sqlalchemy import URL, create_engine, event, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.db import metadata
from app.db.audit_release import CLEAN

HEAD = "0002_audit_ordinal"
DEV = "careledger_pro"
TEST = "careledger_pro_test"


def database_url(settings: Settings) -> URL:
    if not settings.db_password:
        raise ValueError("Database credentials missing")
    return URL.create(
        "mysql+pymysql", username=settings.db_username,
        password=settings.db_password.get_secret_value(), host=settings.db_host,
        port=settings.db_port, database=settings.db_name,
    )


def make_engine(url: URL) -> Engine:
    allowed = {"clp_runtime": {DEV}, "clp_test": {TEST}, "clp_migrate": {DEV, TEST},
               "clp_t4_reader": {CLEAN}, "clp_t4_test": {CLEAN}}
    if (url.drivername != "mysql+pymysql" or url.host != "127.0.0.1"
            or url.port != 3306 or url.database not in allowed.get(url.username, set())
            or not url.password or url.query):
        raise ValueError("Invalid project database endpoint")
    engine = create_engine(
        url, pool_size=2, max_overflow=0, pool_timeout=2, pool_recycle=900,
        pool_pre_ping=True, isolation_level="READ COMMITTED",
        echo=False, hide_parameters=True,
        connect_args=dict(charset="utf8mb4", collation="utf8mb4_0900_bin",
                          connect_timeout=3, read_timeout=5, write_timeout=5,
                          local_infile=False,
                          **({"ssl": {"check_hostname": False, "verify_mode": False}}
                             if url.database == CLEAN else {})),
    )

    @event.listens_for(engine, "connect")
    def configure(connection, _):
        with connection.cursor() as cursor:
            if url.database == CLEAN:
                cursor.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")
                if not cursor.fetchone()[1]:
                    raise RuntimeError("Encrypted test connection required")
            cursor.execute("SET SESSION time_zone = '+00:00', innodb_lock_wait_timeout = 2, lock_wait_timeout = 4")
            cursor.execute("SELECT DATABASE(), CURRENT_USER(), @@sql_mode, @@foreign_key_checks, @@unique_checks")
            schema, account, modes, fk, uq = cursor.fetchone()
            if (schema != url.database or account != url.username + "@127.0.0.1"
                    or "STRICT_" not in modes or not fk or not uq):
                raise RuntimeError("Unexpected MySQL session policy")
    return engine


class Database:
    def __init__(self, settings: Settings):
        self.engine = make_engine(database_url(settings))
        self.sessions = sessionmaker(self.engine, expire_on_commit=False, close_resets_only=False)

    @contextmanager
    def transaction(self) -> Iterator[Session]:
        # The unit of work owns commit, rollback on failure and final close.
        with self.sessions.begin() as session:
            yield session

    def ready(self) -> bool:
        try:
            with self.engine.connect() as connection:
                version = connection.execute(text("SELECT version_num FROM alembic_version")).scalars().all()
                if version != [HEAD]:
                    return False
                tables = connection.execute(text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE' AND engine = 'InnoDB'"
                )).scalars()
                return set(metadata.tables).issubset(tables)
        except (SQLAlchemyError, RuntimeError, OSError):
            return False

    def dispose(self) -> None:
        self.engine.dispose()


def get_session(request: Request) -> Iterator[Session]:
    """For synchronous services. Explicitly begin a transaction before writing."""
    database = request.app.state.database
    if database is None:
        from app.core.errors import AppError, ErrorCode
        raise AppError(ErrorCode.DEPENDENCY_UNAVAILABLE)
    with database.sessions() as session:
        yield session
