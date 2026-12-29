# M11 | Proposed authorization and evidence controls

Design only. No approval, receipt, budget ledger or execution service is created here.
The M08 Task 04 genuine heart permit is exhausted. Never inspect its contents for
reuse, reset it, relabel genuine data synthetic or infer authority from M10 publication.

## Proposed independent permit

Require recorded approval by the owners and independent scientific review. Bind
an immutable protocol digest and unique experiment ID to source, eligibility,
partition and feature digests, study, profile, code and environment revisions,
arm, hospital roster, allocation scenario and seed, optimizer policy, experiment
seed, session, rounds, local epochs, evaluation population and endpoints. Bind
[exact caps](experiment-budget-and-feasibility.md) for fits, visits, aggregations,
verification, publications and evaluations, plus time, memory, disk, expiry,
authorized operators, retention, disclosure and cleanup. Distinguish a shared
central reference from each scenario-specific result. Require explicit validation
and optional uncertainty permissions. No reserved-test authority.

Before any future genuine work, implement and independently verify a separate
persistent budget ledger under restricted custody. Key each action by experiment,
arm, scenario or shared reference, seed, site, pass, stage and model identity.
Serialize reservations and atomically record the maximum cost before starting
work. Refuse missing, mismatched, expired, exhausted or duplicate authorizations.
Record actual cost, outcome and evidence digest. Charge failures and unresolved
reservations conservatively. Block replay after crash, cancellation or completion.
Reconcile ambiguous M10 commits without refitting or double scoring. A new attempt
requires reviewed amendment and a new bounded reservation. Keep failed or partial
runs in the denominator. Never substitute another seed or drop a site silently.

## Evidence and trust

- Private, access-controlled evidence may include approved aggregate metrics,
  reproducibility metadata, exact counts needed for accounting, failure codes and
  resource measurements. Keep any explicitly permitted registry outside Git with
  restricted access and a deletion deadline. Default to temporary states only.
  Release handles, buffers and temporary scores on every exit. Confirm cleanup
  without deleting unrelated files.
- Public release needs separate review and disclosure controls for small cells and
  differencing. Allow only approved non-sensitive summaries, methods and limitations.
  Exclude raw records, predictions, patient identifiers, membership, local parameters,
  sensitive site counts, allocation fingerprints, private paths, credentials and
  reusable authorization material. Do not expose a digest of a sensitive roster.
- Local simulation shares a trust domain. Updates may leak information. There is no
  claim of differential privacy, secure aggregation, hospital authentication or
  independent proof of training. Hashes check consistency. Registry replacement
  supplies neither cross-process fencing nor ledger confirmation.

Keep [G03 issues](../m10/module-closure-report.md) open. Backend identity, signed
contributions, UUID ordering, three-site freeze, version and count limits, CLM1,
MySQL transaction and ledger availability semantics require separate integration.
No actual hospital network or deployment is assumed.
