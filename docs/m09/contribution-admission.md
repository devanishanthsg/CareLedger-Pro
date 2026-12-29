# M09 Task 02 | Contribution admission

[admission.py](../../federated_learning/admission.py) is an internal Python boundary for trusted local callers. It performs no fitting, weighting, parameter averaging, registry writes or network operations. The [Task 01 design](aggregation-specification.md) remains unchanged.

## Caller responsibilities

Construct Context independently of the received list. Supply a tuple of Expected(operation, observations), one per authorized site. The caller must already have trusted the parent digest and registry version, cohort size and membership eligibility. Tests use separately created fixture expectations. For each site the frozen M08 Operation binds session, scenario, round_number, site, parent_version, parent_sha256 and Policy. All fields except site must agree across expectations. Site-specific derived seeds can differ.

Policy.reference selects the exact task, ordered profile revision and fingerprint, rates, lifecycle, epoch limit and seed. carrier supplies the expected spec and configuration, distinct from the local epoch budget. See the [five profiles](aggregation-specification.md#compatibility-matrix). Diabetes minimal remains excluded.

Supply a list or tuple of Contribution(result, status, representation, epochs, visits). The M09 wrapper explicitly declares completed status and full representation using the strings `completed` and `full`. Epoch and visit declarations are checked against M08 Result.epochs and Result.visits and the independent expected count and policy. These wrapper declarations do not constitute proof of execution. M08 has no signed terminal status or durable execution ID.

## Admission rules

Call admit(trusted, submissions). It checks context validity on entry and rejects the entire candidate on any failure. No site can submit twice. The site is part of Operation, so the one-per-site check also excludes repeated operation identities in the batch. Identical update digests across distinct eligible sites are allowed.

Context defaults to partial=False and quorum=2. Every expected site must participate by default. With partial=True, two or more distinct expected sites must meet the configured quorum, which cannot exceed roster size. Missing sites have no entries. Malformed or unexpected submissions always abort.

Counts are exact positive Python integers reconciled with independent expectations. The accepted total is bounded by 2**53 - 1. Visits describe work and are never used as sample counts. Reject mismatched sessions, parent lineage, policies, failed status, deltas, invalid elapsed time and inconsistent accounting.

State.check matches the ordered schema. Reconstruction from State.extract validates finite float64 coefficients and intercept dimensions. Canonical serialization enforces binary logistic revision 1, classes [0,1], exact carrier, size up to 16 KiB and byte round trip. Result.update_sha256 covers only state bytes. It does not attest to counts, operation, identity or training quality.

AdmissionError is a ValueError with fixed reasons for roster, identity, status, accounting, participation, carrier, serialization and integrity failures. No raw values or persistent logs are required.

## Snapshot and Task 03 boundary

Admission exposes context, entries, sites, total and status. Accepted entries contain the reconstructed expected Operation, observations, immutable canonical payload bytes and verified update_sha256. Entries follow sim-a, sim-b, sim-c order among participants. Accepted.state() decodes a fresh State. Extracted arrays are copies. Context and operation metadata are frozen values with tuples and scalar fields. Model arrays and original Result objects are never retained in the snapshot.

A dataclass instance alone is insufficient authority. Retain the original envelopes in trusted memory for the operation. At a later consumption boundary call revalidate(trusted, original, snapshot) with independent expectations and the same submitted batch. It runs admission again, compares the proposed snapshot and returns the freshly validated object. Use only that return value. A changed batch fails or yields a mismatch. Do not persist updates or treat this process-local pattern as a security boundary against arbitrary code execution.

## Integration limits

The [G03 registry](../../contracts/contract-registry.md) remains provisional. N08 and C07/C10 must authenticate senders, bind approved execution IDs and successful status, and independently establish counts. C11/C25 require durable replay prevention and idempotency. C09 and N12 must agree on artifact integrity and CLM1 conversion. C13 needs joint admission semantics. C14 and M10 retain lifecycle authority. No cryptographic authentication, honest-training guarantee, poisoning defense, Byzantine tolerance, secure aggregation or differential privacy is provided.
