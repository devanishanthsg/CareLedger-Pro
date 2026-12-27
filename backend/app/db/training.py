"""CareLedger domain mappings. Relationships are represented by explicit keys."""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from .base import Base, Digest, PublicID, TABLE_OPTIONS, UTCDateTime


class TrainingProfile(Base):
    __tablename__ = "training_profiles"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    task_code = sa.Column(mysql.VARCHAR(24), nullable=False)
    model_family = sa.Column(mysql.VARCHAR(48), nullable=False)
    feature_version = sa.Column(mysql.VARCHAR(32), nullable=False)
    feature_hash = sa.Column(Digest(), nullable=False)
    feature_ref = sa.Column(mysql.VARCHAR(128), nullable=False)
    config_hash = sa.Column(Digest(), nullable=False)
    config_ref = sa.Column(mysql.VARCHAR(128), nullable=False)
    format_version = sa.Column(mysql.VARCHAR(24), nullable=False)
    approved_by = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    approved_at = sa.Column(UTCDateTime(), nullable=False)
    retired_at = sa.Column(UTCDateTime(), nullable=True)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_profile_public"),
        sa.Index("ix_profile_owner", 'approved_by'),
        sa.ForeignKeyConstraint(['approved_by'], ['users.id'], name="fk_profile_owner"),
        sa.CheckConstraint("task_code IN ('DIABETES', 'HEART_DISEASE', 'READMISSION_30D')", name="ck_profile_task"),
        TABLE_OPTIONS,
    )


class TrainingSession(Base):
    __tablename__ = "training_sessions"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    profile_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    creator_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    required_count = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, server_default=sa.text("3"))
    round_target = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    session_state = sa.Column(mysql.VARCHAR(24), nullable=False)
    resume_state = sa.Column(mysql.VARCHAR(24), nullable=True)
    reason_code = sa.Column(mysql.VARCHAR(48), nullable=True)
    state_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    created_at = sa.Column(UTCDateTime(), nullable=False)
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    started_at = sa.Column(UTCDateTime(), nullable=True)
    finished_at = sa.Column(UTCDateTime(), nullable=True)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_session_public"),
        sa.Index("ix_sessions_profile", 'profile_id'),
        sa.Index("ix_sessions_creator", 'creator_id'),
        sa.Index("ix_sessions_state", 'session_state', 'created_at'),
        sa.ForeignKeyConstraint(['profile_id'], ['training_profiles.id'], name="fk_session_profile"),
        sa.ForeignKeyConstraint(['creator_id'], ['users.id'], name="fk_session_creator"),
        sa.CheckConstraint("session_state IN ('CREATED', 'INITIALIZING', 'ACTIVE', 'BLOCKED', 'CANCEL_REQUESTED', 'COMPLETED', 'FAILED', 'CANCELLED')", name="ck_session_state"),
        sa.CheckConstraint("required_count = 3 AND round_target BETWEEN 1 AND 100", name="ck_session_bounds"),
        sa.CheckConstraint("(session_state = 'BLOCKED' AND resume_state IS NOT NULL AND resume_state IN ('INITIALIZING', 'ACTIVE', 'CANCEL_REQUESTED') AND reason_code IS NOT NULL) OR (session_state <> 'BLOCKED' AND resume_state IS NULL)", name="ck_session_resume"),
        sa.CheckConstraint("session_state <> 'FAILED' OR reason_code IS NOT NULL", name="ck_session_fail"),
        TABLE_OPTIONS,
    )


class SessionHospital(Base):
    __tablename__ = "session_hospitals"
    session_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    hospital_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    slot_no = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, autoincrement=False)
    enrolled_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('session_id', 'hospital_id'),
        sa.UniqueConstraint('session_id', 'slot_no', name="uq_enrollment_slot"),
        sa.Index("ix_enrollment_hospital", 'hospital_id', 'session_id'),
        sa.ForeignKeyConstraint(['session_id'], ['training_sessions.id'], name="fk_enrollment_session"),
        sa.ForeignKeyConstraint(['hospital_id'], ['hospitals.id'], name="fk_enrollment_org"),
        sa.CheckConstraint("slot_no BETWEEN 1 AND 3", name="ck_slot"),
        TABLE_OPTIONS,
    )


class TrainingRound(Base):
    __tablename__ = "training_rounds"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    session_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    round_no = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    attempt_no = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    base_version = sa.Column(mysql.SMALLINT(unsigned=True), nullable=False, autoincrement=False)
    deadline_at = sa.Column(UTCDateTime(), nullable=False)
    expected_count = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, server_default=sa.text("3"))
    accepted_count = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, server_default=sa.text("0"))
    round_state = sa.Column(mysql.VARCHAR(32), nullable=False)
    reason_code = sa.Column(mysql.VARCHAR(48), nullable=True)
    state_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    created_at = sa.Column(UTCDateTime(), nullable=False)
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    finished_at = sa.Column(UTCDateTime(), nullable=True)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_round_public"),
        sa.UniqueConstraint('session_id', 'round_no', 'attempt_no', name="uq_round_attempt"),
        sa.UniqueConstraint('session_id', 'id', name="uq_round_session"),
        sa.Index("ix_round_active", 'session_id', 'round_state'),
        sa.Index("ix_round_due", 'round_state', 'deadline_at'),
        sa.Index("ix_round_base", 'session_id', 'base_version'),
        sa.ForeignKeyConstraint(['session_id'], ['training_sessions.id'], name="fk_round_session"),
        sa.CheckConstraint("round_no > 0 AND attempt_no > 0 AND round_no = base_version + 1", name="ck_round_numbers"),
        sa.CheckConstraint("expected_count = 3 AND accepted_count <= 3", name="ck_round_counts"),
        sa.CheckConstraint("round_state IN ('CREATED', 'COLLECTING_UPDATES', 'FROZEN', 'AGGREGATING', 'PENDING_LEDGER_COMMIT', 'COMMITTED', 'COMPLETED', 'INCOMPLETE', 'FAILED', 'CANCELLED', 'QUARANTINED')", name="ck_round_state"),
        sa.CheckConstraint("round_state NOT IN ('FROZEN', 'AGGREGATING', 'PENDING_LEDGER_COMMIT', 'COMMITTED', 'COMPLETED') OR accepted_count = 3", name="ck_round_full"),
        sa.ForeignKeyConstraint(['session_id', 'base_version'], ['global_models.session_id', 'global_models.model_version'], name="fk_round_base", use_alter=True),
        TABLE_OPTIONS,
    )


class RoundParticipant(Base):
    __tablename__ = "round_participants"
    round_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    hospital_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    session_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    participant_state = sa.Column(mysql.VARCHAR(24), nullable=False)
    state_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    created_at = sa.Column(UTCDateTime(), nullable=False)
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('round_id', 'hospital_id'),
        sa.Index("ix_roster_round", 'session_id', 'round_id'),
        sa.Index("ix_roster_org", 'session_id', 'hospital_id'),
        sa.ForeignKeyConstraint(['session_id', 'round_id'], ['training_rounds.session_id', 'training_rounds.id'], name="fk_roster_round"),
        sa.ForeignKeyConstraint(['session_id', 'hospital_id'], ['session_hospitals.session_id', 'session_hospitals.hospital_id'], name="fk_roster_org"),
        sa.CheckConstraint("participant_state IN ('ELIGIBLE', 'MODEL_RETRIEVED', 'ACCEPTED', 'INCLUDED', 'MISSING', 'FAILED', 'INELIGIBLE')", name="ck_participant"),
        TABLE_OPTIONS,
    )
