# M10 | Global Model Management closure

Monish owns the five engineering tasks. Independent review by Nishanth remains
pending. This covers a trusted, local research prototype only.

## Publication evidence

| Task | Git revision | Passed / discovered | Combined bytes before task |
| --- | --- | ---: | ---: |
| 01 Architecture and verification planning | e737e3b8ae427c1af75debe86aed6acd2f163217 | 436 / 437 | 331,146,083 |
| 02 Initialization and artifact identity | ef91a3457e7ec20e054c9d0eed90c271e7eb8700 | 448 / 449 | 331,189,543 |
| 03 Contribution provenance and advancement | 72ae5589b5a966b23df3046f2ea4a815acbab979 | 460 / 461 | 331,227,199 |
| 04 Registry, recovery and distribution | 64a09f02671de18904667cf5476527cfc7f32779 | 472 / 473 | 331,272,337 |
| 05 Integrated verification and handover | This publication | [Fresh run](task-05-implementation-report.md) | 331,325,145 |

The parent of Task 01 is M09 a053b754d27b1a69498ee376b1efd0e13fc511d2.
Historical runs each skipped the budget-gated M08 matrix once. Successive baseline
increases were 43,460, 37,656, 45,138 and 52,808 bytes, totaling 179,062 bytes.
These include repository overhead and count the environment once. Task 04 measured
6,272 logical bytes at staging checkpoints, excluding allocation overhead. This is
not a maximum physical disk measurement. See the [manifest](module-verification-manifest.json)
for revision-specific evidence.

## Initialization and scope

Lineage(session, scenario, feature).canonical() binds policy, ordered feature digest,
carrier and serialization to careledger-lineage-v1. decode() regenerates exact bytes.
lineage_id hashes those bytes independently of the SHA-256 model fingerprint.
initial_record(lineage) creates a canonical zero InitialRecord. verify_initial(record,
expected=...) reconstructs zero and rejects substituted fields or nonzero parameters.
Artifact.state() checks configuration, content, canonical decoding and re-encoding.
restore_initial requires both expected lineage and trusted operation. Returned numerical
arrays are independent. Zero initialization carries no predictive performance claim.

| Policy.reference profile | Coefficients |
| --- | --- |
| diabetes-expanded-v2 | (1, 20) |
| heart-minimal-v1 | (1, 6) |
| heart-expanded-v2 | (1, 18) |
| readmission-minimal-v1 | (1, 13) |
| readmission-expanded-v2 | (1, 25) |

All preserve M03 feature order, binary logistic float64, (1,) bias, classes [0, 1],
revision 1 and 16,384-byte maximum. Diabetes minimal is excluded.

## Acceptance and identity

build_manifest and verify_manifest use _prepare to detach inputs, admit original
contributions and invoke M09 verify_candidate with the same snapshot. The closed
careledger-contributions-v1 document binds canonical sim-a/b/c order, accepted
counts, individual update hashes, parent, session, round, scenario, policy, lineage,
candidate digest, expected roster, participation and quorum. Compare regenerated
bytes and separate SHA-256 even after attacker rehashing. Limit 16,384 bytes.

Lifecycle.head and records return detached copies. accept checks the parent under
lock, advances by one and returns a frozen Successor. verify_successor checks both
membership and reconstruction. Version zero precedes version 1 from round 7 and
version 2 from round 90,000 in the synthetic progression. Rounds increase separately.
Equal model bytes may recur. Changed contribution history conflicts even at equal
means. Identical retries return the prior result after fresh checks. Rejections
preserve history. The seven-line _from_verified_history extension creates isolated
working state after registry reconstruction. It is private and assumes a trusted
caller. Public acceptance behavior and the original regression assertions remain intact.

## Storage and failure model

Registry(root, expected) uses one protected local directory per lineage. initialize
creates zero only on explicit empty-root initialization. Immutable line-, model-,
manifest- and version- files end in exact SHA-256 keys. Version envelopes use
careledger-local-version-v1. Only HEAD (careledger-local-head-v1) selects history.
stage- files and unreachable records confer no authority. Path checks reject traversal,
reparse points and nonregular referenced objects. Bounded reads, exact canonical
metadata, immutable collision checks and deduplication precede reuse.

publish calls Lifecycle.accept on private recovered state. It stages and synchronizes
files, verifies the proposed chain and rechecks the old pointer. Successful HEAD
replacement commits. Failures before replacement leave the old chain visible.
Unconfirmed requires reopening and reconciling the same key. Tests cover interrupted
sync, pre/post swap faults, orphans, low space, competing handles and conflicting bytes.
recover follows committed links and rebuilds forward from zero. Missing ancestors,
invalid manifests, altered models and rehashed parent mismatch fail closed. Stored
integrity cannot reproduce numerical candidate verification without authorized originals.

get requires lineage_id and feature, optionally an exact version. distribute checks
the trusted current operation, site, session, policy, scenario, round and parent,
then calls M08 restore(payload, operation, trusted=trusted). Independent restored states
are local only. Historical retrieval grants no training authority.

Assume trusted code and protected paths, one writer process and same-volume replacement.
The shared lock cannot coordinate other processes. Path checks cannot stop a hostile
writer racing file access. Windows sharing restrictions can block replacement. File
sync cannot guarantee unconditional power-loss durability. Full rollback or coherent
replacement may require external trusted checkpoints. Unkeyed hashes cannot authenticate
contributors, establish honest training or confirm ledger status.

## Integration and independent review

Keep [G03 corrections](../../contracts/corrections-register.md) unresolved. N02/N03
require three frozen participants versus local pairs or trios, authenticated UUID
mapping and signatures versus simulated IDs, round = result version = base + 1,
unsigned SMALLINT ceiling 65,535 versus local uint32, CLM1 versus canonical JSON,
and 10,000,000 per update versus local total up to 2^53 − 1. Agree on ordering,
durable backend idempotency, MySQL transaction fencing and recovery. Preserve T12
intent, T15 confirmation and verified availability, T16 advancement and access control.
No local commit substitutes for these gates.

Nishanth's checklist remains open.

- [ ] Independently reproduce commit ancestry, both lifecycle blobs and manifest hashes.
- [ ] Review all profile identities, policy compatibility, frozen evidence and retries.
- [ ] Reproduce synthetic corruption, interrupted publication and concurrent handle cases.
- [ ] Check independent restoration, resource measurements and intentional skip.
- [ ] Review filesystem assumptions, G03 differences and authoritative availability gates.
- [ ] Review [M11 handover](m11-handover.md), evaluation history and separate future approvals.
