"""Guarded audit cutover. MySQL DDL commits independently. Quiesce all writers."""

import sqlalchemy as sa
from alembic import op

revision = "0002_audit_ordinal"
down_revision = "0001_n02"
branch_labels = None
depends_on = None


def _isolated():
    db = op.get_bind()
    identity = db.exec_driver_sql("SELECT DATABASE(), CURRENT_USER()").one()
    if identity != ("careledger_pro_audit_t2", "clp_t2_migrate@127.0.0.1"):
        raise RuntimeError("Operational cutover requires reviewed checkpoint history and approval")
    return db


def upgrade():
    from app.db.audit_release import authorize

    db = op.get_bind()
    attrs = op.get_context().config.attributes
    if db.exec_driver_sql("SELECT DATABASE()").scalar_one() == "careledger_pro_audit_t2":
        _isolated()
        if attrs.get("synthetic_no_prior_ranges") is not True:
            raise RuntimeError("Unresolved historical checkpoint ranges")
    else:
        authorize(db, attrs)
    inspector = sa.inspect(db)
    names = {c["name"] for c in inspector.get_columns("audit_events")}
    if inspector.has_table("audit_ordinal_allocator") or names & {"event_ordinal", "is_legacy"}:
        raise RuntimeError("Partial ordinal migration. Inspect before recovery.")

    # Historical rows inherit 1. Changing just the default leaves their bytes intact.
    op.execute("""ALTER TABLE audit_events
        ADD COLUMN event_ordinal BIGINT UNSIGNED NULL DEFAULT NULL,
        ADD COLUMN is_legacy TINYINT UNSIGNED NOT NULL DEFAULT 1,
        ADD CONSTRAINT uq_audit_ordinal UNIQUE (event_ordinal),
        ADD CONSTRAINT ck_audit_ordinal CHECK ((is_legacy = 1 AND event_ordinal IS NULL) OR (is_legacy = 0 AND event_ordinal IS NOT NULL AND event_ordinal BETWEEN 1 AND 9007199254740991 AND MOD(MICROSECOND(occurred_at), 1000) = 0))""")
    op.execute("ALTER TABLE audit_events ALTER COLUMN is_legacy SET DEFAULT 0")
    op.execute("""CREATE TABLE audit_ordinal_allocator (
    stream_id TINYINT UNSIGNED NOT NULL,
    last_ordinal BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (stream_id),
    CONSTRAINT ck_allocator_stream CHECK (stream_id = 1),
    CONSTRAINT ck_allocator_range CHECK (last_ordinal <= 9007199254740991)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin""")
    op.execute("INSERT INTO audit_ordinal_allocator (stream_id, last_ordinal) VALUES (1, 0)")


def downgrade():
    db = _isolated()
    state = db.exec_driver_sql(
        "SELECT stream_id, last_ordinal FROM audit_ordinal_allocator FOR UPDATE"
    ).all()
    if state != [(1, 0)] or db.exec_driver_sql(
        "SELECT EXISTS(SELECT 1 FROM audit_events WHERE event_ordinal IS NOT NULL OR is_legacy <> 1)"
    ).scalar_one():
        raise RuntimeError("Cannot discard durable ordinal evidence")
    # DDL will release the row lock. Exclusive maintenance is mandatory.
    op.execute("""ALTER TABLE audit_events DROP CHECK ck_audit_ordinal,
        DROP INDEX uq_audit_ordinal, DROP COLUMN is_legacy, DROP COLUMN event_ordinal""")
    op.drop_table("audit_ordinal_allocator")
