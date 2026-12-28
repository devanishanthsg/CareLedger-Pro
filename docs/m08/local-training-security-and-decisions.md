# M08 | Open decisions and failure controls

All decisions pending. Science means joint research approval from Monish and Nishanth. Engineering means implementation and peer review. Privacy means data-owner authorization. G03 means joint contract review. Read with the [state audit](global-state-and-optimizer-policy.md) and [budget](scientific-experiment-protocol.md).

## Decision register

| ID | Existing behavior and issue | Recommendation, alternative and scientific trade-off | Security and resources | Approval and acceptance test |
| --- | --- | --- | --- | --- |
| A | State.zero exists. Which start? | Common zero minimizes confounding. Random starts probe sensitivity but add variation. Central warm starts bias access | Verify common parent, zero draw cost versus another run | Science. Compare all initial bytes and independent buffers |
| B | Logistic train is pooled and config-bound. Reuse level? | Reuse checked numerical semantics. A new solver offers flexibility but breaks direct comparability | Avoid new dependency surface. One worker, float64 copy | Engineering and science. Match reference synthetic epoch under identical settings |
| C | State accepts arbitrary compatible arrays. Who restores? | Restore both arrays independently. Sharing saves copies but risks cross-site contamination | Check registry and trusted digest. O(width) copy | Engineering. Nonzero round trip, reject wrong config and verify parent unchanged |
| D | New estimator each epoch. What persists? | Preserve resets and carry only parameters. Continuous counters can improve continuity but change trajectory | Avoid stale optimizer state and persistent buffers | Science. Trace epoch counters and restart across calls |
| E | Historical epoch restrictions differ. How much exposure? | One local epoch reduces drift. More can save rounds but increase site bias | Cap passes to prevent runaway compute. More communication for fixed visits | Science. Reconcile fits, visits and rounds |
| F | Locked rates and penalties vary. Retune? | Freeze per context for pairing. Search might adapt to drift but adds selection bias | Allowlist values, no search storage or extra fits | Science. Verify identical approved pairs across arms |
| G | Existing order omits round and site. How vary? | Domain-separated deterministic schedule supports replay. Reusing one seed is simpler but correlates orders | No patient keys. Two small hashes per epoch | Engineering and science. Test stable paired orders and collision checks |
| H | Balanced weights optional. Which objective? | Unweighted baseline preserves empirical frequency. Balance may assist minorities but shifts risk | Avoid class-count exposure and extra weight vector | Science and privacy. Reject unspecified weights |
| I | Two classes mandatory. What if missing? | Abort to preserve protocol. Skipping improves availability but biases participation | Coarse failure hides class detail. No replacement fits | Science and G03. No release on single class |
| J | Small heart sites pass shape checks. Is evidence reliable? | Flag uncertainty and limit claims. Pooling stabilizes estimates but masks local variation | Suppress small cells, no extra extraction | Science and privacy. Stress synthetic sparse fixtures and verify suppression |
| K | Finite State checks exist. How handle invalid updates? | Reject fully. Clipping retains participation but changes estimator | Validate before serialization, O(width) scan | Engineering. Inject invalid shapes, NaN and infinity |
| L | No cancellation protocol. When stop? | Deadline with cooperative boundaries. Separate worker may enforce termination but adds memory and sensitive IPC | Discard late output, count interrupted work | Engineering and G03. Simulate late native return and cleanup |
| M | Scope has count, metadata omits it. How weight? | Authorized observation count preserves example objective. Equal sites emphasize small cohorts | Restrict count disclosure. Constant-size metadata | G03, privacy and science. Reject forged, repeated or group-based counts |
| N | Revision 1 serializes full State. Delta? | Full state reuses validator. Delta highlights change but needs parent reconstruction and rounding review | Bind payload hash, limit 16 KiB. Dense delta similar size | G03 and engineering. Round-trip or reject altered payload |
| O | Reconstruction temporary. How long retain? | One approved operation across epochs avoids repeated replay. Per-epoch reconstruction narrows lifetime at high cost | Sequential buffers, release aliases, no disk cache | Privacy and engineering. Verify expiry and exception cleanup |
| P | No round identity in State. How prevent reuse? | Explicit operation lineage. Bare hash is smaller but identical states can recur across rounds | Bounded deduplication per session, reject stale parent | G03 with N08/M09/M10. Reject duplicate and foreign rounds |

## Update validation and failure semantics

Recommend complete local parameters only as primary. Before release require authorized active session, current parent version and fingerprint, exact operation ID, completed epoch and visit budget, unchanged parent, valid count and all [model gates](local-training-architecture.md). Serialize canonically, enforce the byte cap, recompute SHA-256, reload against expected spec and check config and byte equality. A valid hash proves neither honest training nor benign updates. No poisoning resistance, differential privacy or secure aggregation claim.

Missing or closed client, invalid scope, unauthorized task, wrong feature or parent, incompatible config and non-finite input fail before fitting. Native failure, exhaustion, interruption, incomplete epochs or invalid output invalidate the whole operation. Signal cancellation on deadline and prevent release immediately. A cancellation request cannot guarantee native termination. Keep operation quarantined until worker completion is confirmed. Check deadlines before and after each epoch and before release. Never reuse a busy scope. Discard late results. Close and drop references after termination, report only coarse failure category externally if approved. No traces, clinical values, parameters or retry without authority.

## Threat and failure register

The middle column describes existing protection only. The next column is deferred work.

| Risk | Existing safeguard or gap | Proposed control | Future negative test |
| --- | --- | --- | --- |
| Parent mutation | State owns immutable bytes | Compare parent before and after | Mutate extracted arrays |
| Cross-site access | Ready client requires exact Scope | Bind site to operation | Present another site's handle |
| Wrong disease or feature | Registry digest | Match scope, parent and policy | Swap feature revision |
| Invalid parent | Type and shape checks | Authenticate expected version | Substitute compatible foreign state |
| Corrupt serialization | Strict canonical loader | Trusted hash and size gate | Truncate, duplicate keys, exceed cap |
| Non-finite parameters | Constructor checks | Recheck on output | Inject infinity |
| False count | Local shape checks | Reconcile against trusted allocation and authorized site | Supply Boolean, zero or stale count |
| Unauthorized training | Operator opt-in only | Separate approval and bounded authority | Missing or revoked grant |
| Wrong configuration | Closed validators | Compare policy digest | Substitute valid different penalty |
| Incomplete output | No operation status yet | All-or-nothing release | Interrupt final epoch |
| Stale replay | No round binding yet | Session and operation deduplication | Resubmit accepted update |
| Dataset leakage | Immutable views may survive closure | Limit recipients and retention | Try stale scope and inspect logs |
| Resource exhaustion | One numerical thread requested | Admission caps and deadline | Simulate memory failure |
| Unreproducible ordering | Explicit epoch permutation | Pin versions and schedule | Change seed or library metadata |
| Parameter disclosure | Client metadata excludes parameters | Restricted recipients and no payload logging | Inspect success and error diagnostics |
