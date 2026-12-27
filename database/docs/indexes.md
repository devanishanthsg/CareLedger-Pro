# Access paths

The inventory includes every declared key. Left prefixes serve FK checks without implicit extra keys. H means a point or nearly unique lookup, M a bounded group, L a potentially broad slice. These are hypotheses at research scale. Cost per insert includes one tree write per listed key. The clustered primary holds the row. Each secondary stores its indexed values plus absent primary columns. Unique keys add duplicate checks. Updates to indexed fields replace their entries. No separate copies for primary, unique or FK coverage.

| Table | Key | Ordered columns | Query | Unique | Selectivity | Cost and reuse |
|---|---|---|---|---|---|---|
| users | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| users | uq_user_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| users | uq_login | username_norm | Authenticate normalized login | yes | H | Unique × 1 fields |
| hospitals | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| hospitals | uq_hospital_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| hospitals | uq_hospital_code | code_norm | Resolve normalized hospital code | yes | H | Unique × 1 fields |
| hospital_memberships | PRIMARY | user_id | Row lookup and clustered identity | yes | H | Clustered covers fk_membership_user |
| hospital_memberships | ix_membership_access | hospital_id, membership_state | List current principals for one hospital | no | M | Secondary × 2 fields covers fk_membership_hospital |
| training_profiles | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| training_profiles | uq_profile_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| training_profiles | ix_profile_owner | approved_by | Find approvals by administrator | no | M | Secondary × 1 fields covers fk_profile_owner |
| training_sessions | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| training_sessions | uq_session_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| training_sessions | ix_sessions_profile | profile_id | Locate experiments for retired profile | no | M | Secondary × 1 fields covers fk_session_profile |
| training_sessions | ix_sessions_creator | creator_id | List sessions by creator | no | M | Secondary × 1 fields covers fk_session_creator |
| training_sessions | ix_sessions_state | session_state, created_at | Browse sessions in one state by creation time | no | L | Secondary × 2 fields |
| session_hospitals | PRIMARY | session_id, hospital_id | Row lookup and clustered identity | yes | H | Clustered covers fk_enrollment_session |
| session_hospitals | uq_enrollment_slot | session_id, slot_no | Prevent fourth enrollment or slot reuse | yes | H | Unique × 2 fields covers fk_enrollment_session |
| session_hospitals | ix_enrollment_hospital | hospital_id, session_id | Find sessions accessible to hospital | no | M | Secondary × 2 fields covers fk_enrollment_org |
| training_rounds | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| training_rounds | uq_round_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| training_rounds | uq_round_attempt | session_id, round_no, attempt_no | Resolve unique attempt | yes | H | Unique × 3 fields covers fk_round_session |
| training_rounds | uq_round_session | session_id, id | Composite parent for participants and producing model | yes | H | Unique × 2 fields covers fk_round_session |
| training_rounds | ix_round_active | session_id, round_state | Find active round in session | no | M | Secondary × 2 fields covers fk_round_session |
| training_rounds | ix_round_due | round_state, deadline_at | Find collection deadlines | no | L | Secondary × 2 fields |
| training_rounds | ix_round_base | session_id, base_version | Find dependants of base artifact | no | M | Secondary × 2 fields covers fk_round_session, fk_round_base |
| round_participants | PRIMARY | round_id, hospital_id | Row lookup and clustered identity | yes | H | Clustered |
| round_participants | ix_roster_round | session_id, round_id | Validate attempt context and list session roster | no | M | Secondary × 2 fields covers fk_roster_round |
| round_participants | ix_roster_org | session_id, hospital_id | Trace enrollment across attempts | no | M | Secondary × 2 fields covers fk_roster_org |
| model_updates | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| model_updates | uq_update_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| model_updates | uq_update_slot | round_id, hospital_id | Find original receipt or reject second contribution | yes | H | Unique × 2 fields covers fk_update_slot |
| model_updates | uq_update_submission | round_id, submission_id | Detect a reused submission UUID across hospitals before freeze | yes | H | Unique × 2 fields plus clustered ID |
| model_updates | uq_update_round | round_id, id | Constrain frozen entry to its own round | yes | H | Unique × 2 fields |
| model_updates | ix_update_actor | submitted_by | Inspect contributions by principal | no | M | Secondary × 1 fields covers fk_update_actor |
| global_models | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| global_models | uq_model_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| global_models | uq_model_version | session_id, model_version | Resolve version, base hash and predecessor | yes | H | Unique × 2 fields covers fk_model_session |
| global_models | uq_model_producer | producing_round_id | Find unique result per non-null attempt | yes | H | Unique × 1 fields |
| global_models | ix_model_round | session_id, producing_round_id | Validate producing attempt within experiment | no | M | Secondary × 2 fields covers fk_model_session, fk_model_round |
| global_models | ix_model_latest | session_id, model_state, model_version | Latest available version by backward scan | no | M | Secondary × 3 fields covers fk_model_session |
| round_manifests | PRIMARY | round_id | Row lookup and clustered identity | yes | H | Clustered covers fk_manifest_round |
| round_manifest_entries | PRIMARY | round_id, leaf_position | Row lookup and clustered identity | yes | H | Clustered covers fk_entry_manifest |
| round_manifest_entries | uq_entry_update | update_id | Resolve update inclusion exactly once | yes | H | Unique × 1 fields |
| round_manifest_entries | ix_entry_round | round_id, update_id | Enforce same-round input | no | M | Secondary × 2 fields covers fk_entry_manifest, fk_entry_input |
| merkle_proofs | PRIMARY | update_id, proof_version | Row lookup and clustered identity | yes | H | Clustered covers fk_proof_entry |
| idempotency_records | PRIMARY | principal_id, operation_code, command_key | Row lookup and clustered identity | yes | H | Clustered covers fk_receipt_actor |
| audit_events | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| audit_events | uq_audit_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| audit_events | ix_audit_actor | actor_id, occurred_at | Actor timeline | no | M | Secondary × 2 fields covers fk_audit_actor |
| audit_events | ix_audit_org | hospital_id, occurred_at | Organization history | no | M | Secondary × 2 fields covers fk_audit_org |
| audit_events | ix_audit_resource | resource_kind, resource_uuid, occurred_at | Resource history | no | M | Secondary × 3 fields |
| audit_events | ix_audit_time | occurred_at | Time window and checkpoint scan | no | L | Secondary × 1 fields |
| audit_checkpoints | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| audit_checkpoints | uq_checkpoint_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| audit_checkpoint_entries | PRIMARY | checkpoint_id, ordinal_no | Row lookup and clustered identity | yes | H | Clustered covers fk_batch_owner |
| audit_checkpoint_entries | uq_checkpoint_member | audit_id | Check membership or locate uncovered audit rows | yes | H | Unique × 1 fields covers fk_batch_audit |
| background_jobs | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| background_jobs | uq_job_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| background_jobs | uq_job_operation | operation_key | Deduplicate scheduling and retrieve outcome | yes | H | Unique × 1 fields |
| background_jobs | ix_job_due | work_state, next_attempt_at | Claim eligible work in time order | no | L | Secondary × 2 fields |
| background_jobs | ix_job_expiry | work_state, lease_until | Recover expired claims | no | L | Secondary × 2 fields |
| blockchain_signers | PRIMARY | chain_id, signer_id | Row lookup and clustered identity | yes | H | Clustered |
| outbox_events | PRIMARY | chain_id, event_id | Row lookup and clustered identity | yes | H | Clustered |
| outbox_events | uq_outbox_model | model_id | Find sole intent for model and its proofs | yes | H | Unique × 1 fields covers fk_intent_model |
| outbox_events | uq_outbox_batch | checkpoint_id | Find sole intent for audit batch | yes | H | Unique × 1 fields covers fk_intent_batch |
| outbox_events | ix_intent_due | work_state, next_attempt_at | Claim eligible work in time order | no | L | Secondary × 2 fields |
| outbox_events | ix_intent_expiry | work_state, lease_until | Recover expired claims | no | L | Secondary × 2 fields |
| blockchain_transactions | PRIMARY | chain_id, event_id | Row lookup and clustered identity | yes | H | Clustered covers fk_tx_intent |
| blockchain_transactions | uq_tx_sequence | chain_id, signer_id, signer_sequence | Enforce reservation and find pending event | yes | H | Unique × 3 fields covers fk_tx_signer |
| blockchain_transactions | uq_tx_hash | chain_id, transaction_hash | Reconcile non-null transaction digest | yes | H | Unique × 2 fields |
| evaluation_runs | PRIMARY | id | Row lookup and clustered identity | yes | H | Clustered |
| evaluation_runs | uq_evaluation_public | public_id | Resolve API UUID | yes | H | Unique × 1 fields |
| evaluation_runs | ix_eval_model | model_id, evaluated_at | Find runs for a model in time order | no | M | Secondary × 2 fields covers fk_eval_model |
| evaluation_runs | ix_eval_profile | profile_id, evaluation_scope | Compare study groups under a profile | no | M | Secondary × 2 fields covers fk_eval_profile |
| evaluation_runs | ix_eval_site | hospital_id | Find evaluation history by site | no | M | Secondary × 1 fields covers fk_eval_site |
| evaluation_metrics | PRIMARY | run_id, metric_code | Row lookup and clustered identity | yes | H | Clustered covers fk_metric_run |

## Review and plan tests

Composite unique parents round_session and update_round (uq_ prefix) deliberately include an already unique ID. They certify context for child references. The entry round pair serves a differently ordered FK from the update-only unique lookup. Session plus producer and producer alone serve distinct scope and uniqueness rules. The slot key limits each hospital to one accepted update. The independent submission key rejects reuse by a different hospital in that attempt. The two keys together make a three-column unique index unnecessary. Verify both access paths under concurrent inserts. Nullable unique keys constrain only populated producer, target or hash values. The receipt primary key supports principal-first replay. No payload, verifier or free text index.

N03 should compare SHOW INDEX with this inventory and run EXPLAIN on synthetic small and skewed populations. Check login and UUID equality, membership and enrollment joins, due rounds, accepted slot lookup, latest AVAILABLE by descending version LIMIT 1, model history, signer sequence and event lookups, audit timeline ranges, uncovered events by anti-join and evaluation joins. For both queues test one state per ordered scan, due time and expiry separately, with a small LIMIT. Confirm actual lock behavior with two sessions.

N15 should compare estimated and actual rows, filesorts, temporary space, rows examined, lock waits, write cost and index pages under each workload. A tiny table scan can be appropriate. Record evidence before removing or adding indexes.
