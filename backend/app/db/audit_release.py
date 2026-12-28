"""Fail-closed entry point for 0001_n02 -> 0002_audit_ordinal only."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from uuid import UUID

from sqlalchemy import text

from app.db import metadata

DEV = "careledger_pro"
RESTORE = "careledger_restore_t3_dev"
CLEAN = "careledger_pro_audit_t4"
ACCOUNTS = {DEV: "clp_migrate", RESTORE: "clp_restore_dev", CLEAN: "clp_t4_migrate"}
# No live manifest is authorized. Pin a reviewed, one-window manifest in a separate release.
APPROVED_DEVELOPMENT = frozenset()
LOCK = "careledger.audit.release."


@dataclass(frozen=True)
class Manifest:
    database: str
    server_uuid: str
    source_revision: str
    schema_sha256: str
    stream_uuid: str
    boundary: str
    seed: int
    operator: str
    maintenance: bool
    backup_sha256: str
    restored: bool
    expires_utc: int

    def digest(self):
        return sha256(json.dumps(asdict(self), sort_keys=True, separators=(",", ":"),
                                 allow_nan=False).encode()).hexdigest()


def require(condition, reason):
    if not condition:
        raise RuntimeError("Release refused: " + reason)


def origin(db):
    name, account, host_id, port, role = db.exec_driver_sql(
        "SELECT DATABASE(), CURRENT_USER(), @@server_uuid, @@port, CURRENT_ROLE()"
    ).one()
    require(name in ACCOUNTS and account == ACCOUNTS[name] + "@127.0.0.1"
            and port == 3306 and role == "NONE" and db.engine.url.host == "127.0.0.1"
            and db.engine.url.database == name, "target or identity")
    return name, host_id


def inventory(db):
    """Fingerprint the exact pre-cutover DDL excluding volatile next row IDs."""
    tables = db.exec_driver_sql(
        "SELECT table_name, engine FROM information_schema.tables WHERE table_schema=DATABASE()"
    ).all()
    expected = (set(metadata.tables) - {"audit_ordinal_allocator"}) | {"alembic_version"}
    require(set(tables) == {(name, "InnoDB") for name in expected}, "table inventory")
    require(db.exec_driver_sql("SELECT version_num FROM alembic_version").all()
            == [("0001_n02",)], "source revision")
    columns = db.exec_driver_sql(
        "SELECT table_name, column_name FROM information_schema.columns "
        "WHERE table_schema=DATABASE() AND table_name <> 'alembic_version'"
    ).all()
    baseline = {(t, c.name) for t in expected - {"alembic_version"}
                for c in metadata.tables[t].columns
                if (t, c.name) not in {("audit_events", "event_ordinal"), ("audit_events", "is_legacy")}}
    require(len(columns) == 234 and set(columns) == baseline, "partial migration or column drift")
    ddls = []
    for table in sorted(expected):
        ddl = db.exec_driver_sql(f"SHOW CREATE TABLE `{table}`").one()[1]
        ddls.append(re.sub(r" AUTO_INCREMENT=[0-9]+", "", ddl))
    return sha256("\n".join(ddls).encode()).hexdigest()


def validate(manifest, approval, name, host_id, now, backup):
    require(type(manifest) is Manifest and name in ACCOUNTS and manifest.database == name
            and manifest.server_uuid == host_id, "manifest target")
    require(manifest.source_revision == "0001_n02" and manifest.operator == "Nishanth"
            and manifest.maintenance is True and type(manifest.seed) is int and manifest.seed == 0,
            "maintenance, source or allocator")
    require(type(manifest.expires_utc) is int and now < manifest.expires_utc <= now + 3600,
            "authorization window")
    stream = UUID(manifest.stream_uuid)
    require(stream.version == 4 and str(stream) == manifest.stream_uuid, "stream")
    require(approval == manifest.digest() and type(approval) is str, "explicit approval")
    if name == DEV:
        require(approval in APPROVED_DEVELOPMENT and manifest.boundary == "owner-no-external-predecessor",
                "development hold")
    elif name == RESTORE:
        require(manifest.boundary == "independent-restored-experiment", "restore boundary")
    else:
        require(manifest.boundary == "empty-disposable-experiment" and backup is None
                and manifest.backup_sha256 == "" and manifest.restored is False, "clean boundary")
        return
    require(manifest.restored is True and isinstance(backup, Path) and backup.is_file()
            and not backup.is_symlink() and 0 < backup.stat().st_size <= 10_000_000,
            "verified restore required")
    require(sha256(backup.read_bytes()).hexdigest() == manifest.backup_sha256, "backup mismatch")


def authorize(db, attrs):
    name, host_id = origin(db)
    manifest = attrs.get("release")
    now = db.exec_driver_sql("SELECT UNIX_TIMESTAMP()").scalar_one()
    validate(manifest, attrs.get("approval"), name, host_id, now, attrs.get("backup"))
    require(db.scalar(text("SELECT IS_USED_LOCK(:key)=CONNECTION_ID()"),
                      {"key": LOCK + name}) == 1, "maintenance lock")
    require(db.exec_driver_sql(
        "SELECT @@foreign_key_checks, @@unique_checks, @@time_zone, @@transaction_isolation, "
        "@@sql_mode LIKE '%%STRICT_%%'"
    ).one() == (1, 1, "+00:00", "READ-COMMITTED", 1), "session policy")
    require(inventory(db) == manifest.schema_sha256, "schema fingerprint")
    require(db.exec_driver_sql(
        "SELECT EXISTS(SELECT 1 FROM audit_events) OR EXISTS(SELECT 1 FROM audit_checkpoints) "
        "OR EXISTS(SELECT 1 FROM audit_checkpoint_entries) OR EXISTS(SELECT 1 FROM outbox_events "
        "WHERE event_type='AUDIT_CHECKPOINT_COMMITTED') OR EXISTS(SELECT 1 FROM blockchain_transactions)"
    ).scalar_one() == 0, "unresolved history")
    if name == CLEAN:
        for table in sorted(set(metadata.tables) - {"audit_ordinal_allocator"}):
            require(db.exec_driver_sql(f"SELECT 1 FROM `{table}` LIMIT 1").first() is None,
                    "nonempty experiment")
