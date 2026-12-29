# M11 Task 03 Stage B | Pilot infrastructure

Monish · independent review by Nishanth pending. Stage B covers engineering only.
No genuine authorization, source authentication, restricted M07 read, model load,
fit, evaluation, receipt or pilot directory creation occurred. Task 03 remains open.

## Publication and implementation

The clean M11 feature branch matched origin at 7a01652c0b079ec97219e3de78e23cdbc97a2fec.
Its parent was 199c6708f951b02e02b576cf925866fc21ce5fef, following M10
996b1056d8ecf3e5bbef599bc41db82df34dd2f6. M01–M10 ancestry, M08–M10
verification evidence and all 16 M11 baseline files reconciled. The synthetic
spent marker hash remained unchanged. The M08 receipt was never inspected.

Only federated_learning/local_training.py changed in existing code. The genuine
branch additionally recognizes the exact PilotPermit type. Original smoke and
synthetic checks remain independent. Policy, SGD, seed derivation, serialization
and one-epoch execution remain unchanged. Carrier metadata of 50 epochs cannot
expand a fit. Verify historical M08 files at their original publications.

| Source | SHA-256 |
| --- | --- |
| local_training.py at Task 02 | efaedfa0c0a7f72b3b4236b8b21a63e93e09ae151ab383e75cf240502f233a61 |
| local_training.py current | 1a724a60bc54ddf236451c6117e467b2dabace325d168ee385934a003196f950 |
| federated_learning/experiments/plan.py | 07a37d60ea85ec4da892a89e2052aa91f1b3aedcb85bcee9bfd9382e29d119f8 |
| federated_learning/experiments/accounting.py | e1866836eeb0e7e6c589bab8e1a4308ea3bc399ab0f7d4da4c7dda3ae96c988b |
| federated_learning/experiments/provider.py | a4ab4f4f0ee439b405ca477148c516f6ccc306199e1ee8ef76e8cd158ae82a0d |
| federated_learning/experiments/storage.py | cb97909ca3a53b186406d68cd2ca91e720f89b597a8dfc2264c09d99f1e18323 |
| federated_learning/experiments/pilot.py | 032da50ead8f5be9a0ced6359900c266c875a73c75e712b99f385dc102922178 |

New tests are tests/test_pilot_controls.py and tests/test_pilot_provider.py.
New documentation comprises docs/m11/task-03-stage-b.md and the
[exact canonical proposal](heart-pilot-plan.json). Its SHA-256 excluding the file
terminator is dd5dba1c14dbc0a4a98dbcf50d7491b32d6cb4faa54d6585ae2e265788a54b03.
The plan binds source and assignment digests, implementation bytes, allocation
rules, schedule digest, numerical controls, retention and resource ceilings.

## Future execution contract

plan.py builds and rechecks the frozen proposal. storage.py requires explicit
digest confirmation plus a separately provisioned restricted Windows decision
for Monish, stage M11-03-C, matching plan and UTC expiry within 24 hours. Neither
a Boolean nor the public digest alone grants access. Require fresh independent
approval before provisioning. Verify operator ownership, inheritable full control,
protected parent permissions and only operator or SYSTEM allow entries. Reject
reparse points. Exclusive directory creation and a synchronized consumed marker
precede data access. Never reset or resume a failed or uncertain pilot.

accounting.py stores a checksummed schedule prefix and remaining budget. Reserve
each of 60 slots before entry, including the entire cost of each publication.
Separately persist nested primary, verification, manifest and acceptance charges
in order. Failures consume the reservation. Corruption blocks progress. A restart
with existing custody requires independent investigation. PilotPermit checks the
live journal, client, scope, policy, site, scenario, arm, round, parent and count
before claiming one optimizer entry.

provider.py uses one M02 session and reads restricted M07 evidence once under
future approval. Group by complete predictor pattern and require singleton groups
as recorded historically. No patient separation claim. Transform only age, cp and
trestbps into six ordered float32 coordinates. Use separate immutable validation
buffers and fresh finally-closed clients. pilot.py injects this provider into the
pilot schedule and reuses Task 02 operation construction, M09 admission, weighted
aggregation and M10 committed history. The synthetic entry point stays unchanged.

Proposed Cleveland H-cleveland-20261227, M02-04.1 and M02-05.1, split and
experiment seed 42, allocation 7101. Require iid-proxy and quantity-skew with
three complete sites, observed counts verified privately, 0.02 share and 0.03
prevalence tolerances. Zero initialization, float64 binary logistic SGD, fixed
0.01 step and 0.001 L2, unweighted, three single-epoch rounds. Share one offline
central reference only under the same immutable ordered data, validation, plan,
initialization and implementation identity. Abort on mismatch.

Proposed maximums are 18 local, 3 pooled and 18 federated fits over 216 training
rows for 3,240 visits. Six primary and 18 verification aggregations, two zeros
and six successors. Six local, one pooled and six global validation scores on
43 rows give 559 predictions. Use average precision, threshold 0.5 and existing
binary metrics with undefined reasons. No bootstrap, tuning or experimental
use of the 44 reserved rows. No clinical inference from development scores.

## Verification and limits

Existing CPU environment, fail-fast discovery. 504 tests in 97.112 seconds,
503 passed, zero errors or failures. Only NumericalMatrix.test_matrix_once
skipped. Total measured Python interval 104.549 seconds, process CPU 66.922
seconds and peak process working set 165,646,336 bytes. Existing M10 staging
checks recorded 4,318 and 6,272 logical bytes. Initial combined storage
331,493,991 bytes includes the environment once. Final storage is measured
externally after commit. No new dependencies or historical matrix execution.

Sixteen added methods cover historical and plan integrity, default and scope
denials, ACL rejection, storage bounds, receipt damage, competing claims,
interruption and exhaustion, nested ordering, provider cleanup and isolation,
reuse mismatch, stale or substituted operations and one synthetic zero-state
publication. A mock schedule exercised 60 reservations and 24 nested charges
without research fits. M02 control flow with mocked row sources and assignment
verification recorded one replay, seven full hash passes and four heart-only
passes. Scan counts were diabetes one, heart three and readmission two. Only
216 training and 43 validation rows reached minimal transformation. A separate
synthetic allocation test saw two initial allocations plus two authenticated
recomputations. No broader experimental access was required.

Private retention is six final local and one pooled payload plus two four-version
registries including both global finals, at most 15 logical references. Retain
restricted plan, receipt, ledger, aggregate metrics, timing and provenance until
M12 review. No individual predictions, memberships, input matrices or unnecessary
updates. Public results need separate review.

Use one numerical thread, 1,800 seconds, 1 GiB process working set, 10 MB
temporary and 1 MiB retained, 3 GB combined target below 4 GB hard limit and
1 GiB free buffer. Checks occur at operation and write boundaries. Native calls
can run between checks. These are cooperative limits. Trusted local operator,
stable filesystem, unmodified code and protected approval custody are assumed.
No defense against privileged rollback or malicious in-process code. Actual
Windows ACLs, source integrity, runtime and private storage remain unverified
until separate Stage C authorization. No genuine approval is included here.
