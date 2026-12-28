"""Offline authorization and configuration checks. No real database endpoints."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock
from uuid import uuid4

from alembic import command
from alembic.config import Config
import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.db import audit_release, metadata
from app.db.audit_release import CLEAN, DEV, RESTORE, Manifest, validate
from app.db.engine import database_url, make_engine


@pytest.fixture
def manifest():
    return Manifest(CLEAN, str(uuid4()), "0001_n02", "a" * 64, str(uuid4()),
                    "empty-disposable-experiment", 0, "Nishanth", True, "", False, 600)


def check(m, backup=None):
    validate(m, m.digest(), m.database, m.server_uuid, 100, backup)


def test_isolated_manifests(manifest, tmp_path):
    check(manifest)
    artifact = tmp_path / "synthetic.dpapi"
    artifact.write_bytes(b"opaque synthetic fixture")
    restored = replace(manifest, database=RESTORE, restored=True,
                       boundary="independent-restored-experiment",
                       backup_sha256=sha256(artifact.read_bytes()).hexdigest())
    check(restored, artifact)
    with pytest.raises(RuntimeError, match="development hold"):
        check(replace(restored, database=DEV, boundary="owner-no-external-predecessor"), artifact)
    with pytest.raises(RuntimeError, match="verified restore"):
        check(replace(restored, restored=False), artifact)
    artifact.write_bytes(b"changed fixture")
    with pytest.raises(RuntimeError, match="backup mismatch"):
        check(restored, artifact)


@pytest.mark.parametrize("fields", [
    {"database": "careledger_pro_test"}, {"database": "careledger_restore_t3_test"},
    {"maintenance": False}, {"seed": 1}, {"seed": False}, {"operator": ""},
    {"source_revision": "0002_audit_ordinal"}, {"expires_utc": 100},
    {"expires_utc": 3701}, {"boundary": "unknown"}, {"stream_uuid": "invalid"},
])
def test_reject_manifest(manifest, fields):
    with pytest.raises((ValueError, RuntimeError)):
        check(replace(manifest, **fields))


def test_wrong_host_or_changed_approval(manifest):
    with pytest.raises(RuntimeError, match="target"):
        validate(manifest, manifest.digest(), CLEAN, str(uuid4()), 100, None)
    with pytest.raises(RuntimeError, match="approval"):
        validate(replace(manifest, stream_uuid=str(uuid4())), manifest.digest(),
                 CLEAN, manifest.server_uuid, 100, None)


@pytest.mark.parametrize("operation", [command.stamp, command.upgrade])
def test_unscoped_commands_cannot_open_a_database(operation):
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    with pytest.raises(RuntimeError, match="scoped migration connection"):
        operation(config, "0002_audit_ordinal")


@pytest.mark.parametrize("mode,user,schema", [
    ("development", "clp_t4_test", CLEAN), ("production", "clp_t4_reader", CLEAN),
    ("test", "clp_runtime", CLEAN), ("test", "clp_test", CLEAN),
    ("test", "clp_t4_reader", DEV), ("test", "clp_t4_test", "careledger_pro_test"),
    ("test", "clp_t4_migrate", CLEAN), ("test", "clp_t4_test", RESTORE),
])
def test_cross_target_rejected(mode, user, schema):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_env=mode, db_name=schema, db_username=user)


@pytest.mark.parametrize("user", ["clp_t4_test", "clp_t4_reader"])
def test_isolated_url(user):
    settings = Settings(_env_file=None, app_env="test", db_name=CLEAN,
                        db_username=user, db_password="synthetic")
    url = database_url(settings)
    assert url.database == CLEAN
    for name in (DEV, "careledger_pro_test", RESTORE):
        with pytest.raises(ValueError):
            make_engine(url.set(database=name))


@pytest.fixture
def source(manifest):
    """Synthetic catalog for refusal paths. Real DDL still requires MySQL."""
    tables = (set(metadata.tables) - {"audit_ordinal_allocator"}) | {"alembic_version"}
    columns = [(name, col.name) for name in tables - {"alembic_version"}
               for col in metadata.tables[name].columns
               if col.name not in ("is_legacy", "event_ordinal")]
    records = {
        "SELECT DATABASE()": (CLEAN, "clp_t4_migrate@127.0.0.1", manifest.server_uuid, 3306, "NONE"),
        "SELECT UNIX_TIMESTAMP()": 100,
        "SELECT @@foreign_key_checks": (1, 1, "+00:00", "READ-COMMITTED", 1),
        "SELECT table_name, engine": [(name, "InnoDB") for name in tables],
        "SELECT version_num": [("0001_n02",)],
        "SELECT table_name, column_name": columns,
        "SELECT EXISTS": 0,
        "SELECT 1 FROM": None,
    }

    def execute(sql):
        if sql.startswith("SHOW CREATE TABLE"):
            return Mock(one=lambda: ("fixture", sql))
        value = next(value for key, value in records.items() if sql.startswith(key))
        return Mock(one=lambda: value, all=lambda: value, first=lambda: value,
                    scalar_one=lambda: value)

    db = Mock()
    db.engine.url.host = "127.0.0.1"
    db.engine.url.database = CLEAN
    db.exec_driver_sql.side_effect = execute
    db.scalar.return_value = 1
    approved = replace(manifest, schema_sha256=audit_release.inventory(db))
    return db, records, {"release": approved, "approval": approved.digest()}


def test_release_requires_same_session_lock(source):
    db, _, attrs = source
    audit_release.authorize(db, attrs)
    db.scalar.return_value = None
    with pytest.raises(RuntimeError, match="maintenance lock"):
        audit_release.authorize(db, attrs)


@pytest.mark.parametrize("query,changed,reason", [
    ("SELECT version_num", [("0002_audit_ordinal",)], "source revision"),
    ("SELECT table_name, engine", [], "table inventory"),
    ("SELECT table_name, column_name", [], "column drift"),
    ("SELECT @@foreign_key_checks", (0, 1, "+00:00", "READ-COMMITTED", 1), "session policy"),
    ("SELECT EXISTS", 1, "unresolved history"),
    ("SELECT 1 FROM", (1,), "nonempty experiment"),
])
def test_catalog_and_history_refusals(source, query, changed, reason):
    db, records, attrs = source
    records[query] = changed
    with pytest.raises(RuntimeError, match=reason):
        audit_release.authorize(db, attrs)


def test_partial_ddl_left_by_implicit_commit(source):
    db, records, attrs = source
    records["SELECT table_name, column_name"].append(("audit_events", "event_ordinal"))
    with pytest.raises(RuntimeError, match="partial migration"):
        audit_release.authorize(db, attrs)
    records["SELECT table_name, engine"].append(("audit_ordinal_allocator", "InnoDB"))
    with pytest.raises(RuntimeError, match="table inventory"):
        audit_release.authorize(db, attrs)
