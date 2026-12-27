# Relationships

Each edge represents one physical FK, labeled with its child constraint. Read from parent to child. A circle at the parent end permits an absent reference. A circle and bar at the child end mean zero or one dependent. A circle and crow's foot mean zero or more. Required counts and exclusive choices are guarded separately. A solid edge means the complete child FK participates in its primary key. Other edges are dotted.

N02-R1 retains the same FK edges. The two independent unique pairs on model_updates are (round_id, hospital_id) and (round_id, submission_id). Each frozen set therefore contains at most one update per hospital and per submission UUID. T08 checks the complete set and its order. The narrower ledger byte columns and sequence checks do not alter cardinality.

## Overall

```mermaid
erDiagram
    users ||--o| hospital_memberships : "fk_membership_user"
    hospitals ||..o{ hospital_memberships : "fk_membership_hospital"
    users ||..o{ training_profiles : "fk_profile_owner"
    training_profiles ||..o{ training_sessions : "fk_session_profile"
    users ||..o{ training_sessions : "fk_session_creator"
    training_sessions ||--o{ session_hospitals : "fk_enrollment_session"
    hospitals ||--o{ session_hospitals : "fk_enrollment_org"
    training_sessions ||..o{ training_rounds : "fk_round_session"
    global_models ||..o{ training_rounds : "fk_round_base"
    training_rounds ||..o{ round_participants : "fk_roster_round"
    session_hospitals ||..o{ round_participants : "fk_roster_org"
    round_participants ||..o| model_updates : "fk_update_slot"
    users ||..o{ model_updates : "fk_update_actor"
    training_sessions ||..o{ global_models : "fk_model_session"
    training_rounds |o..o| global_models : "fk_model_round"
    training_rounds ||--o| round_manifests : "fk_manifest_round"
    round_manifests ||--o{ round_manifest_entries : "fk_entry_manifest"
    model_updates ||..o| round_manifest_entries : "fk_entry_input"
    round_manifest_entries ||--o{ merkle_proofs : "fk_proof_entry"
    users ||--o{ idempotency_records : "fk_receipt_actor"
    users |o..o{ audit_events : "fk_audit_actor"
    hospitals |o..o{ audit_events : "fk_audit_org"
    audit_checkpoints ||--o{ audit_checkpoint_entries : "fk_batch_owner"
    audit_events ||..o| audit_checkpoint_entries : "fk_batch_audit"
    background_jobs {
        binary public_id UK
        binary operation_key UK
    }
    global_models |o..o| outbox_events : "fk_intent_model"
    audit_checkpoints |o..o| outbox_events : "fk_intent_batch"
    outbox_events ||--o| blockchain_transactions : "fk_tx_intent"
    blockchain_signers ||..o{ blockchain_transactions : "fk_tx_signer"
    global_models |o..o{ evaluation_runs : "fk_eval_model"
    training_profiles ||..o{ evaluation_runs : "fk_eval_profile"
    hospitals |o..o{ evaluation_runs : "fk_eval_site"
    evaluation_runs ||--o{ evaluation_metrics : "fk_metric_run"
```

## Identity and training

```mermaid
erDiagram
    users ||--o| hospital_memberships : "fk_membership_user"
    hospitals ||..o{ hospital_memberships : "fk_membership_hospital"
    users ||..o{ training_profiles : "fk_profile_owner"
    training_profiles ||..o{ training_sessions : "fk_session_profile"
    users ||..o{ training_sessions : "fk_session_creator"
    training_sessions ||--o{ session_hospitals : "fk_enrollment_session"
    hospitals ||--o{ session_hospitals : "fk_enrollment_org"
    training_sessions ||..o{ training_rounds : "fk_round_session"
    global_models ||..o{ training_rounds : "fk_round_base"
    training_rounds ||..o{ round_participants : "fk_roster_round"
    session_hospitals ||..o{ round_participants : "fk_roster_org"
    users ||--o{ idempotency_records : "fk_receipt_actor"
```

## Models, provenance and integrity

```mermaid
erDiagram
    training_sessions ||..o{ training_rounds : "fk_round_session"
    global_models ||..o{ training_rounds : "fk_round_base"
    round_participants ||..o| model_updates : "fk_update_slot"
    users ||..o{ model_updates : "fk_update_actor"
    training_sessions ||..o{ global_models : "fk_model_session"
    training_rounds |o..o| global_models : "fk_model_round"
    training_rounds ||--o| round_manifests : "fk_manifest_round"
    round_manifests ||--o{ round_manifest_entries : "fk_entry_manifest"
    model_updates ||..o| round_manifest_entries : "fk_entry_input"
    round_manifest_entries ||--o{ merkle_proofs : "fk_proof_entry"
    global_models |o..o| outbox_events : "fk_intent_model"
    audit_checkpoints |o..o| outbox_events : "fk_intent_batch"
    outbox_events ||--o| blockchain_transactions : "fk_tx_intent"
    blockchain_signers ||..o{ blockchain_transactions : "fk_tx_signer"
    global_models |o..o{ evaluation_runs : "fk_eval_model"
    training_profiles ||..o{ evaluation_runs : "fk_eval_profile"
    hospitals |o..o{ evaluation_runs : "fk_eval_site"
    evaluation_runs ||--o{ evaluation_metrics : "fk_metric_run"
```

## Jobs, outbox and audit

```mermaid
erDiagram
    users |o..o{ audit_events : "fk_audit_actor"
    hospitals |o..o{ audit_events : "fk_audit_org"
    audit_checkpoints ||--o{ audit_checkpoint_entries : "fk_batch_owner"
    audit_events ||..o| audit_checkpoint_entries : "fk_batch_audit"
    background_jobs {
        binary public_id UK
        binary operation_key UK
    }
    global_models |o..o| outbox_events : "fk_intent_model"
    audit_checkpoints |o..o| outbox_events : "fk_intent_batch"
    outbox_events ||--o| blockchain_transactions : "fk_tx_intent"
    blockchain_signers ||..o{ blockchain_transactions : "fk_tx_signer"
```

Job targets and results, receipt resources and audit targets use guarded typed UUIDs with no generic SQL FK. Jobs do not own ledger dispatch. Proofs reach the event via entry → manifest → round → resulting model → outbox. A round can feed many attempts through its resulting model. Version zero has no producer. See [transaction rules](transactions.md) for all-or-nothing groups.
