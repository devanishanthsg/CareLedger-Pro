"""CareLedger domain mappings. Relationships are represented by explicit keys."""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from .base import Base, Digest, PublicID, TABLE_OPTIONS, UTCDateTime


class BlockchainSigner(Base):
    __tablename__ = "blockchain_signers"
    chain_id = sa.Column(mysql.VARCHAR(64), nullable=False)
    signer_id = sa.Column(mysql.VARCHAR(64), nullable=False)
    last_confirmed = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    pending_sequence = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    recovery_state = sa.Column(mysql.VARCHAR(16), nullable=False)
    state_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('chain_id', 'signer_id'),
        sa.CheckConstraint("CHAR_LENGTH(chain_id) BETWEEN 1 AND 64 AND OCTET_LENGTH(chain_id) = CHAR_LENGTH(chain_id) AND CHAR_LENGTH(signer_id) BETWEEN 1 AND 64 AND OCTET_LENGTH(signer_id) = CHAR_LENGTH(signer_id)", name="ck_signer_ids"),
        sa.CheckConstraint("recovery_state IN ('READY', 'RESERVED', 'UNKNOWN', 'HALTED')", name="ck_signer_state"),
        sa.CheckConstraint("last_confirmed <= 9007199254740991 AND (pending_sequence IS NULL OR pending_sequence BETWEEN 1 AND 9007199254740991)", name="ck_signer_range"),
        sa.CheckConstraint("(recovery_state = 'READY' AND pending_sequence IS NULL) OR (recovery_state IN ('RESERVED', 'UNKNOWN', 'HALTED') AND pending_sequence IS NOT NULL AND pending_sequence = last_confirmed + 1)", name="ck_signer_slot"),
        TABLE_OPTIONS,
    )


class OutboxEvent(Base):
    __tablename__ = "outbox_events"
    chain_id = sa.Column(mysql.VARCHAR(64), nullable=False)
    event_id = sa.Column(PublicID(), nullable=False)
    event_type = sa.Column(mysql.VARCHAR(32), nullable=False)
    model_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    checkpoint_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    payload_bytes = sa.Column(mysql.VARBINARY(4096), nullable=False)
    payload_digest = sa.Column(Digest(), nullable=False)
    work_state = sa.Column(mysql.VARCHAR(24), nullable=False)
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
        sa.PrimaryKeyConstraint('chain_id', 'event_id'),
        sa.UniqueConstraint('model_id', name="uq_outbox_model"),
        sa.UniqueConstraint('checkpoint_id', name="uq_outbox_batch"),
        sa.Index("ix_intent_due", 'work_state', 'next_attempt_at'),
        sa.Index("ix_intent_expiry", 'work_state', 'lease_until'),
        sa.ForeignKeyConstraint(['model_id'], ['global_models.id'], name="fk_intent_model"),
        sa.ForeignKeyConstraint(['checkpoint_id'], ['audit_checkpoints.id'], name="fk_intent_batch"),
        sa.CheckConstraint("(event_type IN ('SESSION_INITIALIZED', 'ROUND_MODEL_COMMITTED') AND model_id IS NOT NULL AND checkpoint_id IS NULL) OR (event_type = 'AUDIT_CHECKPOINT_COMMITTED' AND checkpoint_id IS NOT NULL AND model_id IS NULL)", name="ck_intent_target"),
        sa.CheckConstraint("CHAR_LENGTH(chain_id) BETWEEN 1 AND 64 AND OCTET_LENGTH(chain_id) = CHAR_LENGTH(chain_id)", name="ck_intent_chain"),
        sa.CheckConstraint("OCTET_LENGTH(payload_bytes) > 0", name="ck_intent_payload"),
        sa.CheckConstraint("work_state IN ('PENDING', 'CLAIMED', 'SUBMITTED', 'OUTCOME_UNKNOWN', 'CONFIRMED', 'RETRY_PENDING', 'FAILED')", name="ck_intent_state"),
        sa.CheckConstraint("max_attempts > 0 AND attempt_count <= max_attempts", name="ck_intent_attempts"),
        sa.CheckConstraint("(work_state = 'CLAIMED' AND lease_owner IS NOT NULL AND lease_until IS NOT NULL) OR (work_state <> 'CLAIMED' AND lease_owner IS NULL AND lease_until IS NULL)", name="ck_intent_claim"),
        TABLE_OPTIONS,
    )


class BlockchainTransaction(Base):
    __tablename__ = "blockchain_transactions"
    chain_id = sa.Column(mysql.VARCHAR(64), nullable=False)
    event_id = sa.Column(PublicID(), nullable=False)
    signer_id = sa.Column(mysql.VARCHAR(64), nullable=False)
    signer_sequence = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    signed_bytes = sa.Column(mysql.VARBINARY(4096), nullable=True)
    transaction_hash = sa.Column(Digest(), nullable=True)
    submission_state = sa.Column(mysql.VARCHAR(24), nullable=False)
    application_code = sa.Column(mysql.INTEGER(unsigned=True), nullable=True, autoincrement=False)
    block_height = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    confirmation_mode = sa.Column(mysql.VARCHAR(24), nullable=True)
    confirmation_bytes = sa.Column(mysql.VARBINARY(4096), nullable=True)
    confirmed_at = sa.Column(UTCDateTime(), nullable=True)
    reason_code = sa.Column(mysql.VARCHAR(48), nullable=True)
    created_at = sa.Column(UTCDateTime(), nullable=False)
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('chain_id', 'event_id'),
        sa.UniqueConstraint('chain_id', 'signer_id', 'signer_sequence', name="uq_tx_sequence"),
        sa.UniqueConstraint('chain_id', 'transaction_hash', name="uq_tx_hash"),
        sa.ForeignKeyConstraint(['chain_id', 'event_id'], ['outbox_events.chain_id', 'outbox_events.event_id'], name="fk_tx_intent"),
        sa.ForeignKeyConstraint(['chain_id', 'signer_id'], ['blockchain_signers.chain_id', 'blockchain_signers.signer_id'], name="fk_tx_signer"),
        sa.CheckConstraint("signer_sequence BETWEEN 1 AND 9007199254740991", name="ck_tx_sequence"),
        sa.CheckConstraint("submission_state IN ('RESERVED', 'SIGNED', 'SUBMITTED', 'OUTCOME_UNKNOWN', 'REJECTED', 'CONFIRMED')", name="ck_tx_state"),
        sa.CheckConstraint("(submission_state = 'RESERVED' AND signed_bytes IS NULL AND transaction_hash IS NULL) OR (submission_state <> 'RESERVED' AND signed_bytes IS NOT NULL AND OCTET_LENGTH(signed_bytes) > 0 AND transaction_hash IS NOT NULL)", name="ck_tx_bytes"),
        sa.CheckConstraint("(submission_state = 'CONFIRMED' AND application_code IS NOT NULL AND application_code = 0 AND block_height IS NOT NULL AND block_height > 0 AND confirmation_mode IS NOT NULL AND confirmation_mode = 'TRUSTED_LOCAL_RPC' AND confirmation_bytes IS NOT NULL AND OCTET_LENGTH(confirmation_bytes) > 0 AND confirmed_at IS NOT NULL) OR (submission_state <> 'CONFIRMED' AND confirmed_at IS NULL)", name="ck_tx_confirm"),
        TABLE_OPTIONS,
    )
