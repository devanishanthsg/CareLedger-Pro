"""CareLedger domain mappings. Relationships are represented by explicit keys."""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from .base import Base, Digest, PublicID, TABLE_OPTIONS, UTCDateTime


class ModelUpdate(Base):
    __tablename__ = "model_updates"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    submission_id = sa.Column(PublicID(), nullable=False)
    round_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    hospital_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    submitted_by = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    artifact_ref = sa.Column(mysql.VARCHAR(128), nullable=False)
    artifact_hash = sa.Column(Digest(), nullable=False)
    artifact_bytes = sa.Column(mysql.INTEGER(unsigned=True), nullable=False, autoincrement=False)
    sample_count = sa.Column(mysql.INTEGER(unsigned=True), nullable=False, autoincrement=False)
    fingerprint = sa.Column(Digest(), nullable=False)
    accepted_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_update_public"),
        sa.UniqueConstraint('round_id', 'hospital_id', name="uq_update_slot"),
        sa.UniqueConstraint('round_id', 'submission_id', name="uq_update_submission"),
        sa.UniqueConstraint('round_id', 'id', name="uq_update_round"),
        sa.Index("ix_update_actor", 'submitted_by'),
        sa.ForeignKeyConstraint(['round_id', 'hospital_id'], ['round_participants.round_id', 'round_participants.hospital_id'], name="fk_update_slot"),
        sa.ForeignKeyConstraint(['submitted_by'], ['users.id'], name="fk_update_actor"),
        sa.CheckConstraint("artifact_bytes BETWEEN 1 AND 16384 AND sample_count BETWEEN 1 AND 10000000", name="ck_update_size"),
        TABLE_OPTIONS,
    )


class GlobalModel(Base):
    __tablename__ = "global_models"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    session_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    model_version = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    producing_round_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    artifact_ref = sa.Column(mysql.VARCHAR(128), nullable=False)
    artifact_hash = sa.Column(Digest(), nullable=False)
    artifact_bytes = sa.Column(mysql.INTEGER(unsigned=True), nullable=False, autoincrement=False)
    model_state = sa.Column(mysql.VARCHAR(32), nullable=False)
    verification_state = sa.Column(mysql.VARCHAR(16), nullable=False)
    verified_at = sa.Column(UTCDateTime(), nullable=True)
    reason_code = sa.Column(mysql.VARCHAR(48), nullable=True)
    state_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    created_at = sa.Column(UTCDateTime(), nullable=False)
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_model_public"),
        sa.UniqueConstraint('session_id', 'model_version', name="uq_model_version"),
        sa.UniqueConstraint('producing_round_id', name="uq_model_producer"),
        sa.Index("ix_model_round", 'session_id', 'producing_round_id'),
        sa.Index("ix_model_latest", 'session_id', 'model_state', 'model_version'),
        sa.ForeignKeyConstraint(['session_id'], ['training_sessions.id'], name="fk_model_session"),
        sa.ForeignKeyConstraint(['session_id', 'producing_round_id'], ['training_rounds.session_id', 'training_rounds.id'], name="fk_model_round"),
        sa.CheckConstraint("(model_version = 0 AND producing_round_id IS NULL) OR (model_version > 0 AND producing_round_id IS NOT NULL)", name="ck_model_origin"),
        sa.CheckConstraint("artifact_bytes BETWEEN 1 AND 16384", name="ck_model_size"),
        sa.CheckConstraint("model_state IN ('CANDIDATE', 'PENDING_LEDGER_COMMIT', 'COMMITTED', 'AVAILABLE', 'QUARANTINED', 'FAILED', 'RETIRED')", name="ck_model_state"),
        sa.CheckConstraint("verification_state IN ('UNCHECKED', 'VERIFIED', 'MISMATCH', 'MISSING')", name="ck_model_verification"),
        sa.CheckConstraint("model_state <> 'AVAILABLE' OR (verification_state = 'VERIFIED' AND verified_at IS NOT NULL)", name="ck_model_verified"),
        TABLE_OPTIONS,
    )


class RoundManifest(Base):
    __tablename__ = "round_manifests"
    round_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    manifest_version = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    entry_count = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, server_default=sa.text("3"))
    manifest_hash = sa.Column(Digest(), nullable=False)
    manifest_ref = sa.Column(mysql.VARCHAR(128), nullable=False)
    tree_root = sa.Column(Digest(), nullable=False)
    bound_root = sa.Column(Digest(), nullable=False)
    frozen_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('round_id'),
        sa.ForeignKeyConstraint(['round_id'], ['training_rounds.id'], name="fk_manifest_round"),
        sa.CheckConstraint("entry_count = 3 AND manifest_version > 0", name="ck_manifest_count"),
        TABLE_OPTIONS,
    )


class RoundManifestEntry(Base):
    __tablename__ = "round_manifest_entries"
    round_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    leaf_position = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, autoincrement=False)
    update_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    leaf_digest = sa.Column(Digest(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('round_id', 'leaf_position'),
        sa.UniqueConstraint('update_id', name="uq_entry_update"),
        sa.Index("ix_entry_round", 'round_id', 'update_id'),
        sa.ForeignKeyConstraint(['round_id'], ['round_manifests.round_id'], name="fk_entry_manifest"),
        sa.ForeignKeyConstraint(['round_id', 'update_id'], ['model_updates.round_id', 'model_updates.id'], name="fk_entry_input"),
        sa.CheckConstraint("leaf_position < 3", name="ck_leaf_position"),
        TABLE_OPTIONS,
    )


class MerkleProof(Base):
    __tablename__ = "merkle_proofs"
    update_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    proof_version = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    path_bytes = sa.Column(mysql.VARBINARY(264), nullable=False)
    created_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('update_id', 'proof_version'),
        sa.ForeignKeyConstraint(['update_id'], ['round_manifest_entries.update_id'], name="fk_proof_entry"),
        sa.CheckConstraint("proof_version > 0 AND OCTET_LENGTH(path_bytes) BETWEEN 33 AND 264 AND MOD(OCTET_LENGTH(path_bytes), 33) = 0", name="ck_proof_path"),
        TABLE_OPTIONS,
    )
