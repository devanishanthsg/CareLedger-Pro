# M09 | Future numerical verification plan

Design only. No cases below were executed in Task 01. Use synthetic arrays, explicit trusted fixture metadata and a separate submitted copy. Keep M08 training and real data out of these tests.

Construct compatible nonzero parents and full local states through the existing state types. Use distinctive coordinate patterns and a separate bias signal. Freeze the roster, per-site counts, success records, policy and parent before changing one submitted property at a time. Use the [proposed tolerances](aggregation-specification.md) for arithmetic only. Require exact comparisons for counts, IDs, schema, input bytes and same-environment fingerprint checks.

| # | Future case | Expected assertion |
| --- | --- | --- |
| 1 | Equal counts, distinct states | Each coordinate follows the arithmetic mean |
| 2 | Unequal counts in a 1 to 3 ratio | Larger site has proportionate influence independent of visits |
| 3 | Three hospitals | Include A, B and C once with the correct total |
| 4 | Two hospitals | Approved partial participation accepts A and C without a placeholder for B |
| 5 | One state | Pure numerical identity preserves bytes. Collaborative admission rejects a singleton |
| 6 | Reverse arrival order | Accepted order and corresponding weights follow frozen site order |
| 7 | Every site permutation | Compare all coordinates with the same reference within tolerance |
| 8 | Distinct intercepts with equal coefficients | Bias follows its own weighted reference |
| 9 | Opposite signs and cancellation | Preserve sign where resolvable and meet scale-aware absolute error |
| 10 | Fractional coordinates | Compare with exact rational reference without integer conversion |
| 11 | Real zero coordinates and signed zeros | Keep the contributing site and canonicalize zero |
| 12 | One tiny count beside a near-ceiling count | Positive weights and exact total. Reject excess total, overflow and non-finite rescaling |
| 13 | Identical states, unequal counts | Preserve canonical bytes exactly |
| 14 | Snapshot local inputs | Compare bytes and metadata before and after success and failure |
| 15 | Snapshot trusted parent | Parent bytes, version and digest remain unchanged |
| 16 | Duplicate site or execution ID | Abort even for identical payloads. Reject unauthorized sites and replay |
| 17 | Wrong shapes, dtype, NaN or infinities | Reject malformed coefficients and intercepts before arithmetic |
| 18 | Zero, negative, fractional, Boolean or inflated counts | Reject each, including a positive value inconsistent with the fixture |
| 19 | Mixed disease, profile, order or configuration | Reject even when dimensions coincide |
| 20 | Wrong parent version or digest | Reject each independently, also mismatched session or round |
| 21 | Canonical round trip | Require byte equality. Reject unknown revision, bad hash, duplicate fields and delta payloads |
| 22 | Empty, sub-quorum or failed round | Return no candidate. Include incomplete status and invalid third submission despite two valid sites |
| 23 | Independent oracle | Compare every coefficient and bias to a separately derived reference |
| 24 | All five supported profiles | Repeat valid and negative fixtures independently for each matrix row |
| 25 | Repeat identical frozen inputs | Require matching canonical state fingerprints in a pinned runtime across runs and permutations |

For the independent oracle, represent the exact binary64 inputs as rational numbers, use integer counts and exact sums, then round once for comparison. Do not reuse the proposed kernel's scaling, reduction or weight conversion. Exercise near-limit magnitudes and subnormal values. Record environment versions, fixture identities, maximum errors, rejection reasons and reproducibility results. A tolerance pass cannot excuse a changed fingerprint under a pinned deterministic replay.

Before future release require all applicable cases, baseline regressions, immutable inputs and bounded resource use. Record exceptions for review and stop on discrepancies. Agreement on transport encoding and security remains a separate integration gate.
