import httpx
import pytest
import sqlalchemy as sa

from app.db import metadata
from app.db.engine import Database
from app.main import create_app

pytestmark = pytest.mark.mysql


def check_table(conn, inspector, table):
    name = table.name
    columns = conn.execute(sa.text("""
        SELECT column_name, column_type, is_nullable, column_default, extra, collation_name
        FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name=:name
        ORDER BY ordinal_position
    """), {"name": name}).all()
    assert len(columns) == len(table.columns)
    for actual, col in zip(columns, table.columns, strict=True):
        kind = col.type.compile(dialect=conn.dialect).lower().replace("integer", "int")
        default = str(col.server_default.arg) if col.server_default is not None else None
        assert tuple(actual) == (
            col.name, kind, "YES" if col.nullable else "NO", default,
            "auto_increment" if col.autoincrement is True else "",
            "utf8mb4_0900_bin" if kind.startswith("varchar") else None,
        ), (name, col.name)

    assert inspector.get_pk_constraint(name)["constrained_columns"] == table.primary_key.columns.keys()
    expected = {k.name: (isinstance(k, sa.UniqueConstraint), k.columns.keys())
                for k in table.constraints | table.indexes
                if isinstance(k, (sa.UniqueConstraint, sa.Index))}
    actual = {k["name"]: (bool(k["unique"]), k["column_names"])
              for k in inspector.get_indexes(name)}
    assert actual == expected, name
    fk = inspector.get_foreign_keys(name)
    assert {k["name"]: (k["constrained_columns"], k["referred_table"], k["referred_columns"])
            for k in fk} == {
                k.name: (k.columns.keys(), k.referred_table.name, [e.column.name for e in k.elements])
                for k in table.foreign_key_constraints}
    assert all(k["options"].get("ondelete", "RESTRICT") in ("RESTRICT", "NO ACTION") for k in fk)
    checks = {k.name for k in table.constraints if isinstance(k, sa.CheckConstraint)}
    enabled = conn.execute(sa.text("""
        SELECT constraint_name FROM information_schema.table_constraints
        WHERE table_schema=DATABASE() AND table_name=:name
        AND constraint_type='CHECK' AND enforced='YES'
    """), {"name": name}).scalars()
    assert set(enabled) == checks
    # Identifier comes only from the static mapping.
    ddl = conn.exec_driver_sql(f"SHOW CREATE TABLE `{name}`").one()[1]
    assert "ENGINE=InnoDB" in ddl and "DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin" in ddl
    assert ddl.count(" CHECK (") == len(checks)


@pytest.mark.parametrize("development", [False, True])
def test_physical_schema(runtime, db, development):
    target = Database(runtime) if development else db
    try:
        assert target.ready()
        with target.engine.connect() as conn:
            assert conn.exec_driver_sql("SELECT @@time_zone, @@transaction_isolation").one() == (
                "+00:00", "READ-COMMITTED")
            inspector = sa.inspect(conn)
            assert set(inspector.get_table_names()) == set(metadata.tables) | {"alembic_version"}
            for table in metadata.tables.values():
                check_table(conn, inspector, table)
    finally:
        if development:
            target.dispose()


@pytest.mark.anyio
async def test_api_runtime_and_pool_exhaustion(runtime, monkeypatch):
    app = create_app(runtime)
    async with app.router.lifespan_context(app):
        engine = app.state.database.engine
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as client:
            async def probe(code, state):
                assert (await client.get("/api/v1/health")).json() == {"status": "UP"}
                response = await client.get("/api/v1/health/ready")
                assert response.status_code == code
                assert response.json() == dict(status=state, core_api="READY" if code == 200 else state,
                                               training="TEMPORARILY_UNAVAILABLE")

            await probe(200, "DEGRADED")
            with monkeypatch.context() as patch:
                patch.setattr("app.db.engine.HEAD", "future_revision")
                await probe(503, "NOT_READY")
            with engine.connect(), engine.connect():
                await probe(503, "NOT_READY")
            await probe(200, "DEGRADED")
            assert engine.pool.checkedout() == 0
    assert app.state.database is None
