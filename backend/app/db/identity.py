"""CareLedger domain mappings. Relationships are represented by explicit keys."""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from .base import Base, PublicID, TABLE_OPTIONS, UTCDateTime


class User(Base):
    __tablename__ = "users"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    username_norm = sa.Column(mysql.VARCHAR(64), nullable=False)
    account_role = sa.Column(mysql.VARCHAR(24), nullable=False)
    password_hash = sa.Column(mysql.VARCHAR(255), nullable=False)
    credential_at = sa.Column(UTCDateTime(), nullable=False)
    token_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    is_active = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    state_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    created_at = sa.Column(UTCDateTime(), nullable=False)
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_user_public"),
        sa.UniqueConstraint('username_norm', name="uq_login"),
        sa.CheckConstraint("account_role IN ('ADMIN', 'HOSPITAL_USER', 'HOSPITAL_SERVICE')", name="ck_user_role"),
        sa.CheckConstraint("is_active IN (0, 1)", name="ck_user_active"),
        sa.CheckConstraint("CHAR_LENGTH(username_norm) BETWEEN 1 AND 64 AND username_norm = LOWER(username_norm)", name="ck_login"),
        sa.CheckConstraint("password_hash LIKE '$argon2id$%'", name="ck_password_format"),
        TABLE_OPTIONS,
    )


class Hospital(Base):
    __tablename__ = "hospitals"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    code_norm = sa.Column(mysql.VARCHAR(32), nullable=False)
    display_name = sa.Column(mysql.VARCHAR(96), nullable=False)
    is_active = sa.Column(mysql.TINYINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    state_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    created_at = sa.Column(UTCDateTime(), nullable=False)
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_hospital_public"),
        sa.UniqueConstraint('code_norm', name="uq_hospital_code"),
        sa.CheckConstraint("is_active IN (0, 1)", name="ck_hospital_active"),
        sa.CheckConstraint("CHAR_LENGTH(code_norm) > 0 AND code_norm = UPPER(code_norm)", name="ck_hospital_code"),
        TABLE_OPTIONS,
    )


class HospitalMembership(Base):
    __tablename__ = "hospital_memberships"
    user_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    hospital_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    membership_state = sa.Column(mysql.VARCHAR(16), nullable=False)
    state_version = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, server_default=sa.text("1"))
    created_at = sa.Column(UTCDateTime(), nullable=False)
    updated_at = sa.Column(UTCDateTime(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('user_id'),
        sa.Index("ix_membership_access", 'hospital_id', 'membership_state'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], name="fk_membership_user"),
        sa.ForeignKeyConstraint(['hospital_id'], ['hospitals.id'], name="fk_membership_hospital"),
        sa.CheckConstraint("membership_state IN ('ACTIVE', 'SUSPENDED', 'REVOKED')", name="ck_membership_state"),
        TABLE_OPTIONS,
    )
