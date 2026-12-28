-- T2 structure at 0002_audit_ordinal. Use Alembic for the controlled singleton seed.
-- MySQL 8.4 LTS candidate. Empty selected schema only. No setup or seeding.
-- Default restrictive foreign keys. Guard cross-row rules per docs/transactions.md.
-- Formatting, normalization and strict input lengths are checked before binding.

-- Account and credential metadata.
CREATE TABLE users (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    username_norm VARCHAR(64) NOT NULL,
    account_role VARCHAR(24) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    credential_at DATETIME(6) NOT NULL,
    token_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
    is_active TINYINT UNSIGNED NOT NULL DEFAULT 1,
    state_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_user_public UNIQUE (public_id),
    CONSTRAINT uq_login UNIQUE (username_norm),
    CONSTRAINT ck_user_role CHECK (account_role IN ('ADMIN', 'HOSPITAL_USER', 'HOSPITAL_SERVICE')),
    CONSTRAINT ck_user_active CHECK (is_active IN (0, 1)),
    CONSTRAINT ck_login CHECK (CHAR_LENGTH(username_norm) BETWEEN 1 AND 64 AND username_norm = LOWER(username_norm)),
    CONSTRAINT ck_password_format CHECK (password_hash LIKE '$argon2id$%')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Simulated hospital registry.
CREATE TABLE hospitals (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    code_norm VARCHAR(32) NOT NULL,
    display_name VARCHAR(96) NOT NULL,
    is_active TINYINT UNSIGNED NOT NULL DEFAULT 1,
    state_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_hospital_public UNIQUE (public_id),
    CONSTRAINT uq_hospital_code UNIQUE (code_norm),
    CONSTRAINT ck_hospital_active CHECK (is_active IN (0, 1)),
    CONSTRAINT ck_hospital_code CHECK (CHAR_LENGTH(code_norm) > 0 AND code_norm = UPPER(code_norm))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Permanent principal binding with soft revocation.
CREATE TABLE hospital_memberships (
    user_id BIGINT UNSIGNED NOT NULL,
    hospital_id BIGINT UNSIGNED NOT NULL,
    membership_state VARCHAR(16) NOT NULL,
    state_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    PRIMARY KEY (user_id),
    KEY ix_membership_access (hospital_id, membership_state),
    CONSTRAINT fk_membership_user FOREIGN KEY (user_id) REFERENCES users (id),
    CONSTRAINT fk_membership_hospital FOREIGN KEY (hospital_id) REFERENCES hospitals (id),
    CONSTRAINT ck_membership_state CHECK (membership_state IN ('ACTIVE', 'SUSPENDED', 'REVOKED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Reusable approved snapshot joining feature and training references.
CREATE TABLE training_profiles (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    task_code VARCHAR(24) NOT NULL,
    model_family VARCHAR(48) NOT NULL,
    feature_version VARCHAR(32) NOT NULL,
    feature_hash BINARY(32) NOT NULL,
    feature_ref VARCHAR(128) NOT NULL,
    config_hash BINARY(32) NOT NULL,
    config_ref VARCHAR(128) NOT NULL,
    format_version VARCHAR(24) NOT NULL,
    approved_by BIGINT UNSIGNED NOT NULL,
    approved_at DATETIME(6) NOT NULL,
    retired_at DATETIME(6) NULL DEFAULT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_profile_public UNIQUE (public_id),
    KEY ix_profile_owner (approved_by),
    CONSTRAINT fk_profile_owner FOREIGN KEY (approved_by) REFERENCES users (id),
    CONSTRAINT ck_profile_task CHECK (task_code IN ('DIABETES', 'HEART_DISEASE', 'READMISSION_30D'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- One experiment with a fixed approved profile.
CREATE TABLE training_sessions (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    profile_id BIGINT UNSIGNED NOT NULL,
    creator_id BIGINT UNSIGNED NOT NULL,
    required_count TINYINT UNSIGNED NOT NULL DEFAULT 3,
    round_target SMALLINT UNSIGNED NOT NULL,
    session_state VARCHAR(24) NOT NULL,
    resume_state VARCHAR(24) NULL DEFAULT NULL,
    reason_code VARCHAR(48) NULL DEFAULT NULL,
    state_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    started_at DATETIME(6) NULL DEFAULT NULL,
    finished_at DATETIME(6) NULL DEFAULT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_session_public UNIQUE (public_id),
    KEY ix_sessions_profile (profile_id),
    KEY ix_sessions_creator (creator_id),
    KEY ix_sessions_state (session_state, created_at),
    CONSTRAINT fk_session_profile FOREIGN KEY (profile_id) REFERENCES training_profiles (id),
    CONSTRAINT fk_session_creator FOREIGN KEY (creator_id) REFERENCES users (id),
    CONSTRAINT ck_session_state CHECK (session_state IN ('CREATED', 'INITIALIZING', 'ACTIVE', 'BLOCKED', 'CANCEL_REQUESTED', 'COMPLETED', 'FAILED', 'CANCELLED')),
    CONSTRAINT ck_session_bounds CHECK (required_count = 3 AND round_target BETWEEN 1 AND 100),
    CONSTRAINT ck_session_resume CHECK ((session_state = 'BLOCKED' AND resume_state IS NOT NULL AND resume_state IN ('INITIALIZING', 'ACTIVE', 'CANCEL_REQUESTED') AND reason_code IS NOT NULL) OR (session_state <> 'BLOCKED' AND resume_state IS NULL)),
    CONSTRAINT ck_session_fail CHECK (session_state <> 'FAILED' OR reason_code IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Frozen enrollment with three numbered slots.
CREATE TABLE session_hospitals (
    session_id BIGINT UNSIGNED NOT NULL,
    hospital_id BIGINT UNSIGNED NOT NULL,
    slot_no TINYINT UNSIGNED NOT NULL,
    enrolled_at DATETIME(6) NOT NULL,
    PRIMARY KEY (session_id, hospital_id),
    CONSTRAINT uq_enrollment_slot UNIQUE (session_id, slot_no),
    KEY ix_enrollment_hospital (hospital_id, session_id),
    CONSTRAINT fk_enrollment_session FOREIGN KEY (session_id) REFERENCES training_sessions (id),
    CONSTRAINT fk_enrollment_org FOREIGN KEY (hospital_id) REFERENCES hospitals (id),
    CONSTRAINT ck_slot CHECK (slot_no BETWEEN 1 AND 3)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- One attempt using a specific session model version.
CREATE TABLE training_rounds (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    session_id BIGINT UNSIGNED NOT NULL,
    round_no SMALLINT UNSIGNED NOT NULL,
    attempt_no SMALLINT UNSIGNED NOT NULL DEFAULT 1,
    base_version SMALLINT UNSIGNED NOT NULL,
    deadline_at DATETIME(6) NOT NULL,
    expected_count TINYINT UNSIGNED NOT NULL DEFAULT 3,
    accepted_count TINYINT UNSIGNED NOT NULL DEFAULT 0,
    round_state VARCHAR(32) NOT NULL,
    reason_code VARCHAR(48) NULL DEFAULT NULL,
    state_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    finished_at DATETIME(6) NULL DEFAULT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_round_public UNIQUE (public_id),
    CONSTRAINT uq_round_attempt UNIQUE (session_id, round_no, attempt_no),
    CONSTRAINT uq_round_session UNIQUE (session_id, id),
    KEY ix_round_active (session_id, round_state),
    KEY ix_round_due (round_state, deadline_at),
    KEY ix_round_base (session_id, base_version),
    CONSTRAINT fk_round_session FOREIGN KEY (session_id) REFERENCES training_sessions (id),
    CONSTRAINT ck_round_numbers CHECK (round_no > 0 AND attempt_no > 0 AND round_no = base_version + 1),
    CONSTRAINT ck_round_counts CHECK (expected_count = 3 AND accepted_count <= 3),
    CONSTRAINT ck_round_state CHECK (round_state IN ('CREATED', 'COLLECTING_UPDATES', 'FROZEN', 'AGGREGATING', 'PENDING_LEDGER_COMMIT', 'COMMITTED', 'COMPLETED', 'INCOMPLETE', 'FAILED', 'CANCELLED', 'QUARANTINED')),
    CONSTRAINT ck_round_full CHECK (round_state NOT IN ('FROZEN', 'AGGREGATING', 'PENDING_LEDGER_COMMIT', 'COMMITTED', 'COMPLETED') OR accepted_count = 3)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Round roster constrained to enrolled hospitals.
CREATE TABLE round_participants (
    round_id BIGINT UNSIGNED NOT NULL,
    hospital_id BIGINT UNSIGNED NOT NULL,
    session_id BIGINT UNSIGNED NOT NULL,
    participant_state VARCHAR(24) NOT NULL,
    state_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    PRIMARY KEY (round_id, hospital_id),
    KEY ix_roster_round (session_id, round_id),
    KEY ix_roster_org (session_id, hospital_id),
    CONSTRAINT fk_roster_round FOREIGN KEY (session_id, round_id) REFERENCES training_rounds (session_id, id),
    CONSTRAINT fk_roster_org FOREIGN KEY (session_id, hospital_id) REFERENCES session_hospitals (session_id, hospital_id),
    CONSTRAINT ck_participant CHECK (participant_state IN ('ELIGIBLE', 'MODEL_RETRIEVED', 'ACCEPTED', 'INCLUDED', 'MISSING', 'FAILED', 'INELIGIBLE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Only accepted contributions, with context inherited from the attempt.
-- T07 must validate exact CLM1 length and the approved profile count before insert.
-- Separate uniqueness per hospital and per submission protects all frozen inputs.
CREATE TABLE model_updates (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    submission_id BINARY(16) NOT NULL,
    round_id BIGINT UNSIGNED NOT NULL,
    hospital_id BIGINT UNSIGNED NOT NULL,
    submitted_by BIGINT UNSIGNED NOT NULL,
    artifact_ref VARCHAR(128) NOT NULL,
    artifact_hash BINARY(32) NOT NULL,
    artifact_bytes INT UNSIGNED NOT NULL,
    sample_count INT UNSIGNED NOT NULL,
    fingerprint BINARY(32) NOT NULL,
    accepted_at DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_update_public UNIQUE (public_id),
    CONSTRAINT uq_update_slot UNIQUE (round_id, hospital_id),
    CONSTRAINT uq_update_submission UNIQUE (round_id, submission_id),
    CONSTRAINT uq_update_round UNIQUE (round_id, id),
    KEY ix_update_actor (submitted_by),
    CONSTRAINT fk_update_slot FOREIGN KEY (round_id, hospital_id) REFERENCES round_participants (round_id, hospital_id),
    CONSTRAINT fk_update_actor FOREIGN KEY (submitted_by) REFERENCES users (id),
    CONSTRAINT ck_update_size CHECK (artifact_bytes BETWEEN 1 AND 16384 AND sample_count BETWEEN 1 AND 10000000)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Immutable model lineage with gated distribution.
-- Apply the same CLM1 validation to initial models and every successor.
CREATE TABLE global_models (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    session_id BIGINT UNSIGNED NOT NULL,
    model_version SMALLINT UNSIGNED NOT NULL,
    producing_round_id BIGINT UNSIGNED NULL DEFAULT NULL,
    artifact_ref VARCHAR(128) NOT NULL,
    artifact_hash BINARY(32) NOT NULL,
    artifact_bytes INT UNSIGNED NOT NULL,
    model_state VARCHAR(32) NOT NULL,
    verification_state VARCHAR(16) NOT NULL,
    verified_at DATETIME(6) NULL DEFAULT NULL,
    reason_code VARCHAR(48) NULL DEFAULT NULL,
    state_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_model_public UNIQUE (public_id),
    CONSTRAINT uq_model_version UNIQUE (session_id, model_version),
    CONSTRAINT uq_model_producer UNIQUE (producing_round_id),
    KEY ix_model_round (session_id, producing_round_id),
    KEY ix_model_latest (session_id, model_state, model_version),
    CONSTRAINT fk_model_session FOREIGN KEY (session_id) REFERENCES training_sessions (id),
    CONSTRAINT fk_model_round FOREIGN KEY (session_id, producing_round_id) REFERENCES training_rounds (session_id, id),
    CONSTRAINT ck_model_origin CHECK ((model_version = 0 AND producing_round_id IS NULL) OR (model_version > 0 AND producing_round_id IS NOT NULL)),
    CONSTRAINT ck_model_size CHECK (artifact_bytes BETWEEN 1 AND 16384),
    CONSTRAINT ck_model_state CHECK (model_state IN ('CANDIDATE', 'PENDING_LEDGER_COMMIT', 'COMMITTED', 'AVAILABLE', 'QUARANTINED', 'FAILED', 'RETIRED')),
    CONSTRAINT ck_model_verification CHECK (verification_state IN ('UNCHECKED', 'VERIFIED', 'MISMATCH', 'MISSING')),
    CONSTRAINT ck_model_verified CHECK (model_state <> 'AVAILABLE' OR (verification_state = 'VERIFIED' AND verified_at IS NOT NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- One immutable context-bound freeze per attempt.
CREATE TABLE round_manifests (
    round_id BIGINT UNSIGNED NOT NULL,
    manifest_version SMALLINT UNSIGNED NOT NULL,
    entry_count TINYINT UNSIGNED NOT NULL DEFAULT 3,
    manifest_hash BINARY(32) NOT NULL,
    manifest_ref VARCHAR(128) NOT NULL,
    tree_root BINARY(32) NOT NULL,
    bound_root BINARY(32) NOT NULL,
    frozen_at DATETIME(6) NOT NULL,
    PRIMARY KEY (round_id),
    CONSTRAINT fk_manifest_round FOREIGN KEY (round_id) REFERENCES training_rounds (id),
    CONSTRAINT ck_manifest_count CHECK (entry_count = 3 AND manifest_version > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Ordered aggregation input and leaf evidence.
CREATE TABLE round_manifest_entries (
    round_id BIGINT UNSIGNED NOT NULL,
    leaf_position TINYINT UNSIGNED NOT NULL,
    update_id BIGINT UNSIGNED NOT NULL,
    leaf_digest BINARY(32) NOT NULL,
    PRIMARY KEY (round_id, leaf_position),
    CONSTRAINT uq_entry_update UNIQUE (update_id),
    KEY ix_entry_round (round_id, update_id),
    CONSTRAINT fk_entry_manifest FOREIGN KEY (round_id) REFERENCES round_manifests (round_id),
    CONSTRAINT fk_entry_input FOREIGN KEY (round_id, update_id) REFERENCES model_updates (round_id, id),
    CONSTRAINT ck_leaf_position CHECK (leaf_position < 3)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Bounded proof paths per accepted manifest entry.
CREATE TABLE merkle_proofs (
    update_id BIGINT UNSIGNED NOT NULL,
    proof_version SMALLINT UNSIGNED NOT NULL,
    path_bytes VARBINARY(264) NOT NULL,
    created_at DATETIME(6) NOT NULL,
    PRIMARY KEY (update_id, proof_version),
    CONSTRAINT fk_proof_entry FOREIGN KEY (update_id) REFERENCES round_manifest_entries (update_id),
    CONSTRAINT ck_proof_path CHECK (proof_version > 0 AND OCTET_LENGTH(path_bytes) BETWEEN 33 AND 264 AND MOD(OCTET_LENGTH(path_bytes), 33) = 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Committed command receipts with principal and operation scope.
CREATE TABLE idempotency_records (
    principal_id BIGINT UNSIGNED NOT NULL,
    operation_code VARCHAR(48) NOT NULL,
    command_key BINARY(16) NOT NULL,
    fingerprint BINARY(32) NOT NULL,
    resource_kind VARCHAR(32) NOT NULL,
    resource_uuid BINARY(16) NOT NULL,
    outcome_code VARCHAR(40) NOT NULL,
    result_version BIGINT UNSIGNED NULL DEFAULT NULL,
    http_status SMALLINT UNSIGNED NOT NULL,
    created_at DATETIME(6) NOT NULL,
    completed_at DATETIME(6) NOT NULL,
    PRIMARY KEY (principal_id, operation_code, command_key),
    CONSTRAINT fk_receipt_actor FOREIGN KEY (principal_id) REFERENCES users (id),
    CONSTRAINT ck_receipt_success CHECK (http_status BETWEEN 200 AND 299 AND completed_at >= created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Append-only sanitized operational evidence.
CREATE TABLE audit_events (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    schema_version SMALLINT UNSIGNED NOT NULL,
    event_type VARCHAR(48) NOT NULL,
    actor_kind VARCHAR(16) NOT NULL,
    actor_id BIGINT UNSIGNED NULL DEFAULT NULL,
    hospital_id BIGINT UNSIGNED NULL DEFAULT NULL,
    resource_kind VARCHAR(32) NULL DEFAULT NULL,
    resource_uuid BINARY(16) NULL DEFAULT NULL,
    outcome_code VARCHAR(32) NOT NULL,
    reason_code VARCHAR(48) NULL DEFAULT NULL,
    occurred_at DATETIME(6) NOT NULL,
    request_id BINARY(16) NOT NULL,
    metadata_bytes VARBINARY(1024) NOT NULL,
    event_digest BINARY(32) NOT NULL,
    event_ordinal BIGINT UNSIGNED NULL DEFAULT NULL,
    is_legacy TINYINT UNSIGNED NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    CONSTRAINT uq_audit_ordinal UNIQUE (event_ordinal),
    CONSTRAINT ck_audit_ordinal CHECK ((is_legacy = 1 AND event_ordinal IS NULL) OR (is_legacy = 0 AND event_ordinal IS NOT NULL AND event_ordinal BETWEEN 1 AND 9007199254740991 AND MOD(MICROSECOND(occurred_at), 1000) = 0)),
    CONSTRAINT uq_audit_public UNIQUE (public_id),
    KEY ix_audit_actor (actor_id, occurred_at),
    KEY ix_audit_org (hospital_id, occurred_at),
    KEY ix_audit_resource (resource_kind, resource_uuid, occurred_at),
    KEY ix_audit_time (occurred_at),
    CONSTRAINT fk_audit_actor FOREIGN KEY (actor_id) REFERENCES users (id),
    CONSTRAINT fk_audit_org FOREIGN KEY (hospital_id) REFERENCES hospitals (id),
    CONSTRAINT ck_audit_actor CHECK ((actor_kind = 'SYSTEM' AND actor_id IS NULL) OR (actor_kind IN ('ADMIN', 'HOSPITAL_USER', 'HOSPITAL_SERVICE') AND actor_id IS NOT NULL)),
    CONSTRAINT ck_audit_resource CHECK ((resource_kind IS NULL) = (resource_uuid IS NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- One controlled stream. Never initialize from a row ID or checkpoint position.
CREATE TABLE audit_ordinal_allocator (
    stream_id TINYINT UNSIGNED NOT NULL,
    last_ordinal BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (stream_id),
    CONSTRAINT ck_allocator_stream CHECK (stream_id = 1),
    CONSTRAINT ck_allocator_range CHECK (last_ordinal <= 9007199254740991)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Frozen ordered audit batch, confirmed through its outbox event.
CREATE TABLE audit_checkpoints (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    batch_version SMALLINT UNSIGNED NOT NULL,
    event_count SMALLINT UNSIGNED NOT NULL,
    batch_digest BINARY(32) NOT NULL,
    created_at DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_checkpoint_public UNIQUE (public_id),
    CONSTRAINT ck_batch_count CHECK (event_count BETWEEN 1 AND 256)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Ordered immutable audit membership.
CREATE TABLE audit_checkpoint_entries (
    checkpoint_id BIGINT UNSIGNED NOT NULL,
    ordinal_no SMALLINT UNSIGNED NOT NULL,
    audit_id BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (checkpoint_id, ordinal_no),
    CONSTRAINT uq_checkpoint_member UNIQUE (audit_id),
    CONSTRAINT fk_batch_owner FOREIGN KEY (checkpoint_id) REFERENCES audit_checkpoints (id),
    CONSTRAINT fk_batch_audit FOREIGN KEY (audit_id) REFERENCES audit_events (id),
    CONSTRAINT ck_checkpoint_ordinal CHECK (ordinal_no < 256)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- General preparation, aggregation and reconciliation work.
CREATE TABLE background_jobs (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    operation_key BINARY(32) NOT NULL,
    job_type VARCHAR(40) NOT NULL,
    target_kind VARCHAR(32) NOT NULL,
    target_uuid BINARY(16) NOT NULL,
    work_state VARCHAR(24) NOT NULL,
    result_uuid BINARY(16) NULL DEFAULT NULL,
    attempt_count SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    max_attempts SMALLINT UNSIGNED NOT NULL DEFAULT 8,
    next_attempt_at DATETIME(6) NOT NULL,
    lease_owner BINARY(16) NULL DEFAULT NULL,
    lease_until DATETIME(6) NULL DEFAULT NULL,
    lease_generation BIGINT UNSIGNED NOT NULL DEFAULT 0,
    reason_code VARCHAR(48) NULL DEFAULT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    completed_at DATETIME(6) NULL DEFAULT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_job_public UNIQUE (public_id),
    CONSTRAINT uq_job_operation UNIQUE (operation_key),
    KEY ix_job_due (work_state, next_attempt_at),
    KEY ix_job_expiry (work_state, lease_until),
    CONSTRAINT ck_job_state CHECK (work_state IN ('PENDING', 'CLAIMED', 'RETRY_PENDING', 'SUCCEEDED', 'FAILED')),
    CONSTRAINT ck_job_attempts CHECK (max_attempts > 0 AND attempt_count <= max_attempts),
    CONSTRAINT ck_job_claim CHECK ((work_state = 'CLAIMED' AND lease_owner IS NOT NULL AND lease_until IS NOT NULL) OR (work_state <> 'CLAIMED' AND lease_owner IS NULL AND lease_until IS NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Per-chain signer mutex and trusted sequence cursor.
CREATE TABLE blockchain_signers (
    chain_id VARCHAR(64) NOT NULL,
    signer_id VARCHAR(64) NOT NULL,
    last_confirmed BIGINT UNSIGNED NOT NULL,
    pending_sequence BIGINT UNSIGNED NULL DEFAULT NULL,
    recovery_state VARCHAR(16) NOT NULL,
    state_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
    updated_at DATETIME(6) NOT NULL,
    PRIMARY KEY (chain_id, signer_id),
    CONSTRAINT ck_signer_ids CHECK (CHAR_LENGTH(chain_id) BETWEEN 1 AND 64 AND OCTET_LENGTH(chain_id) = CHAR_LENGTH(chain_id) AND CHAR_LENGTH(signer_id) BETWEEN 1 AND 64 AND OCTET_LENGTH(signer_id) = CHAR_LENGTH(signer_id)),
    CONSTRAINT ck_signer_state CHECK (recovery_state IN ('READY', 'RESERVED', 'UNKNOWN', 'HALTED')),
    CONSTRAINT ck_signer_range CHECK (last_confirmed <= 9007199254740991 AND (pending_sequence IS NULL OR pending_sequence BETWEEN 1 AND 9007199254740991)),
    CONSTRAINT ck_signer_slot CHECK ((recovery_state = 'READY' AND pending_sequence IS NULL) OR (recovery_state IN ('RESERVED', 'UNKNOWN', 'HALTED') AND pending_sequence IS NOT NULL AND pending_sequence = last_confirmed + 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Source of immutable logical ledger intent and delivery state.
-- Payload capacity alone cannot guarantee that the entire signed v1 envelope fits.
CREATE TABLE outbox_events (
    chain_id VARCHAR(64) NOT NULL,
    event_id BINARY(16) NOT NULL,
    event_type VARCHAR(32) NOT NULL,
    model_id BIGINT UNSIGNED NULL DEFAULT NULL,
    checkpoint_id BIGINT UNSIGNED NULL DEFAULT NULL,
    payload_bytes VARBINARY(4096) NOT NULL,
    payload_digest BINARY(32) NOT NULL,
    work_state VARCHAR(24) NOT NULL,
    attempt_count SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    max_attempts SMALLINT UNSIGNED NOT NULL DEFAULT 8,
    next_attempt_at DATETIME(6) NOT NULL,
    lease_owner BINARY(16) NULL DEFAULT NULL,
    lease_until DATETIME(6) NULL DEFAULT NULL,
    lease_generation BIGINT UNSIGNED NOT NULL DEFAULT 0,
    reason_code VARCHAR(48) NULL DEFAULT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    completed_at DATETIME(6) NULL DEFAULT NULL,
    PRIMARY KEY (chain_id, event_id),
    CONSTRAINT uq_outbox_model UNIQUE (model_id),
    CONSTRAINT uq_outbox_batch UNIQUE (checkpoint_id),
    KEY ix_intent_due (work_state, next_attempt_at),
    KEY ix_intent_expiry (work_state, lease_until),
    CONSTRAINT fk_intent_model FOREIGN KEY (model_id) REFERENCES global_models (id),
    CONSTRAINT fk_intent_batch FOREIGN KEY (checkpoint_id) REFERENCES audit_checkpoints (id),
    CONSTRAINT ck_intent_target CHECK ((event_type IN ('SESSION_INITIALIZED', 'ROUND_MODEL_COMMITTED') AND model_id IS NOT NULL AND checkpoint_id IS NULL) OR (event_type = 'AUDIT_CHECKPOINT_COMMITTED' AND checkpoint_id IS NOT NULL AND model_id IS NULL)),
    CONSTRAINT ck_intent_chain CHECK (CHAR_LENGTH(chain_id) BETWEEN 1 AND 64 AND OCTET_LENGTH(chain_id) = CHAR_LENGTH(chain_id)),
    CONSTRAINT ck_intent_payload CHECK (OCTET_LENGTH(payload_bytes) > 0),
    CONSTRAINT ck_intent_state CHECK (work_state IN ('PENDING', 'CLAIMED', 'SUBMITTED', 'OUTCOME_UNKNOWN', 'CONFIRMED', 'RETRY_PENDING', 'FAILED')),
    CONSTRAINT ck_intent_attempts CHECK (max_attempts > 0 AND attempt_count <= max_attempts),
    CONSTRAINT ck_intent_claim CHECK ((work_state = 'CLAIMED' AND lease_owner IS NOT NULL AND lease_until IS NOT NULL) OR (work_state <> 'CLAIMED' AND lease_owner IS NULL AND lease_until IS NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- One ordered signing reservation and resulting evidence per intent.
-- Bound the complete signed envelope including the signature. Evidence is separate.
CREATE TABLE blockchain_transactions (
    chain_id VARCHAR(64) NOT NULL,
    event_id BINARY(16) NOT NULL,
    signer_id VARCHAR(64) NOT NULL,
    signer_sequence BIGINT UNSIGNED NOT NULL,
    signed_bytes VARBINARY(4096) NULL DEFAULT NULL,
    transaction_hash BINARY(32) NULL DEFAULT NULL,
    submission_state VARCHAR(24) NOT NULL,
    application_code INT UNSIGNED NULL DEFAULT NULL,
    block_height BIGINT UNSIGNED NULL DEFAULT NULL,
    confirmation_mode VARCHAR(24) NULL DEFAULT NULL,
    confirmation_bytes VARBINARY(4096) NULL DEFAULT NULL,
    confirmed_at DATETIME(6) NULL DEFAULT NULL,
    reason_code VARCHAR(48) NULL DEFAULT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    PRIMARY KEY (chain_id, event_id),
    CONSTRAINT uq_tx_sequence UNIQUE (chain_id, signer_id, signer_sequence),
    CONSTRAINT uq_tx_hash UNIQUE (chain_id, transaction_hash),
    CONSTRAINT fk_tx_intent FOREIGN KEY (chain_id, event_id) REFERENCES outbox_events (chain_id, event_id),
    CONSTRAINT fk_tx_signer FOREIGN KEY (chain_id, signer_id) REFERENCES blockchain_signers (chain_id, signer_id),
    CONSTRAINT ck_tx_sequence CHECK (signer_sequence BETWEEN 1 AND 9007199254740991),
    CONSTRAINT ck_tx_state CHECK (submission_state IN ('RESERVED', 'SIGNED', 'SUBMITTED', 'OUTCOME_UNKNOWN', 'REJECTED', 'CONFIRMED')),
    CONSTRAINT ck_tx_bytes CHECK ((submission_state = 'RESERVED' AND signed_bytes IS NULL AND transaction_hash IS NULL) OR (submission_state <> 'RESERVED' AND signed_bytes IS NOT NULL AND OCTET_LENGTH(signed_bytes) > 0 AND transaction_hash IS NOT NULL)),
    CONSTRAINT ck_tx_confirm CHECK ((submission_state = 'CONFIRMED' AND application_code IS NOT NULL AND application_code = 0 AND block_height IS NOT NULL AND block_height > 0 AND confirmation_mode IS NOT NULL AND confirmation_mode = 'TRUSTED_LOCAL_RPC' AND confirmation_bytes IS NOT NULL AND OCTET_LENGTH(confirmation_bytes) > 0 AND confirmed_at IS NOT NULL) OR (submission_state <> 'CONFIRMED' AND confirmed_at IS NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Aggregate evaluation provenance for federated and comparison models.
CREATE TABLE evaluation_runs (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    public_id BINARY(16) NOT NULL,
    profile_id BIGINT UNSIGNED NOT NULL,
    model_id BIGINT UNSIGNED NULL DEFAULT NULL,
    external_model_hash BINARY(32) NULL DEFAULT NULL,
    evaluation_scope VARCHAR(24) NOT NULL,
    hospital_id BIGINT UNSIGNED NULL DEFAULT NULL,
    dataset_ref VARCHAR(96) NOT NULL,
    split_ref VARCHAR(96) NOT NULL,
    experiment_hash BINARY(32) NOT NULL,
    random_seed BIGINT UNSIGNED NOT NULL,
    sample_count INT UNSIGNED NOT NULL,
    provenance_ref VARCHAR(128) NOT NULL,
    evaluated_at DATETIME(6) NOT NULL,
    import_hash BINARY(32) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_evaluation_public UNIQUE (public_id),
    KEY ix_eval_model (model_id, evaluated_at),
    KEY ix_eval_profile (profile_id, evaluation_scope),
    KEY ix_eval_site (hospital_id),
    CONSTRAINT fk_eval_model FOREIGN KEY (model_id) REFERENCES global_models (id),
    CONSTRAINT fk_eval_profile FOREIGN KEY (profile_id) REFERENCES training_profiles (id),
    CONSTRAINT fk_eval_site FOREIGN KEY (hospital_id) REFERENCES hospitals (id),
    CONSTRAINT ck_eval_scope CHECK ((evaluation_scope = 'FEDERATED' AND model_id IS NOT NULL AND external_model_hash IS NULL) OR (evaluation_scope IN ('LOCAL_ONLY', 'CENTRALIZED_RESEARCH') AND model_id IS NULL AND external_model_hash IS NOT NULL)),
    CONSTRAINT ck_eval_site CHECK ((evaluation_scope <> 'LOCAL_ONLY' OR hospital_id IS NOT NULL) AND (evaluation_scope <> 'CENTRALIZED_RESEARCH' OR hospital_id IS NULL)),
    CONSTRAINT ck_eval_count CHECK (sample_count > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- One scalar per approved run and fully qualified metric name.
CREATE TABLE evaluation_metrics (
    run_id BIGINT UNSIGNED NOT NULL,
    metric_code VARCHAR(64) NOT NULL,
    metric_value DOUBLE NULL DEFAULT NULL,
    unit_code VARCHAR(24) NOT NULL,
    undefined_reason VARCHAR(40) NULL DEFAULT NULL,
    PRIMARY KEY (run_id, metric_code),
    CONSTRAINT fk_metric_run FOREIGN KEY (run_id) REFERENCES evaluation_runs (id),
    CONSTRAINT ck_metric_defined CHECK ((metric_value IS NULL) <> (undefined_reason IS NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- Close the definition cycle after both tables exist. Start with model zero,
-- then insert a round referencing it, then the resulting model. No deferred checks.
ALTER TABLE training_rounds ADD CONSTRAINT fk_round_base FOREIGN KEY (session_id, base_version) REFERENCES global_models (session_id, model_version);
