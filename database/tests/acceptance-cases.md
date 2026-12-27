# Synthetic acceptance plan

**Specification catalog.** See the [N03 classification and database evidence](../docs/n03-integration.md#acceptance-coverage) for the executed subset on a disposable schema. Apply the reviewed migration, inspect keys and checks, then use independent sessions for races. Capture committed rows and sanitized audit outcomes after reconnect. No real subjects, credentials or live ledger. Use a deterministic ledger double until feasibility and integration gates pass.

Fixtures are local to each case. A is a live administrator. H1–H3 are active synthetic sites, H4 is outside S. U1–U3 are corresponding hospital principals. P is a synthetic approved profile. S is their active session. R is its first collecting round on verified available model V0. X1–X3 are compatible synthetic update descriptors for the three sites. F is their frozen set. V1 is its candidate. E is its intent. K is an unallocated command UUID. Supply valid unrelated fields and isolate the stated violation. Use [transaction rules](../docs/transactions.md) to distinguish expected SQL rejection from service rollback. N03 owns database checks with the listed integration owner.

For T09–T17, start each case with a fresh identity and valid references. Check a direct strict-mode SQL insert and the T04 service command separately. Use three distinct active hospitals unless testing the count. The service must reject invalid values before creating any session, enrollment, receipt, job or ledger intent. Valid T04 commands create one session with three slots and one receipt. SQL expectations concern only the session row. N03 exercised the SQL cases. Service tests remain open. G05-F01 originally compared the declared predicates statically.

| ID | Requirement | Setup | Synthetic input | Operation | Expected result | Invariant | Module |
|---|---|---|---|---|---|---|---|
| I01 | Login uniqueness | Existing alpha | Spaced mixed-case Alpha | Normalize and create | Reject duplicate | uq_login | N05 |
| I02 | Hospital uniqueness | Existing H1 | Lowercase h1 | Register | Reject duplicate | uq_hospital_code | N07 |
| I03 | Membership integrity | U1 bound H1 | Absent user, absent site, then H2 | Insert each binding | Reject each | Both FKs and user PK | N06 |
| I04 | Disabled principal | Accepted X1 then disable U1 | Old token and original submission | Replay | Deny before receipt | Live account and token version | N05 |
| I05 | Ownership | U1 active | X2 in H2 scope | Submit as U1 | Deny, no slot used | Scoped authorization | N06 |
| I06 | Historical evidence | Frozen F | H2 inactive | Deactivate then attempt publication | Block, keep frozen triple | Versioned pause and audit | N07/N08 |
| T01 | Duplicate command | A, P, three sites | K twice then changed target | Create concurrently, lose response, restart and replay | One session and receipt, changed request conflicts | Scoped command PK | N04/N08 |
| T02 | Enrollment | A and P | Two, four, duplicate or disabled sites, then non-admin creator | Create session per input | Roll back each | Three active distinct sites and admin | N08 |
| T03 | Round identity | R present | Same session, number and attempt | Insert again | Reject | uq_round_attempt | N08 |
| T04 | Same-session roster | H4 enrolled only elsewhere | R and H4 | Insert participant | Reject | Composite roster FKs | N08 |
| T05 | Guarded lifecycle | R collecting | Direct COMPLETED or stale version | Advance via repository | No write | Transition and version predicate | N08 |
| T06 | Full participation | X1 and X2 accepted | Expired R | Close twice | INCOMPLETE, no freeze, job or new attempt | All required | N08 |
| T07 | Start replay | CREATED session | Same start UUID twice | Start across restart | One initialization job and original receipt | Command and job keys | N08 |
| T08 | Blocked state | ACTIVE session | Missing reason or resume state | Persist BLOCKED | Reject, valid pair restores once | ck_session_resume and version | N08 |
| T09 | Below minimum | A, P | Target 0 | Insert and T04 | SQL reject, service reject | ck_session_bounds | N03/N08 |
| T10 | Lower endpoint | A, P | Target 1 | Insert and T04 | SQL accept, service accept | ck_session_bounds | N03/N08 |
| T11 | Previous prototype limit | A, P | Target 50 | Insert and T04 | SQL accept, service accept | ck_session_bounds | N03/N08 |
| T12 | Above previous limit | A, P | Target 51 | Insert and T04 | SQL accept, service accept | ck_session_bounds | N03/N08 |
| T13 | Upper endpoint | A, P | Target 100 | Insert and T04 | SQL accept, service accept | ck_session_bounds | N03/N08 |
| T14 | Above maximum | A, P | Target 101 | Insert and T04 | SQL reject, service reject | ck_session_bounds | N03/N08 |
| T15 | Missing target value | A, P | Target NULL | Insert and T04 | SQL reject, service reject | round_target NOT NULL | N03/N08 |
| T16 | Too few sites | A, P, target 1 | Count 2 | Insert and T04 | SQL reject, service reject | ck_session_bounds | N03/N08 |
| T17 | Too many sites | A, P, target 1 | Count 4 | Insert and T04 | SQL reject, service reject | ck_session_bounds | N03/N08 |
| U01 | Valid acceptance | R empty | X1 | Submit | 201 and one receipt, counter one | Slot and receipt atomic | N04/N08 |
| U02 | Lost response | Accepted X1, R closed | Same authorized X1 | Retry after restart | 200 original ID, time and hash | Replay before lifecycle | N04 |
| U03 | Conflicting retry | X1 accepted | Same submission, altered count | Submit | IDEMPOTENCY_CONFLICT | Immutable fingerprint | N04 |
| U04 | Duplicate slot | R empty | Parallel X1 copies then new submission ID | Race and retry | One 201, one 200, then DUPLICATE_SUBMISSION | uq_update_slot | N08 |
| U05 | Stale base | R on V0 | Wrong version or hash | Submit then correct | Reject first, accept corrected input | Base join and free slot | N08 |
| U06 | Profile mismatch | R on P | Different feature digest, format or config | Submit each | Reject without accepted row | Immutable profile | N08 |
| U07 | Sample bounds | R empty | Zero or 10000001 examples | Submit each | Reject both | ck_update_size | N08 |
| U08 | Missing bytes | Staged X1 | Absent immutable key | Validate acceptance | Stop and audit | No dangling acceptance | N12 |
| U09 | File rollback | Published synthetic X1 | Inject database rollback | Reconcile storage | Unreferenced key flagged, preserved | No automatic deletion | N12 |
| U10 | Artifact outer bound | R empty and candidate model | Zero or 16,385 bytes | Validate and attempt metadata insert separately | Reject both sizes on both paths | ck_update_size and ck_model_size | N03/N12 |
| U11 | Exact CLM1 length | Synthetic approved d = 8 | 113, 114 and 115 bytes, otherwise valid | Parse update and initial model | Only 114 passes length gate | 50 + 8d even below cap | N08/N12 |
| U12 | CLM1 context | Synthetic d = 1,024 | Valid 8,242 bytes, d = 1,025, wrong hash, label, endianness or nonfinite value | Validate each separately | Accept only valid bytes | Profile and layout guard | N12/M10 |
| U13 | Multipart budgets | Valid CLM1 | Metadata 8,193 or total 32,769 including overhead, false or absent length header | Stream each body then retry within limits | Reject oversize before registration, permit corrected request | Actual byte counters | N04 |
| U14 | Profile cap | Synthetic approved limit L below SQL ceiling | L, L + 1, epoch-inflated count, missing policy | Validate independently with known synthetic eligibility | Accept L, reject excess or missing policy, flag unverified client assertions | Approved unique eligible examples only | N08/M08 |
| M01 | Unique version | V1 registered | Second V1 in S | Insert | Reject | uq_model_version | N08 |
| M02 | Unique producer | R produced V1 | Another version with same R | Insert | Reject | uq_model_producer | N08 |
| M03 | Session lineage | Other session round | S with unrelated producer, then wrong same-session version | Register | Reject both | Composite FK and version guard | N08 |
| M04 | Initial lineage | Empty registry | Zero with producer, positive without producer, then bare zero | Insert independently | First two fail, third valid | ck_model_origin | N08 |
| M05 | Publication gate | Pending V1 | RPC ack, inclusion only, wrong digest or nonzero result | Attempt confirmation and release | No AVAILABLE transition | T14 and T15 | N10/N12 |
| M06 | Tamper quarantine | Available V1 | Altered byte, then restored original | Read and review recovery | Suppress release, restore only after audited verification | Immutable committed digest | N12 |
| R01 | Last contributions | Only X1 accepted | Parallel X2 and X3 before cutoff | Race acceptance with freeze | Exactly three inputs, one ordered F and one job | Round lock and manifest PK | N08 |
| R02 | Schedule deduplication | F with queued job | Same operation key twice | Schedule concurrently | One logical job | uq_job_operation | N08 |
| R03 | Lease expiry | Claimed job and claimed intent | Expired owner | Reclaim from two workers | One new owner and higher generation per record | Lock and fence | N03/N10 |
| R04 | Stale completion | Reclaimed work | Old generation or expired same owner | Commit model or delivery | Zero fenced rows, rollback effects | Owner, generation and clock | N08/N10 |
| R05 | Atomic intent | Staged V1 and proofs | Fail before outbox insert | Register and reconnect | No candidate, proof or intent from failed unit | T10–T12 atomicity | N10 |
| R06 | Event uniqueness | E registered | Same chain and event, changed bytes | Dispatch competing insert | Conflict, original retained | Outbox PK and digest | N10 |
| R07 | Unknown sequence | Two intents, one signer | Timeout after first send | Race reservation and restart | Second waits, original bytes retained | One pending sequence | N10 |
| R08 | Lost database commit | Ledger double confirms E | Fail T14 before commit | Reconcile twice after restart | One confirmation, one advance, no second event | Trusted matching outcome | N10 |
| R09 | Rejection | Signed E | Definitive rejection | Reconcile then claim next | Halt signer, preserve slot | No guessed progression | N10 |
| R10 | Crash before send | Reserved or signed E | Worker loss at each point | Restart and claim | Resume same sequence, reuse any saved envelope | Stable bytes and identity | N10 |
| R11 | Nullable hash | Multiple reserved signers | Two absent hashes then same non-null hash | Persist both stages | Nulls coexist, digest duplicate rejected | uq_tx_hash | N10 |
| R12 | Queue concurrency | Two due jobs | First row locked | Claim on second connection | Skip locked job, claim other, later recover first | Short queue transactions | N03 |
| R13 | Concurrent freeze | Two accepted rows and two workers racing final X3 | Same valid submission twice, shuffled arrival | Interleave T07–T09 and reconnect | One triple in hospital UUID ASCII order, one digest, one job, one original receipt | Parent lock, manifest PK, operation key | N03/N08 |
| R14 | Distinct manifest identities | H1 accepted | H2 reuses H1 submission UUID, then a fresh UUID | Submit both then attempt repeated leaf | Reject collision without leakage, accept fresh submission, reject duplicate leaf | uq_update_submission and uq_entry_update | N08/N11 |
| R15 | Complete signed size | Version 1 synthetic envelope | Otherwise valid 4,096 and 4,097 bytes including signature | Validate before persistence and dispatch | Only first fits, no truncation or oversized broadcast | Exact signed bytes | N10 |
| R16 | Signer bounds | Valid chain and signer | Empty, non-ASCII or 65-character ID, sequence 0 or 9007199254740992, signature decoding to 63 bytes | Validate variants and valid upper limits separately | Reject invalid variants, stop cursor at upper bound | ASCII, safe integer, decoded signature | N09-A/N10 |
| R17 | Rejected sequence | Rejected E with trusted unchanged cursor | Competing new event and altered bytes | Attempt reuse and advance after restart | Both blocked, original tuple retained, only approved identical retry eligible | Unique signer sequence and HALTED guard | N09-A/N10 |
| R18 | Unresolved send | Timeout after sending E | Conflicting observation then matching committed evidence in separate runs | Restart and reconcile | Conflict halts, matching success alone advances once, no regenerated bytes | Original event, sequence, hash and signed bytes | N09-A/N10 |
| A01 | Proof linkage | F and another round | Foreign update, absent leaf, reversed path | Insert wrong entry, attach proof, verify altered proof | Reject each at FK or verification | Same-round membership and bound root | N11 |
| A02 | Exclusive batch | Event already covered | Same audit ID in next batch | Insert membership | Reject second batch unit | uq_checkpoint_member | N13 |
| A03 | History retention | Referenced update and audit | Runtime account | Attempt deletion in disposable fixture | Permission denied and history intact | Least privilege and restrictive links | N14 |
| A04 | Batch recovery | Registered checkpoint | Wrong digest then matching committed evidence | Reconcile separately | Wrong fails, exact batch alone gains confirmed status | Ordered digest and T14 | N13 |
| A05 | Metric identity | One imported run | Same metric code twice | Import duplicate | No partial metrics | Run and code PK | N03/M12 |
| A06 | Undefined metrics | Valid comparison | Zero, NULL with reason, NULL alone, nonfinite input | Import isolated values | Preserve first two separately, reject others | Finite and undefined rules | N03/M12 |
| A07 | Provenance | Federated model on P | Wrong profile or patient-level fields | Import | Reject before persistence | Scope, ownership and privacy | N14/M12 |
| A08 | Encoding parity | Fresh schema | Known UUID and digest, short binary, differing case identifiers | Round-trip via selected driver | Exact bytes and case, reject short input | No padding or swapping | N03 |
