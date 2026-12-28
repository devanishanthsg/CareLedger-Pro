"""CareLedger domain mappings. Relationships are represented by explicit keys."""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from .base import Base, Digest, PublicID, TABLE_OPTIONS, UTCDateTime


class IdempotencyRecord(Base):
    __tablename__ = "idempotency_records"
    principal_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    operation_code = sa.Column(mysql.VARCHAR(48), nullable=False)
    command_key = sa.Column(PublicID(), nullable=False)
    fingerprint = sa.Column(Digest(), nullable=False)
    resource_kind = sa.Column(mysql.VARCHAR(32), nullable=False)
    resource_uuid = sa.Column(PublicID(), nullable=False)
    outcome_code = sa.Column(mysql.VARCHAR(40), nullable=False)
    result_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    http_status = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    created_at = sa.Column(UTCDateTime(), nullable=False)
    completed_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('principal_id', 'operation_code', 'command_key'),
        sa.ForeignKeyConstraint(['principal_id'], ['users.id'], name="fk_receipt_actor"),
        sa.CheckConstraint("http_status BETWEEN 200 AND 299 AND completed_at >= created_at", name="ck_receipt_success"),
        TABLE_OPTIONS,
    )


class AuditEvent(Base):
    __tablename__ = "audit_events"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    schema_version = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    event_type = sa.Column(mysql.VARCHAR(48), nullable=False)
    actor_kind = sa.Column(mysql.VARCHAR(16), nullable=False)
    actor_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    hospital_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    resource_kind = sa.Column(mysql.VARCHAR(32), nullable=True)
    resource_uuid = sa.Column(PublicID(), nullable=True)
    outcome_code = sa.Column(mysql.VARCHAR(32), nullable=False)
    reason_code = sa.Column(mysql.VARCHAR(48), nullable=True)
    occurred_at = sa.Column(UTCDateTime(), nullable=False)
    request_id = sa.Column(PublicID(), nullable=False)
    metadata_bytes = sa.Column(mysql.VARBINARY(1024), nullable=False)
    event_digest = sa.Column(Digest(), nullable=False)
    event_ordinal = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    is_legacy = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, server_default=sa.text("0"))
    __table_args__ = (
        sa.UniqueConstraint('event_ordinal', name="uq_audit_ordinal"),
        sa.CheckConstraint("(is_legacy = 1 AND event_ordinal IS NULL) OR (is_legacy = 0 AND event_ordinal IS NOT NULL AND event_ordinal BETWEEN 1 AND 9007199254740991 AND MOD(MICROSECOND(occurred_at), 1000) = 0)", name="ck_audit_ordinal"),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_audit_public"),
        sa.Index("ix_audit_actor", 'actor_id', 'occurred_at'),
        sa.Index("ix_audit_org", 'hospital_id', 'occurred_at'),
        sa.Index("ix_audit_resource", 'resource_kind', 'resource_uuid', 'occurred_at'),
        sa.Index("ix_audit_time", 'occurred_at'),
        sa.ForeignKeyConstraint(['actor_id'], ['users.id'], name="fk_audit_actor"),
        sa.ForeignKeyConstraint(['hospital_id'], ['hospitals.id'], name="fk_audit_org"),
        sa.CheckConstraint("(actor_kind = 'SYSTEM' AND actor_id IS NULL) OR (actor_kind IN ('ADMIN', 'HOSPITAL_USER', 'HOSPITAL_SERVICE') AND actor_id IS NOT NULL)", name="ck_audit_actor"),
        sa.CheckConstraint("(resource_kind IS NULL) = (resource_uuid IS NULL)", name="ck_audit_resource"),
        TABLE_OPTIONS,
    )


class AuditOrdinalAllocator(Base):
    __tablename__ = "audit_ordinal_allocator"
    stream_id = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, autoincrement=False)
    last_ordinal = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('stream_id'),
        sa.CheckConstraint("stream_id = 1", name="ck_allocator_stream"),
        sa.CheckConstraint("last_ordinal <= 9007199254740991", name="ck_allocator_range"),
        TABLE_OPTIONS,
    )


class AuditCheckpoint(Base):
    __tablename__ = "audit_checkpoints"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    batch_version = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    event_count = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    batch_digest = sa.Column(Digest(), nullable=False)
    created_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_checkpoint_public"),
        sa.CheckConstraint("event_count BETWEEN 1 AND 256", name="ck_batch_count"),
        TABLE_OPTIONS,
    )


class AuditCheckpointEntry(Base):
    __tablename__ = "audit_checkpoint_entries"
    checkpoint_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    ordinal_no = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    audit_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('checkpoint_id', 'ordinal_no'),
        sa.UniqueConstraint('audit_id', name="uq_checkpoint_member"),
        sa.ForeignKeyConstraint(['checkpoint_id'], ['audit_checkpoints.id'], name="fk_batch_owner"),
        sa.ForeignKeyConstraint(['audit_id'], ['audit_events.id'], name="fk_batch_audit"),
        sa.CheckConstraint("ordinal_no < 256", name="ck_checkpoint_ordinal"),
        TABLE_OPTIONS,
    )


class BackgroundJob(Base):
    __tablename__ = "background_jobs"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    operation_key = sa.Column(Digest(), nullable=False)
    job_type = sa.Column(mysql.VARCHAR(40), nullable=False)
    target_kind = sa.Column(mysql.VARCHAR(32), nullable=False)
    target_uuid = sa.Column(PublicID(), nullable=False)
    work_state = sa.Column(mysql.VARCHAR(24), nullable=False)
    result_uuid = sa.Column(PublicID(), nullable=True)
    attempt_count = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, server_default=sa.text("0"))
    max_attempts = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, server_default=sa.text("8"))
    next_attempt_at = sa.Column(UTCDateTime(), nullable=False)
    lease_owner = sa.Column(PublicID(), nullable=True)
    lease_until = sa.Column(UTCDateTime(), nullable=True)
    lease_generation = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("0"))
    reason_code = sa.Column(mysql.VARCHAR(48), nullable=True)
    created_at = sa.Column(UTCDateTime(), nullable=False)
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    completed_at = sa.Column(UTCDateTime(), nullable=True)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_job_public"),
        sa.UniqueConstraint('operation_key', name="uq_job_operation"),
        sa.Index("ix_job_due", 'work_state', 'next_attempt_at'),
        sa.Index("ix_job_expiry", 'work_state', 'lease_until'),
        sa.CheckConstraint("work_state IN ('PENDING', 'CLAIMED', 'RETRY_PENDING', 'SUCCEEDED', 'FAILED')", name="ck_job_state"),
        sa.CheckConstraint("max_attempts > 0 AND attempt_count <= max_attempts", name="ck_job_attempts"),
        sa.CheckConstraint("(work_state = 'CLAIMED' AND lease_owner IS NOT NULL AND lease_until IS NOT NULL) OR (work_state <> 'CLAIMED' AND lease_owner IS NULL AND lease_until IS NULL)", name="ck_job_claim"),
        TABLE_OPTIONS,
    )
