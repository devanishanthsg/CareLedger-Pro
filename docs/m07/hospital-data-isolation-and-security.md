# Hospital isolation and security

Read with the [client architecture](hospital-simulation-architecture.md) and [allocation protocol](scientific-partitioning-protocol.md). Existing M02 authenticates replay and restricts grouped access. Existing model checks validate state. Every site-specific control below is proposed and untested.

## Storage and disclosure

Keep one immutable collection under D:\CareLedger-Pro-data with existing retained artifacts at their [inventory locations](../m06/integrated-verification-evidence.json). Never overwrite them. Future restricted paths relative to that external root:

- simulation/m07/private/<study>/<scenario>/ for an aggregate replay manifest and one private assignment fingerprint. Reconstruct scoped A/B/C views in memory. No persisted membership lists, per-row digests, token maps or site dataset copies.
- simulation/m07/tmp/ for restricted atomic manifest staging only. Drop in-memory assignments after authorized use. Remove owned temporary output on success or failure. Quarantine inconsistent evidence for authorized review. Retain approved manifests through reproducibility review then dispose under team policy.
- simulation/m08/artifacts/ for separately approved future states with run and site separation. Never commit parameters. No directory creation in Task 01.

Use operator-only permissions and a trusted issuer. No user-supplied paths. Same-host permissions do not protect against a privileged operator. Model updates and counts may leak information. Limit recipients, prohibit raw debug output and require disclosure review before any release. Public evidence may include method, version, tolerances, reviewed aggregate deviations and pass/fail. Suppress sparse cells and complementary counts that permit subtraction until a disclosure policy is approved. Keep all membership evidence out of Git, browser, blockchain, coordinator and logs.

## Private replay receipt

Bind algorithm/version, environment and generator version, sorted source SHA-256 map, eligibility, outer version/seed/assignment SHA-256, study, scenario, seed, rational targets and tolerances, ordering and tie policy IDs, ordered sites, counts per site by class and unit, and transient site vector in training source order. Exclude feature width and ephemeral keys. Encode one JSON object using ASCII keys and values, sorted keys recursively, compact comma and colon separators, integers only for numbers, fractions as reduced numerator/denominator pairs, arrays in declared order, UTF-8 without BOM or trailing newline. Reject duplicate keys and unknown fields.

Compute SHA-256 over these bytes in private memory. Persist only metadata and the overall digest. Compare independent reconstruction with the protected approved receipt before issuing views, including across compatible feature variants. A hash alone supplies neither secrecy nor authority. Protect the trusted reference separately from writable staging. Fail closed on drift, revoke scopes and replay from the original approved inputs only after investigation. Never silently replace a reference.

## Threats and required negative tests

| Hazard | Future safeguard and rejection test |
| --- | --- |
| Cross-site read or malformed identity | Bind exact allowlisted ID to issuer and run. Reject aliases, forged references and A requesting B |
| Wrong task or stale model | Require exact task, round and state provenance. Reject swapped states |
| Schema mismatch | Match ordered digest, revision, dtype and shape. Reject reordered equal-width columns |
| Patient split | Check one destination per unit. Reject mixed-label encounters assigned apart |
| Missing or duplicate | Compare private occurrence coverage bit by bit. Reject compensating omission and duplicate |
| Evaluation leakage | Hardwire training access. Reject validation and test selectors before opening streams |
| Modified manifest | Recompute against independent trusted receipt. Reject changed counts, vector or source |
| Population extraction | No unrestricted iterator for orchestration. Reject bulk export, token logging and incomplete stream use |
| Non-finite inputs | Check every projected batch and returned state. Abort on NaN or infinity without logging values |
| Unreproducible assignment | Compare exact replay under pinned environment. Reject changed ordering or seed |
| Misrepresented sites | Require simulated-site captions and provenance review. Block real partnership, clinical or external validity claims |
