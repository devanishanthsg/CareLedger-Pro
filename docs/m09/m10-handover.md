# M09 → M10 | Global Model Management handover

Monish and Nishanth must agree on lifecycle and transport semantics before integration. The following lifecycle and manifest are proposals only. M09 stops at a temporary candidate.

## Existing Python contract

[Candidate](../../federated_learning/aggregation.py) is frozen. Use the following actual fields together.

| Fields | Meaning |
| --- | --- |
| policy | M08 Policy including task, feature, revision, feature_sha256, execution version, experiment_seed, local_epochs, weighting, lifecycle, eta0 and alpha. Resolve carrier(policy) for the exact specification and model configuration |
| session, scenario, round_number | Training scope, allocation regime and round. The round is independent of registry version |
| parent_version, parent_sha256 | Expected authoritative parent and digest of its canonical state |
| sites, total, weights | Ordered participating site tuple, eligible example denominator and aligned normalized weights. Exact local counts must come from admitted evidence |
| payload, fingerprint | Complete canonical revision 1 model bytes and their SHA-256. Candidate.state() decodes a fresh State |
| aggregation_policy, verified | m09-full-sample-v1 and the local numerical status flag. Neither establishes authority |

Never accept a caller-created candidate on its flag or digest. Obtain trusted round expectations independently of the sender and preserve original Contribution envelopes until verification. Freeze the authorized roster, terminal successes, cohort counts, session, scenario, model policy, parent and quorum before use. The backend must authenticate principals and bind durable execution identities to submissions.

Invoke [verify_candidate(candidate, trusted, original, *, snapshot=None)](../../federated_learning/candidate_verification.py) with that Context, the original envelopes and optional Admission. Require True. Reject missing evidence, VerificationError or any other failure. The verifier rechecks admission, reconstructs via aggregate, decodes the model, compares the fingerprint and strictly compares all fields. This is production consistency checking. Independent rational verification exists only in synthetic tests. Use an immutable checked snapshot through the publication transaction and repeat verification if its inputs change.

## Proposed lifecycle

1. **Initialize.** Partition registry namespaces by task, exact ordered schema and compatible configuration. For an approved first lineage reserve version 0 for the canonical zero State from M08 initialize(policy), with no parent. Verify its identity and artifact bytes. Prevent duplicate initialization. Any alternative initial model requires a separately reviewed origin.
2. **Stage.** Keep candidates outside the published namespace. Verify against the frozen round and current parent. Reject stale or conflicting candidates. Preserve carrier configuration and preprocessing identity. Never combine optimizer history, hospital seeds or counters.
3. **Accept.** Under a transaction, check that the authoritative head still matches both parent version and digest. Enforce one accepted successor per lineage and parent and one outcome per durable request. Propose parent version plus one within M08's unsigned 32-bit bounds. Stop on exhaustion. A repeat of the same accepted request returns its existing outcome. A conflicting request fails.
4. **Publish.** Stage immutable content-addressed bytes and verify durability before atomically making the version and head visible. Keep pending records unavailable for distribution. Coordinate required N12 integrity and ledger confirmation gates with N08 before visibility. On failure retain the last valid head, record a restricted recovery outcome and reconcile uncertain commits before retry. Never overwrite a published version. Revoke through separate status records and repair through reviewed successors.
5. **Retrieve and distribute.** Authorize by lineage and exact version. Check publication eligibility, trusted digest, class order, feature specification, configuration and canonical re-encoding. For the next operation supply an independently trusted Operation referencing the selected version and fingerprint to M08 restore(payload, operation, trusted=trusted). Never use the inbound payload as its own authority. Reject stale, corrupted or mismatched bytes before local use.
6. **Retain minimally.** Share identical immutable blobs only across authorized references. Keep version history separate from physical blob identity. Restrict temporary updates and manifests, define retention periods and remove orphaned staging data only after recovery and reference checks. Avoid copies in logs or on a ledger.

## Proposed contribution manifest v1

A state fingerprint cannot identify all contributors. Different local states and counts can produce identical aggregates. The current candidate omits local digests and durable execution identities. Even exact reconstruction cannot prove a unique history.

For joint review, bind a separate immutable manifest to each accepted candidate. Proposed closed fields are schema (careledger-contributions-v1), task, feature, feature_revision, feature_sha256, policy_sha256, session, scenario, round, parent_version, parent_sha256, aggregation_policy, candidate_sha256, total and contributors. Each contributor contains site, execution_id, local_sha256 and observations. Require a unique durable execution ID bound to the verified operation, exact positive counts reconciled to total, and one entry per accepted site in sim-a, sim-b, sim-c order. Obtain these fields from frozen admission evidence, never infer counts from rounded weights.

Proposed bytes use UTF-8 JSON restricted to printable ASCII identifiers matching [A-Za-z0-9._-]+, lowercase 64-hex digests, unsigned base-10 JSON integers without leading zeros, and fixed objects and arrays only. Sort object keys lexicographically by ASCII bytes at every depth. Use double-quoted keys and strings without escapes, no whitespace, BOM or trailing newline. Reject duplicates, missing or unknown keys, nulls, floats, booleans, out-of-range values and noncanonical re-encodings. Keep version and round within uint32 and total within 2^53 − 1. Compute a separate SHA-256 over the canonical manifest bytes including its schema. This would bind content under trusted digest storage. An unkeyed digest cannot authenticate contributors or verify signatures. Do not disclose counts or local digests publicly by default.

## Joint integration decisions

| G03 area | Pending agreement |
| --- | --- |
| C07 and N08 | Round freeze, authorized partial participation, minimum quorum, disabled sites and failure recovery |
| C09 and N12 | Local canonical JSON versus proposed CLM1, byte conversion, artifact identity, digest domains and cross-language vectors |
| C10 | Authenticated hospital identity, terminal status, independent count evidence and durable operation and submission IDs |
| C11/C25 | Transaction isolation, uniqueness, idempotency, persistent replay prevention and restart reconciliation |
| C13 | Manifest schema and digest, admitted evidence custody, policy compatibility and rejection semantics |
| C14 | Initialization, successor authority, version retrieval, distribution, retention, recovery and ledger publication gates |

All [six corrections](../../contracts/corrections-register.md) remain open, including feature delivery, CJ1 vectors, persistent idempotency, post-freeze disablement, trusted RPC limits and local inference. Agree on signing, access controls, disclosure, blockchain anchoring and confirmation with Nishanth. No shared contract, registry, manifest protocol or lifecycle code has been implemented by this handover.
