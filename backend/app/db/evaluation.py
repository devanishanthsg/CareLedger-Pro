"""CareLedger domain mappings. Relationships are represented by explicit keys."""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from .base import Base, Digest, PublicID, TABLE_OPTIONS, UTCDateTime


class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"
    id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=True)
    public_id = sa.Column(PublicID(), nullable=False)
    profile_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    model_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    external_model_hash = sa.Column(Digest(), nullable=True)
    evaluation_scope = sa.Column(mysql.VARCHAR(24), nullable=False)
    hospital_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=True, autoincrement=False)
    dataset_ref = sa.Column(mysql.VARCHAR(96), nullable=False)
    split_ref = sa.Column(mysql.VARCHAR(96), nullable=False)
    experiment_hash = sa.Column(Digest(), nullable=False)
    random_seed = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    sample_count = sa.Column(mysql.INTEGER(unsigned=True), nullable=False, autoincrement=False)
    provenance_ref = sa.Column(mysql.VARCHAR(128), nullable=False)
    evaluated_at = sa.Column(UTCDateTime(), nullable=False)
    import_hash = sa.Column(Digest(), nullable=False)
    __table_args__ = (
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id', name="uq_evaluation_public"),
        sa.Index("ix_eval_model", 'model_id', 'evaluated_at'),
        sa.Index("ix_eval_profile", 'profile_id', 'evaluation_scope'),
        sa.Index("ix_eval_site", 'hospital_id'),
        sa.ForeignKeyConstraint(['model_id'], ['global_models.id'], name="fk_eval_model"),
        sa.ForeignKeyConstraint(['profile_id'], ['training_profiles.id'], name="fk_eval_profile"),
        sa.ForeignKeyConstraint(['hospital_id'], ['hospitals.id'], name="fk_eval_site"),
        sa.CheckConstraint("(evaluation_scope = 'FEDERATED' AND model_id IS NOT NULL AND external_model_hash IS NULL) OR (evaluation_scope IN ('LOCAL_ONLY', 'CENTRALIZED_RESEARCH') AND model_id IS NULL AND external_model_hash IS NOT NULL)", name="ck_eval_scope"),
        sa.CheckConstraint("(evaluation_scope <> 'LOCAL_ONLY' OR hospital_id IS NOT NULL) AND (evaluation_scope <> 'CENTRALIZED_RESEARCH' OR hospital_id IS NULL)", name="ck_eval_site"),
        sa.CheckConstraint("sample_count > 0", name="ck_eval_count"),
        TABLE_OPTIONS,
    )


class EvaluationMetric(Base):
    __tablename__ = "evaluation_metrics"
    run_id = sa.Column(mysql.BIGINT(unsigned=True), nullable=False, autoincrement=False)
    metric_code = sa.Column(mysql.VARCHAR(64), nullable=False)
    metric_value = sa.Column(mysql.DOUBLE(), nullable=True)
    unit_code = sa.Column(mysql.VARCHAR(24), nullable=False)
    undefined_reason = sa.Column(mysql.VARCHAR(40), nullable=True)
    __table_args__ = (
        sa.PrimaryKeyConstraint('run_id', 'metric_code'),
        sa.ForeignKeyConstraint(['run_id'], ['evaluation_runs.id'], name="fk_metric_run"),
        sa.CheckConstraint("(metric_value IS NULL) <> (undefined_reason IS NULL)", name="ck_metric_defined"),
        TABLE_OPTIONS,
    )
