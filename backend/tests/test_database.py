import ast
from contextlib import nullcontext
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
import re
from unittest.mock import Mock
from uuid import UUID, uuid4

import pytest
import sqlalchemy as sa
from pydantic import ValidationError
from sqlalchemy.dialects import mysql

from app.core.config import Settings
from app.db import Base, metadata
from app.db.base import Digest, PublicID, UTCDateTime
from app.db.engine import Database, database_url, make_engine

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("fields", [
    dict(db_host="example.test"), dict(db_port=3307), dict(db_username="root"),
    dict(db_name="other"), dict(db_name="careledger_pro_test"),
    dict(db_username="clp_test"), dict(db_password=" "),
])
def test_database_settings_fail_closed(fields):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **fields)


def test_safe_url_and_lazy_lifecycle():
    marker = "synthetic:@%/ test"
    settings = Settings(_env_file=None, db_password=marker)
    url = database_url(settings)
    assert url.password == marker
    assert marker not in repr(settings) + repr(url) + settings.model_dump_json()
    with pytest.raises(ValueError):
        make_engine(url.update_query_dict({"unix_socket": "invalid"}))
    db = Database(settings)
    pool = db.engine.pool
    assert db.engine.hide_parameters and not db.engine.echo
    assert pool.size() == 2 and pool.checkedout() == 0
    db.dispose()
    assert db.engine.pool is not pool


def test_network_order_and_utc():
    identifier = uuid4()
    assert PublicID().process_bind_param(identifier, None) == identifier.bytes
    assert PublicID().process_result_value(identifier.bytes, None) == identifier
    with pytest.raises(ValueError):
        PublicID().process_bind_param(UUID(int=0), None)
    with pytest.raises(ValueError):
        Digest().process_bind_param(b"x" * 31, None)
    with pytest.raises(ValueError):
        UTCDateTime().process_bind_param(datetime(2026, 1, 1), None)
    moment = datetime(2026, 1, 1, 9, 30, tzinfo=timezone(timedelta(hours=5, minutes=30)))
    assert UTCDateTime().process_bind_param(moment, None) == datetime(2026, 1, 1, 4)
    assert UTCDateTime().process_result_value(datetime(2026, 1, 1, 4), None).tzinfo == UTC


@pytest.mark.anyio
async def test_unconfigured_core_is_not_ready(client):
    assert (await client.get("/api/v1/health")).json() == {"status": "UP"}
    response = await client.get("/api/v1/health/ready")
    assert response.status_code == 503 and response.json()["core_api"] == "NOT_READY"


@pytest.mark.anyio
async def test_driver_failure_is_sanitized_and_pool_disposed(make_app, monkeypatch):
    import httpx

    instance = make_app(db_password="synthetic-value")
    failure = sa.exc.OperationalError("SELECT private", {}, RuntimeError("synthetic-value"))
    async with instance.router.lifespan_context(instance):
        db = instance.state.database
        pool = db.engine.pool
        monkeypatch.setattr(db.engine, "connect", Mock(side_effect=failure))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=instance),
                                     base_url="http://test") as client:
            result = await client.get("/api/v1/health/ready")
            assert result.status_code == 503
            assert "synthetic-value" not in result.text and "SELECT" not in result.text
            assert (await client.get("/api/v1/health")).status_code == 200
    assert instance.state.database is None and db.engine.pool is not pool


def test_t2_readiness_rejects_old_revision():
    db = Database(Settings(_env_file=None, db_password="synthetic"))
    try:
        with pytest.MonkeyPatch.context() as patch:
            connection = Mock()
            connection.execute.return_value.scalars.return_value.all.return_value = ["0001_n02"]
            patch.setattr(db.engine, "connect", lambda: nullcontext(connection))
            assert not db.ready()
            connection.execute.assert_called_once()
    finally:
        db.dispose()


def test_reference_metadata_and_frozen_migration():
    sql = (ROOT.parent / "database/schema.sql").read_text("utf8")
    ddl = [s.strip() for s in re.sub(r"^--.*\n", "", sql, flags=re.M).split(";") if s.strip()]
    rev = ast.parse((ROOT / "alembic/versions/0001_n02.py").read_text("utf8"))
    upgrade = next(s for s in rev.body if getattr(s, "name", None) == "upgrade")
    original = [ast.literal_eval(s.value.args[0]) for s in upgrade.body]
    # Removing only the authorized T2 additions must recover every N02 statement.
    prior = ["\n".join(line for line in stmt.splitlines()
                       if not any(token in line for token in ("event_ordinal", "is_legacy")))
             for stmt in ddl if not stmt.startswith("CREATE TABLE audit_ordinal_allocator ")]
    assert original == prior
    assert len(Base.registry.mappers) == len(metadata.tables) == len(ddl) - 1 == 24
    assert sum(len(t.columns) for t in metadata.tables.values()) == 238
    for statement in ddl[:-1]:
        name = re.match(r"CREATE TABLE (\w+)", statement)[1]
        table = metadata.tables[name]
        lines = [line.strip().rstrip(",") for line in statement.splitlines()[1:-1]]
        if name == "training_rounds":
            lines.append(ddl[-1].split(" ADD ")[1])
        expected = []
        for col in table.columns:
            kind = col.type.compile(dialect=mysql.dialect()).replace("INTEGER", "INT")
            line = f"{col.name} {kind}" + (" NULL DEFAULT NULL" if col.nullable else " NOT NULL")
            if col.autoincrement is True:
                line += " AUTO_INCREMENT"
            if col.server_default is not None:
                line += f" DEFAULT {col.server_default.arg}"
            expected.append(line)
        for key in table.constraints | table.indexes:
            if isinstance(key, sa.CheckConstraint):
                expected.append(f"CONSTRAINT {key.name} CHECK ({key.sqltext})")
                continue
            fields = ", ".join(key.columns.keys())
            if isinstance(key, sa.PrimaryKeyConstraint):
                expected.append(f"PRIMARY KEY ({fields})")
            elif isinstance(key, sa.ForeignKeyConstraint):
                targets = ", ".join(f.column.name for f in key.elements)
                expected.append(f"CONSTRAINT {key.name} FOREIGN KEY ({fields}) REFERENCES "
                                f"{key.referred_table.name} ({targets})")
            elif isinstance(key, sa.UniqueConstraint):
                expected.append(f"CONSTRAINT {key.name} UNIQUE ({fields})")
            else:
                expected.append(f"KEY {key.name} ({fields})")
        assert sorted(expected) == sorted(lines), name
        assert statement.endswith("ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin")
        assert dict(table.dialect_kwargs) == dict(mysql_engine="InnoDB", mysql_charset="utf8mb4",
                                                  mysql_collate="utf8mb4_0900_bin")
