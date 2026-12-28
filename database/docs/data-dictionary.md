# Physical data dictionary

Read with the [design rules](../README.md) and [transaction guards](transactions.md). UTC timestamps are supplied by the writer. A dash means no default. Key positions start at one. FK rows map in the stated order to primary or unique parent keys. All public IDs require UUIDv4. Codes use reviewed allowlists. CHECK expressions below must be combined with application validation, immutability and authorization.

## users

Account and credential metadata. Identity admin · Restricted operational identity. Preserve disabled identities and history. Rotate credential material in place.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_user_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| username_norm | VARCHAR(64) | no | — | uq_login[1] | Lowercase ASCII login, normalized before write |
| account_role | VARCHAR(24) | no | — | — | Principal class, immutable |
| password_hash | VARCHAR(255) | no | — | — | Restricted Argon2id encoded verifier |
| credential_at | DATETIME(6) | no | — | — | Last credential rotation |
| token_version | BIGINT UNSIGNED | no | 1 | — | Increment on revocation |
| is_active | TINYINT UNSIGNED | no | 1 | — | Live authorization switch |
| state_version | BIGINT UNSIGNED | no | 1 | — | Compare with caller version and increment on mutation |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |

- ck_user_role requires `account_role IN ('ADMIN', 'HOSPITAL_USER', 'HOSPITAL_SERVICE')`
- ck_user_active requires `is_active IN (0, 1)`
- ck_login requires `CHAR_LENGTH(username_norm) BETWEEN 1 AND 64 AND username_norm = LOWER(username_norm)`
- ck_password_format requires `password_hash LIKE '$argon2id$%'`

## hospitals

Simulated hospital registry. Identity admin · Restricted operational identity. Preserve disabled identities and history. Rotate credential material in place.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_hospital_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| code_norm | VARCHAR(32) | no | — | uq_hospital_code[1] | Uppercase ASCII hospital code |
| display_name | VARCHAR(96) | no | — | — | Synthetic organization name |
| is_active | TINYINT UNSIGNED | no | 1 | — | Live authorization switch |
| state_version | BIGINT UNSIGNED | no | 1 | — | Compare with caller version and increment on mutation |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |

- ck_hospital_active requires `is_active IN (0, 1)`
- ck_hospital_code requires `CHAR_LENGTH(code_norm) > 0 AND code_norm = UPPER(code_norm)`

## hospital_memberships

Permanent principal binding with soft revocation. Identity admin · Restricted operational identity. Preserve disabled identities and history. Rotate credential material in place.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| user_id | BIGINT UNSIGNED | no | — | PRIMARY[1], fk_membership_user[1] | Hospital principal, at most one binding |
| hospital_id | BIGINT UNSIGNED | no | — | fk_membership_hospital[1] | Permanent organization |
| membership_state | VARCHAR(16) | no | — | — | Current access disposition |
| state_version | BIGINT UNSIGNED | no | 1 | — | Compare with caller version and increment on mutation |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |

- `CONSTRAINT fk_membership_user FOREIGN KEY (user_id) REFERENCES users (id)`
- `CONSTRAINT fk_membership_hospital FOREIGN KEY (hospital_id) REFERENCES hospitals (id)`
- ck_membership_state requires `membership_state IN ('ACTIVE', 'SUSPENDED', 'REVOKED')`

## training_profiles

Reusable approved snapshot joining feature and training references. Training coordinator · Restricted experiment metadata. Retain with experiment and dependent evidence.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_profile_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| task_code | VARCHAR(24) | no | — | — | Prediction task |
| model_family | VARCHAR(48) | no | — | — | Reviewed algorithm family |
| feature_version | VARCHAR(32) | no | — | — | Feature and preprocessing version |
| feature_hash | BINARY(32) | no | — | — | Digest of approved exact specification |
| feature_ref | VARCHAR(128) | no | — | — | Immutable specification key |
| config_hash | BINARY(32) | no | — | — | Digest of approved training configuration |
| config_ref | VARCHAR(128) | no | — | — | Immutable settings key including seed policy and optimizer |
| format_version | VARCHAR(24) | no | — | — | Approved numerical serialization |
| approved_by | BIGINT UNSIGNED | no | — | fk_profile_owner[1] | Authorizing administrator |
| approved_at | DATETIME(6) | no | — | — | UTC approval after joint review |
| retired_at | DATETIME(6) | yes | NULL | — | Disallow new uses after retirement |

- `CONSTRAINT fk_profile_owner FOREIGN KEY (approved_by) REFERENCES users (id)`
- ck_profile_task requires `task_code IN ('DIABETES', 'HEART_DISEASE', 'READMISSION_30D')`

## training_sessions

One experiment with a fixed approved profile. Training coordinator · Restricted experiment metadata. Retain with experiment and dependent evidence.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_session_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| profile_id | BIGINT UNSIGNED | no | — | fk_session_profile[1] | Immutable task and compatibility context |
| creator_id | BIGINT UNSIGNED | no | — | fk_session_creator[1] | Authorized administrator |
| required_count | TINYINT UNSIGNED | no | 3 | — | All hospitals required |
| round_target | SMALLINT UNSIGNED | no | — | — | Successful rounds requested, integer from 1 through 100 inclusive (G03 C06) |
| session_state | VARCHAR(24) | no | — | — | Current lifecycle |
| resume_state | VARCHAR(24) | yes | NULL | — | Prior resumable state only while blocked |
| reason_code | VARCHAR(48) | yes | NULL | — | Controlled failure or intervention code only |
| state_version | BIGINT UNSIGNED | no | 1 | — | Compare with caller version and increment on mutation |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |
| started_at | DATETIME(6) | yes | NULL | — | Accepted start |
| finished_at | DATETIME(6) | yes | NULL | — | Terminal transition |

- `CONSTRAINT fk_session_profile FOREIGN KEY (profile_id) REFERENCES training_profiles (id)`
- `CONSTRAINT fk_session_creator FOREIGN KEY (creator_id) REFERENCES users (id)`
- ck_session_state requires `session_state IN ('CREATED', 'INITIALIZING', 'ACTIVE', 'BLOCKED', 'CANCEL_REQUESTED', 'COMPLETED', 'FAILED', 'CANCELLED')`
- ck_session_bounds requires `required_count = 3 AND round_target BETWEEN 1 AND 100`
- ck_session_resume requires `(session_state = 'BLOCKED' AND resume_state IS NOT NULL AND resume_state IN ('INITIALIZING', 'ACTIVE', 'CANCEL_REQUESTED') AND reason_code IS NOT NULL) OR (session_state <> 'BLOCKED' AND resume_state IS NULL)`
- ck_session_fail requires `session_state <> 'FAILED' OR reason_code IS NOT NULL`

## session_hospitals

Frozen enrollment with three numbered slots. Training coordinator · Restricted experiment metadata. Retain with experiment and dependent evidence.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| session_id | BIGINT UNSIGNED | no | — | PRIMARY[1], uq_enrollment_slot[1], fk_enrollment_session[1] | Enrolling experiment |
| hospital_id | BIGINT UNSIGNED | no | — | PRIMARY[2], fk_enrollment_org[1] | Enrolled organization |
| slot_no | TINYINT UNSIGNED | no | — | uq_enrollment_slot[2] | One of three distinct slots |
| enrolled_at | DATETIME(6) | no | — | — | UTC enrollment |

- `CONSTRAINT fk_enrollment_session FOREIGN KEY (session_id) REFERENCES training_sessions (id)`
- `CONSTRAINT fk_enrollment_org FOREIGN KEY (hospital_id) REFERENCES hospitals (id)`
- ck_slot requires `slot_no BETWEEN 1 AND 3`

## training_rounds

One attempt using a specific session model version. Training coordinator · Restricted experiment metadata. Retain with experiment and dependent evidence.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1], uq_round_session[2] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_round_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| session_id | BIGINT UNSIGNED | no | — | uq_round_attempt[1], uq_round_session[1], fk_round_session[1], fk_round_base[1] | Owning experiment |
| round_no | SMALLINT UNSIGNED | no | — | uq_round_attempt[2] | Successful version sought |
| attempt_no | SMALLINT UNSIGNED | no | 1 | uq_round_attempt[3] | Attempt identity, no automatic new attempts |
| base_version | SMALLINT UNSIGNED | no | — | fk_round_base[2] | Exact model key within this session |
| deadline_at | DATETIME(6) | no | — | — | UTC cutoff for new acceptances |
| expected_count | TINYINT UNSIGNED | no | 3 | — | All required |
| accepted_count | TINYINT UNSIGNED | no | 0 | — | Guarded counter checked against accepted rows |
| round_state | VARCHAR(32) | no | — | — | Current lifecycle |
| reason_code | VARCHAR(48) | yes | NULL | — | Controlled failure or intervention code only |
| state_version | BIGINT UNSIGNED | no | 1 | — | Compare with caller version and increment on mutation |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |
| finished_at | DATETIME(6) | yes | NULL | — | Terminal time |

- `CONSTRAINT fk_round_session FOREIGN KEY (session_id) REFERENCES training_sessions (id)`
- `CONSTRAINT fk_round_base FOREIGN KEY (session_id, base_version) REFERENCES global_models (session_id, model_version)`
- ck_round_numbers requires `round_no > 0 AND attempt_no > 0 AND round_no = base_version + 1`
- ck_round_counts requires `expected_count = 3 AND accepted_count <= 3`
- ck_round_state requires `round_state IN ('CREATED', 'COLLECTING_UPDATES', 'FROZEN', 'AGGREGATING', 'PENDING_LEDGER_COMMIT', 'COMMITTED', 'COMPLETED', 'INCOMPLETE', 'FAILED', 'CANCELLED', 'QUARANTINED')`
- ck_round_full requires `round_state NOT IN ('FROZEN', 'AGGREGATING', 'PENDING_LEDGER_COMMIT', 'COMMITTED', 'COMPLETED') OR accepted_count = 3`

## round_participants

Round roster constrained to enrolled hospitals. Training coordinator · Restricted experiment metadata. Retain with experiment and dependent evidence.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| round_id | BIGINT UNSIGNED | no | — | PRIMARY[1], fk_roster_round[2] | Owning attempt |
| hospital_id | BIGINT UNSIGNED | no | — | PRIMARY[2], fk_roster_org[2] | Enrolled organization |
| session_id | BIGINT UNSIGNED | no | — | fk_roster_round[1], fk_roster_org[1] | Shared enrollment and attempt context |
| participant_state | VARCHAR(24) | no | — | — | Participation progress |
| state_version | BIGINT UNSIGNED | no | 1 | — | Compare with caller version and increment on mutation |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |

- `CONSTRAINT fk_roster_round FOREIGN KEY (session_id, round_id) REFERENCES training_rounds (session_id, id)`
- `CONSTRAINT fk_roster_org FOREIGN KEY (session_id, hospital_id) REFERENCES session_hospitals (session_id, hospital_id)`
- ck_participant requires `participant_state IN ('ELIGIBLE', 'MODEL_RETRIEVED', 'ACCEPTED', 'INCLUDED', 'MISSING', 'FAILED', 'INELIGIBLE')`

## model_updates

Only accepted contributions, with context inherited from the attempt. Integrity service · Restricted immutable evidence. Preserve through experiment and audit retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1], uq_update_round[2] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_update_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| submission_id | BINARY(16) | no | — | uq_update_submission[2] | Distinct submission UUIDv4 within each round |
| round_id | BIGINT UNSIGNED | no | — | uq_update_slot[1], uq_update_submission[1], uq_update_round[1], fk_update_slot[1] | Fixes session, profile and exact base version |
| hospital_id | BIGINT UNSIGNED | no | — | uq_update_slot[2], fk_update_slot[2] | Approved participant |
| submitted_by | BIGINT UNSIGNED | no | — | fk_update_actor[1] | Live authenticated principal |
| artifact_ref | VARCHAR(128) | no | — | — | Immutable opaque storage key |
| artifact_hash | BINARY(32) | no | — | — | Exact numerical file SHA-256 |
| artifact_bytes | INT UNSIGNED | no | — | — | CLM1 bytes, exactly 50 + 8d for approved d up to 1,024. SQL outer cap 16,384 |
| sample_count | INT UNSIGNED | no | — | — | Unique eligible local examples, bounded by approved profile, never multiplied by epochs. SQL ceiling only 10,000,000 |
| fingerprint | BINARY(32) | no | — | — | Digest of validated submission semantics |
| accepted_at | DATETIME(6) | no | — | — | UTC receipt time |

- `CONSTRAINT fk_update_slot FOREIGN KEY (round_id, hospital_id) REFERENCES round_participants (round_id, hospital_id)`
- `CONSTRAINT fk_update_actor FOREIGN KEY (submitted_by) REFERENCES users (id)`
- ck_update_size requires `artifact_bytes BETWEEN 1 AND 16384 AND sample_count BETWEEN 1 AND 10000000`

## global_models

Immutable model lineage with gated distribution. Training coordinator · Restricted experiment metadata. Retain with experiment and dependent evidence.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_model_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| session_id | BIGINT UNSIGNED | no | — | uq_model_version[1], fk_model_session[1], fk_model_round[1] | Fixes task, format, feature and configuration |
| model_version | SMALLINT UNSIGNED | no | — | uq_model_version[2] | Session sequence starting at zero |
| producing_round_id | BIGINT UNSIGNED | yes | NULL | uq_model_producer[1], fk_model_round[2] | Absent for initial model only |
| artifact_ref | VARCHAR(128) | no | — | — | Immutable opaque storage key |
| artifact_hash | BINARY(32) | no | — | — | Exact numerical file SHA-256 |
| artifact_bytes | INT UNSIGNED | no | — | — | CLM1 bytes, exactly 50 + 8d for approved d up to 1,024. SQL outer cap 16,384 |
| model_state | VARCHAR(32) | no | — | — | Registry lifecycle |
| verification_state | VARCHAR(16) | no | — | — | Exact-byte verification disposition |
| verified_at | DATETIME(6) | yes | NULL | — | Last successful byte check |
| reason_code | VARCHAR(48) | yes | NULL | — | Controlled failure or intervention code only |
| state_version | BIGINT UNSIGNED | no | 1 | — | Compare with caller version and increment on mutation |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |

- `CONSTRAINT fk_model_session FOREIGN KEY (session_id) REFERENCES training_sessions (id)`
- `CONSTRAINT fk_model_round FOREIGN KEY (session_id, producing_round_id) REFERENCES training_rounds (session_id, id)`
- ck_model_origin requires `(model_version = 0 AND producing_round_id IS NULL) OR (model_version > 0 AND producing_round_id IS NOT NULL)`
- ck_model_size requires `artifact_bytes BETWEEN 1 AND 16384`
- ck_model_state requires `model_state IN ('CANDIDATE', 'PENDING_LEDGER_COMMIT', 'COMMITTED', 'AVAILABLE', 'QUARANTINED', 'FAILED', 'RETIRED')`
- ck_model_verification requires `verification_state IN ('UNCHECKED', 'VERIFIED', 'MISMATCH', 'MISSING')`
- ck_model_verified requires `model_state <> 'AVAILABLE' OR (verification_state = 'VERIFIED' AND verified_at IS NOT NULL)`

## round_manifests

One immutable context-bound freeze per attempt. Integrity service · Restricted immutable evidence. Preserve through experiment and audit retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| round_id | BIGINT UNSIGNED | no | — | PRIMARY[1], fk_manifest_round[1] | Also determines session, base digest and feature context |
| manifest_version | SMALLINT UNSIGNED | no | — | — | Encoding and ordering rules |
| entry_count | TINYINT UNSIGNED | no | 3 | — | Required submissions |
| manifest_hash | BINARY(32) | no | — | — | Digest of retained canonical bytes |
| manifest_ref | VARCHAR(128) | no | — | — | Immutable canonical manifest key |
| tree_root | BINARY(32) | no | — | — | Inner tree root |
| bound_root | BINARY(32) | no | — | — | Commitment binding context and count |
| frozen_at | DATETIME(6) | no | — | — | UTC freeze |

- `CONSTRAINT fk_manifest_round FOREIGN KEY (round_id) REFERENCES training_rounds (id)`
- ck_manifest_count requires `entry_count = 3 AND manifest_version > 0`

## round_manifest_entries

Ordered aggregation input and leaf evidence. Integrity service · Restricted immutable evidence. Preserve through experiment and audit retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| round_id | BIGINT UNSIGNED | no | — | PRIMARY[1], fk_entry_manifest[1], fk_entry_input[1] | Manifest identity |
| leaf_position | TINYINT UNSIGNED | no | — | PRIMARY[2] | Zero-based ordinal by ascending canonical hospital UUID ASCII bytes |
| update_id | BIGINT UNSIGNED | no | — | uq_entry_update[1], fk_entry_input[2] | One accepted input |
| leaf_digest | BINARY(32) | no | — | — | Versioned leaf digest |

- `CONSTRAINT fk_entry_manifest FOREIGN KEY (round_id) REFERENCES round_manifests (round_id)`
- `CONSTRAINT fk_entry_input FOREIGN KEY (round_id, update_id) REFERENCES model_updates (round_id, id)`
- ck_leaf_position requires `leaf_position < 3`

## merkle_proofs

Bounded proof paths per accepted manifest entry. Integrity service · Restricted immutable evidence. Preserve through experiment and audit retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| update_id | BIGINT UNSIGNED | no | — | PRIMARY[1], fk_proof_entry[1] | Determines position, manifest and ledger association |
| proof_version | SMALLINT UNSIGNED | no | — | PRIMARY[2] | Path representation version |
| path_bytes | VARBINARY(264) | no | — | — | Ordered direction and sibling pairs |
| created_at | DATETIME(6) | no | — | — | UTC construction time |

- `CONSTRAINT fk_proof_entry FOREIGN KEY (update_id) REFERENCES round_manifest_entries (update_id)`
- ck_proof_path requires `proof_version > 0 AND OCTET_LENGTH(path_bytes) BETWEEN 33 AND 264 AND MOD(OCTET_LENGTH(path_bytes), 33) = 0`

## idempotency_records

Committed command receipts with principal and operation scope. Training coordinator · Restricted experiment metadata. Retain with experiment and dependent evidence.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| principal_id | BIGINT UNSIGNED | no | — | PRIMARY[1], fk_receipt_actor[1] | Authorized calling user or service |
| operation_code | VARCHAR(48) | no | — | PRIMARY[2] | Versioned command name |
| command_key | BINARY(16) | no | — | PRIMARY[3] | Client UUIDv4 for this operation |
| fingerprint | BINARY(32) | no | — | — | Digest of validated semantic command |
| resource_kind | VARCHAR(32) | no | — | — | Controlled result class |
| resource_uuid | BINARY(16) | no | — | — | Original resulting public resource |
| outcome_code | VARCHAR(40) | no | — | — | Stable original receipt disposition |
| result_version | BIGINT UNSIGNED | yes | NULL | — | State version at acceptance when applicable |
| http_status | SMALLINT UNSIGNED | no | — | — | Original successful response status |
| created_at | DATETIME(6) | no | — | — | UTC command time |
| completed_at | DATETIME(6) | no | — | — | UTC durable result time |

- `CONSTRAINT fk_receipt_actor FOREIGN KEY (principal_id) REFERENCES users (id)`
- ck_receipt_success requires `http_status BETWEEN 200 AND 299 AND completed_at >= created_at`

## audit_events

Append-only sanitized operational evidence. Integrity service · Restricted immutable evidence. Preserve through experiment and audit retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_audit_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| schema_version | SMALLINT UNSIGNED | no | — | — | Sanitized event format |
| event_type | VARCHAR(48) | no | — | — | Controlled operation |
| actor_kind | VARCHAR(16) | no | — | — | Principal class or system |
| actor_id | BIGINT UNSIGNED | yes | NULL | fk_audit_actor[1] | Acting principal unless system |
| hospital_id | BIGINT UNSIGNED | yes | NULL | fk_audit_org[1] | Authorized hospital context |
| resource_kind | VARCHAR(32) | yes | NULL | — | Controlled target kind |
| resource_uuid | BINARY(16) | yes | NULL | — | Target public ID if established |
| outcome_code | VARCHAR(32) | no | — | — | Controlled disposition |
| reason_code | VARCHAR(48) | yes | NULL | — | Controlled failure or intervention code only |
| occurred_at | DATETIME(6) | no | — | — | UTC occurrence time |
| request_id | BINARY(16) | no | — | — | Server request or internal correlation UUID |
| metadata_bytes | VARBINARY(1024) | no | — | — | Versioned allowlisted bytes, empty allowed |
| event_digest | BINARY(32) | no | — | — | Digest of immutable canonical event |
| event_ordinal | BIGINT UNSIGNED | yes | NULL | uq_audit_ordinal[1] | Stream order from 1 through 9007199254740991 for new events |
| is_legacy | TINYINT UNSIGNED | no | 0 | — | Migration-only provenance flag. Never grant writers access to set it. |

- ck_audit_ordinal permits only legacy 1 with NULL position, or 0 with an in-range position and millisecond-aligned UTC time.

- `CONSTRAINT fk_audit_actor FOREIGN KEY (actor_id) REFERENCES users (id)`
- `CONSTRAINT fk_audit_org FOREIGN KEY (hospital_id) REFERENCES hospitals (id)`
- ck_audit_actor requires `(actor_kind = 'SYSTEM' AND actor_id IS NULL) OR (actor_kind IN ('ADMIN', 'HOSPITAL_USER', 'HOSPITAL_SERVICE') AND actor_id IS NOT NULL)`
- ck_audit_resource requires `(resource_kind IS NULL) = (resource_uuid IS NULL)`

## audit_ordinal_allocator

One InnoDB row for the shared stream. [Cutover and transaction rules](audit-ordinal.md).

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| stream_id | TINYINT UNSIGNED | no | — | PRIMARY[1] | ck_allocator_stream permits only 1 |
| last_ordinal | BIGINT UNSIGNED | no | — | — | ck_allocator_range caps the last allocated value at 9007199254740991. Zero denotes a verified empty stream. |

## audit_checkpoints

Frozen ordered audit batch, confirmed through its outbox event. Integrity service · Restricted immutable evidence. Preserve through experiment and audit retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_checkpoint_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| batch_version | SMALLINT UNSIGNED | no | — | — | Encoding and digest rules |
| event_count | SMALLINT UNSIGNED | no | — | — | Number of batch members |
| batch_digest | BINARY(32) | no | — | — | Ordered checkpoint commitment |
| created_at | DATETIME(6) | no | — | — | UTC batch registration |

- ck_batch_count requires `event_count BETWEEN 1 AND 256`

## audit_checkpoint_entries

Ordered immutable audit membership. Integrity service · Restricted immutable evidence. Preserve through experiment and audit retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| checkpoint_id | BIGINT UNSIGNED | no | — | PRIMARY[1], fk_batch_owner[1] | Frozen batch |
| ordinal_no | SMALLINT UNSIGNED | no | — | PRIMARY[2] | Zero-based position |
| audit_id | BIGINT UNSIGNED | no | — | uq_checkpoint_member[1], fk_batch_audit[1] | Exclusive audit event |

- `CONSTRAINT fk_batch_owner FOREIGN KEY (checkpoint_id) REFERENCES audit_checkpoints (id)`
- `CONSTRAINT fk_batch_audit FOREIGN KEY (audit_id) REFERENCES audit_events (id)`
- ck_checkpoint_ordinal requires `ordinal_no < 256`

## background_jobs

General preparation, aggregation and reconciliation work. Worker service · Restricted operational state. Preserve terminal outcomes and deduplication keys through evidence retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_job_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| operation_key | BINARY(32) | no | — | uq_job_operation[1] | Logical work digest independent of attempt |
| job_type | VARCHAR(40) | no | — | — | Approved worker action |
| target_kind | VARCHAR(32) | no | — | — | Resource class |
| target_uuid | BINARY(16) | no | — | — | Existing resource or planned batch UUID |
| work_state | VARCHAR(24) | no | — | — | Claim lifecycle |
| result_uuid | BINARY(16) | yes | NULL | — | Durable outcome reference |
| attempt_count | SMALLINT UNSIGNED | no | 0 | — | Number of claims including recovery |
| max_attempts | SMALLINT UNSIGNED | no | 8 | — | Automatic claim budget |
| next_attempt_at | DATETIME(6) | no | — | — | UTC retry eligibility |
| lease_owner | BINARY(16) | yes | NULL | — | Unique worker incarnation |
| lease_until | DATETIME(6) | yes | NULL | — | UTC claim expiry |
| lease_generation | BIGINT UNSIGNED | no | 0 | — | Monotone fencing number |
| reason_code | VARCHAR(48) | yes | NULL | — | Controlled failure or intervention code only |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |
| completed_at | DATETIME(6) | yes | NULL | — | Terminal disposition time |

- ck_job_state requires `work_state IN ('PENDING', 'CLAIMED', 'RETRY_PENDING', 'SUCCEEDED', 'FAILED')`
- ck_job_attempts requires `max_attempts > 0 AND attempt_count <= max_attempts`
- ck_job_claim requires `(work_state = 'CLAIMED' AND lease_owner IS NOT NULL AND lease_until IS NOT NULL) OR (work_state <> 'CLAIMED' AND lease_owner IS NULL AND lease_until IS NULL)`

## blockchain_signers

Per-chain signer mutex and trusted sequence cursor. Worker service · Restricted operational state. Preserve terminal outcomes and deduplication keys through evidence retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| chain_id | VARCHAR(64) | no | — | PRIMARY[1] | Chain namespace, 1–64 ASCII characters |
| signer_id | VARCHAR(64) | no | — | PRIMARY[2] | Public signer identifier, 1–64 ASCII characters |
| last_confirmed | BIGINT UNSIGNED | no | — | — | Trusted sequence cursor, zero only if verified as pre-first baseline |
| pending_sequence | BIGINT UNSIGNED | yes | NULL | — | One reserved sequence, joins transaction by signer tuple |
| recovery_state | VARCHAR(16) | no | — | — | Dispatch gate |
| state_version | BIGINT UNSIGNED | no | 1 | — | Compare with caller version and increment on mutation |
| updated_at | DATETIME(6) | no | — | — | UTC last transition |

- ck_signer_ids requires `CHAR_LENGTH(chain_id) BETWEEN 1 AND 64 AND OCTET_LENGTH(chain_id) = CHAR_LENGTH(chain_id) AND CHAR_LENGTH(signer_id) BETWEEN 1 AND 64 AND OCTET_LENGTH(signer_id) = CHAR_LENGTH(signer_id)`
- ck_signer_state requires `recovery_state IN ('READY', 'RESERVED', 'UNKNOWN', 'HALTED')`
- ck_signer_range requires `last_confirmed <= 9007199254740991 AND (pending_sequence IS NULL OR pending_sequence BETWEEN 1 AND 9007199254740991)`
- ck_signer_slot requires `(recovery_state = 'READY' AND pending_sequence IS NULL) OR (recovery_state IN ('RESERVED', 'UNKNOWN', 'HALTED') AND pending_sequence IS NOT NULL AND pending_sequence = last_confirmed + 1)`

## outbox_events

Source of immutable logical ledger intent and delivery state. Worker service · Restricted operational state. Preserve terminal outcomes and deduplication keys through evidence retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| chain_id | VARCHAR(64) | no | — | PRIMARY[1] | Chain namespace, 1–64 ASCII characters |
| event_id | BINARY(16) | no | — | PRIMARY[2] | Stable logical event UUIDv4 |
| event_type | VARCHAR(32) | no | — | — | Commitment category |
| model_id | BIGINT UNSIGNED | yes | NULL | uq_outbox_model[1], fk_intent_model[1] | Target initial or resulting model |
| checkpoint_id | BIGINT UNSIGNED | yes | NULL | uq_outbox_batch[1], fk_intent_batch[1] | Target frozen audit batch |
| payload_bytes | VARBINARY(4096) | no | — | — | Exact application bytes. Complete CJ1 v1 envelope including signature must fit 4,096 bytes |
| payload_digest | BINARY(32) | no | — | — | Exact payload SHA-256 |
| work_state | VARCHAR(24) | no | — | — | Dispatch lifecycle |
| attempt_count | SMALLINT UNSIGNED | no | 0 | — | Number of claims including recovery |
| max_attempts | SMALLINT UNSIGNED | no | 8 | — | Automatic claim budget |
| next_attempt_at | DATETIME(6) | no | — | — | UTC retry eligibility |
| lease_owner | BINARY(16) | yes | NULL | — | Unique worker incarnation |
| lease_until | DATETIME(6) | yes | NULL | — | UTC claim expiry |
| lease_generation | BIGINT UNSIGNED | no | 0 | — | Monotone fencing number |
| reason_code | VARCHAR(48) | yes | NULL | — | Controlled failure or intervention code only |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |
| completed_at | DATETIME(6) | yes | NULL | — | Terminal disposition time |

- `CONSTRAINT fk_intent_model FOREIGN KEY (model_id) REFERENCES global_models (id)`
- `CONSTRAINT fk_intent_batch FOREIGN KEY (checkpoint_id) REFERENCES audit_checkpoints (id)`
- ck_intent_target requires `(event_type IN ('SESSION_INITIALIZED', 'ROUND_MODEL_COMMITTED') AND model_id IS NOT NULL AND checkpoint_id IS NULL) OR (event_type = 'AUDIT_CHECKPOINT_COMMITTED' AND checkpoint_id IS NOT NULL AND model_id IS NULL)`
- ck_intent_chain requires `CHAR_LENGTH(chain_id) BETWEEN 1 AND 64 AND OCTET_LENGTH(chain_id) = CHAR_LENGTH(chain_id)`
- ck_intent_payload requires `OCTET_LENGTH(payload_bytes) > 0`
- ck_intent_state requires `work_state IN ('PENDING', 'CLAIMED', 'SUBMITTED', 'OUTCOME_UNKNOWN', 'CONFIRMED', 'RETRY_PENDING', 'FAILED')`
- ck_intent_attempts requires `max_attempts > 0 AND attempt_count <= max_attempts`
- ck_intent_claim requires `(work_state = 'CLAIMED' AND lease_owner IS NOT NULL AND lease_until IS NOT NULL) OR (work_state <> 'CLAIMED' AND lease_owner IS NULL AND lease_until IS NULL)`

## blockchain_transactions

One ordered signing reservation and resulting evidence per intent. Integrity service · Restricted immutable evidence. Preserve through experiment and audit retention.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| chain_id | VARCHAR(64) | no | — | PRIMARY[1], uq_tx_sequence[1], uq_tx_hash[1], fk_tx_intent[1], fk_tx_signer[1] | Chain namespace, 1–64 ASCII characters |
| event_id | BINARY(16) | no | — | PRIMARY[2], fk_tx_intent[2] | Outbox identity fixes type, resource, payload and digest |
| signer_id | VARCHAR(64) | no | — | uq_tx_sequence[2], fk_tx_signer[2] | Coordinator public identity, 1–64 ASCII characters |
| signer_sequence | BIGINT UNSIGNED | no | — | uq_tx_sequence[3] | Positive JSON-safe consecutive sequence |
| signed_bytes | VARBINARY(4096) | yes | NULL | — | Exact complete signed v1 transaction for rebroadcast, at most 4,096 bytes |
| transaction_hash | BINARY(32) | yes | NULL | uq_tx_hash[2] | Digest of signed transaction |
| submission_state | VARCHAR(24) | no | — | — | Transmission and execution disposition |
| application_code | INT UNSIGNED | yes | NULL | — | Observed application result |
| block_height | BIGINT UNSIGNED | yes | NULL | — | Observed inclusion height |
| confirmation_mode | VARCHAR(24) | yes | NULL | — | Approved trust mode |
| confirmation_bytes | VARBINARY(4096) | yes | NULL | — | Bounded exact committed evidence or canonical evidence reference |
| confirmed_at | DATETIME(6) | yes | NULL | — | Successful application confirmation only |
| reason_code | VARCHAR(48) | yes | NULL | — | Controlled failure or intervention code only |
| created_at | DATETIME(6) | no | — | — | UTC creation time |
| updated_at | DATETIME(6) | no | — | — | Last guarded change in UTC |

- `CONSTRAINT fk_tx_intent FOREIGN KEY (chain_id, event_id) REFERENCES outbox_events (chain_id, event_id)`
- `CONSTRAINT fk_tx_signer FOREIGN KEY (chain_id, signer_id) REFERENCES blockchain_signers (chain_id, signer_id)`
- ck_tx_sequence requires `signer_sequence BETWEEN 1 AND 9007199254740991`
- ck_tx_state requires `submission_state IN ('RESERVED', 'SIGNED', 'SUBMITTED', 'OUTCOME_UNKNOWN', 'REJECTED', 'CONFIRMED')`
- ck_tx_bytes requires `(submission_state = 'RESERVED' AND signed_bytes IS NULL AND transaction_hash IS NULL) OR (submission_state <> 'RESERVED' AND signed_bytes IS NOT NULL AND OCTET_LENGTH(signed_bytes) > 0 AND transaction_hash IS NOT NULL)`
- ck_tx_confirm requires `(submission_state = 'CONFIRMED' AND application_code IS NOT NULL AND application_code = 0 AND block_height IS NOT NULL AND block_height > 0 AND confirmation_mode IS NOT NULL AND confirmation_mode = 'TRUSTED_LOCAL_RPC' AND confirmation_bytes IS NOT NULL AND OCTET_LENGTH(confirmation_bytes) > 0 AND confirmed_at IS NOT NULL) OR (submission_state <> 'CONFIRMED' AND confirmed_at IS NULL)`

## evaluation_runs

Aggregate evaluation provenance for federated and comparison models. Evaluation importer · Restricted aggregate research. Retain with approved study provenance.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED | no | AUTO_INCREMENT | PRIMARY[1] | Internal row identity |
| public_id | BINARY(16) | no | — | uq_evaluation_public[1] | Opaque UUIDv4 exposed instead of the internal key |
| profile_id | BIGINT UNSIGNED | no | — | fk_eval_profile[1] | Experiment task and configuration context |
| model_id | BIGINT UNSIGNED | yes | NULL | fk_eval_model[1] | Registry identity for federated evaluation |
| external_model_hash | BINARY(32) | yes | NULL | — | Exact external baseline model identity |
| evaluation_scope | VARCHAR(24) | no | — | — | Training comparison group |
| hospital_id | BIGINT UNSIGNED | yes | NULL | fk_eval_site[1] | Local reporting site where applicable |
| dataset_ref | VARCHAR(96) | no | — | — | Approved dataset version identifier |
| split_ref | VARCHAR(96) | no | — | — | Approved split manifest identifier |
| experiment_hash | BINARY(32) | no | — | — | Exact experiment configuration digest |
| random_seed | BIGINT UNSIGNED | no | — | — | Reproducibility seed |
| sample_count | INT UNSIGNED | no | — | — | Aggregate evaluated count |
| provenance_ref | VARCHAR(128) | no | — | — | Restricted non-patient provenance key |
| evaluated_at | DATETIME(6) | no | — | — | UTC evaluation time |
| import_hash | BINARY(32) | no | — | — | Digest of approved aggregate import |

- `CONSTRAINT fk_eval_model FOREIGN KEY (model_id) REFERENCES global_models (id)`
- `CONSTRAINT fk_eval_profile FOREIGN KEY (profile_id) REFERENCES training_profiles (id)`
- `CONSTRAINT fk_eval_site FOREIGN KEY (hospital_id) REFERENCES hospitals (id)`
- ck_eval_scope requires `(evaluation_scope = 'FEDERATED' AND model_id IS NOT NULL AND external_model_hash IS NULL) OR (evaluation_scope IN ('LOCAL_ONLY', 'CENTRALIZED_RESEARCH') AND model_id IS NULL AND external_model_hash IS NOT NULL)`
- ck_eval_site requires `(evaluation_scope <> 'LOCAL_ONLY' OR hospital_id IS NOT NULL) AND (evaluation_scope <> 'CENTRALIZED_RESEARCH' OR hospital_id IS NULL)`
- ck_eval_count requires `sample_count > 0`

## evaluation_metrics

One scalar per approved run and fully qualified metric name. Evaluation importer · Restricted aggregate research. Retain with approved study provenance.

| Column | SQL type | Nullable | Default | Key positions | Meaning and validation |
|---|---|---|---|---|---|
| run_id | BIGINT UNSIGNED | no | — | PRIMARY[1], fk_metric_run[1] | Owning evaluation |
| metric_code | VARCHAR(64) | no | — | PRIMARY[2] | Versioned metric including component or averaging variant |
| metric_value | DOUBLE | yes | NULL | — | Finite scalar, absent only when undefined |
| unit_code | VARCHAR(24) | no | — | — | Approved unit |
| undefined_reason | VARCHAR(40) | yes | NULL | — | Controlled reason when no scalar exists |

- `CONSTRAINT fk_metric_run FOREIGN KEY (run_id) REFERENCES evaluation_runs (id)`
- ck_metric_defined requires `(metric_value IS NULL) <> (undefined_reason IS NULL)`
