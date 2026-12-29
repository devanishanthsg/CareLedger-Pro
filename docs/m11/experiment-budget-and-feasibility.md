# M11 | Proposed execution budgets and feasibility

No experiment is authorized. Exact counts assume all attempts succeed once, no
dropouts, no optional profiles, no retries and [the specified call sequence](comparative-experiment-design.md).

## Units and arithmetic

Pilot is Cleveland heart-minimal-v1, seed 42, two allocations, three hospitals,
three rounds and one local epoch per round. Expanded design uses one primary per
study and proposed seeds 42, 123 and 2026. M08 Policy v1 enforces seed 42 and
one epoch. A reviewed versioned policy and compatible M08–M10 identity handling are
prerequisites for other seeds. Changing session names alone cannot vary the seed.

For one study-seed with N unique training records, a site with n rows makes 3n
visits per local or federated scenario (three visits per row). A fit means one
optimizer fit call. M08 uses one per epoch. Pooled training also proposes three
separate one-pass calls. Local and federated each require 2 × 3 × 3 = 18 calls
and 6N visits. One pooled reference requires 3 calls and 3N visits. Thus 39 calls
and 15N visits. Data preparation and evaluation are counted separately.

| Operation | Heart pilot | Full 9 study-seeds | Remaining if pilot qualifies |
| --- | ---: | ---: | ---: |
| Local-only fits | 18 | 162 | 144 |
| Centralized fits | 3 | 27 | 24 |
| Federated local fits | 18 | 162 | 144 |
| Total fits | 39 | 351 | 312 |
| Accepted round aggregations | 6 | 54 | 48 |
| Verification reconstructions | 18 | 162 | 144 |
| All aggregate calls | 24 | 216 | 192 |
| Global zero publications | 2 | 18 | 16 |
| Global successor publications | 6 | 54 | 48 |
| Final local validation scores | 6 | 54 | 48 |
| Final pooled validation scores | 1 | 9 | 8 |
| Federated round validation scores | 6 | 54 | 48 |
| Total validation evaluations | 13 | 117 | 104 |
| Reserved evaluations | 0 | 0 | 0 |
| Logical training visits | 3,240 | 10,930,185 | 10,926,945 |

Each round requires one primary aggregate. Explicit verify_candidate, build_manifest
via _prepare and Registry.publish via Lifecycle.accept and _prepare each invoke one
verification reconstruction. No extra verify_manifest or verify_successor call is
budgeted. Recovery checks stored hashes without recomputing the weighted result.
Budget three logical uploads and three downloads per round (18 each pilot, 162 each
full). One evaluation scores one model over the full validation set once for all
metrics. No zero-model scoring or bootstrap reinference. Only federated versions
enter the global registry. Pilot reuse requires an unchanged predeclared protocol,
compatible policy identity and verified evidence. Never silently repeat it.

| Training visits | Local only | Pooled | Federated | Total |
| --- | ---: | ---: | ---: | ---: |
| Heart pilot | 1,296 | 648 | 1,296 | 3,240 |
| Diabetes, three seeds | 3,202,038 | 1,601,019 | 3,202,038 | 8,005,095 |
| Heart, three seeds | 3,888 | 1,944 | 3,888 | 9,720 |
| Readmission, three seeds | 1,166,148 | 583,074 | 1,166,148 | 2,915,370 |
| Full | 4,372,074 | 2,186,037 | 4,372,074 | 10,930,185 |

Without pooled reuse add three fits, 3N visits and one score per study-seed.
That requires amended authorization. The pilot alone cannot estimate seed variability.

## Feasibility evidence and stop gates

- [M08 historical smoke operation](../m08/module-closure-report.md) took 444.754 s
  elapsed including preparation, 226.938 s CPU and 0.068 s inside the local call.
  The nested call is not pure optimizer time. Multi-study authentication, group
  reconstruction, allocation and transformation can dominate.
- [M09 synthetic evidence](../m09/module-closure-report.md) averaged 56.94 ms primary
  aggregation and 106.22 ms verification including reconstruction. Forty payloads
  totaled 29,160 bytes. These are neither network costs nor genuine round timings.
- [M10 closure](../m10/task-05-implementation-report.md) measured 6,272 logical bytes
  at registry staging checkpoints, excluding physical overhead. Full history scans
  and synchronized writes require direct measurement as rounds accumulate.

No elapsed-time projection is established. Profile monotonic wall and process CPU
separately for authentication, allocation, transforms, local and pooled optimization,
aggregation, each verification, registry I/O and evaluation. Measure peak process
working set, disk high-water and bytes retained. Separate nested from exclusive
timings. Count exact canonical upload/download lengths and envelope bytes separately.
No transport, retries on a network or bandwidth were measured.

M07 scoped preparation and M08 permit checks are purpose-bound. Propose one
authenticated, bounded session per approved study operation only if full stream
verification, immutable digest binding, site-specific fresh scopes, cleanup and
invalidation on change can be proved. Verify all required sources, including any
cross-study dependencies. Never cache an authorization decision or closed client.
Avoid copying pooled and three client matrices simultaneously. If safe reuse cannot
be demonstrated, stop for redesign or budget required replay explicitly.

Proposed pilot gates for approval, not measured limits of performance: stop at
30 minutes elapsed, 1 GiB working set, 10 MB temporary registry, 3 GB combined
project target or before free disk falls below 1 GiB. Never exceed 4 GB working
storage. Abort on accounting mismatch, unauthorized access, invalid state, missing
site or incomplete evaluation. Require reconciled counts, zero unresolved failures,
reviewed phase timings and separate larger-study memory and time ceilings before
expansion. Do not use favorable validation scores as an expansion criterion.
