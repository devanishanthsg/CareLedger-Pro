# M11 Task 03 Stage C — Cleveland comparative pilot

Monish authorized one completed execution of the [frozen plan](heart-pilot-plan.json)
at Stage B revision `46300c55771b1dc81da3b1be0e8f76e70a17a118`.
Canonical SHA-256 excluding the terminal LF was
`dd5dba1c14dbc0a4a98dbcf50d7491b32d6cb4faa54d6585ae2e265788a54b03`.
The single-use authorization is spent. No retry or new execution is permitted
under that decision. Nishanth's review and scientific disclosure review remain pending.

## Protocol and execution

One authenticated multi-study partition session released only Cleveland training
and validation features. The provider checked source identities, assignment,
counts and the prior allocation summary. The successful fixed path implies seven
full and four additional heart fingerprint passes, with one diabetes, three
Cleveland and two readmission row scans. These follow the audited call path,
without independent runtime counters for each scan. Other studies served
provenance only. The 44 reserved observations had no supervised extraction.

One extraction per eligible split produced 216 training and 43 validation
vectors of six Float32 features under heart-minimal-v1. Two allocations and
two deterministic rechecks used seed 7101, whole predictor-pattern groups,
equal thirds and 50/30/20 targets. Both passed conservation, both-class and
historical checks within 0.02 share and 0.03 prevalence deviation.

Binary logistic SGD used zero initialization, Float64 parameters, seed 42,
constant learning rate 0.01, L2 alpha 0.001, no class weights and one epoch
per fit. The offline pooled reference was shared after identity checks.
Each scenario used three independent local trajectories and three rounds
of sample-weighted FedAvg with complete participation. No ensemble was built.

| Arm | Fits attempted / completed | Training visits | Scores attempted / completed | Prediction visits |
| --- | ---: | ---: | ---: | ---: |
| Pooled | 3 / 3 | 648 | 1 / 1 | 43 |
| Local | 18 / 18 | 1296 | 6 / 6 | 258 |
| Federated | 18 / 18 | 1296 | 6 / 6 | 258 |
| Total | 39 / 39 | 3240 | 13 / 13 | 559 |

The checksummed ledger ended complete at 60 of 60 reservations with zero
remaining allowances. All 24 nested charges completed, six each for primary,
candidate verification, manifest construction and acceptance. Two initializations
and six successor publications succeeded on their first attempts. No test
evaluation, tuning, bootstrap, additional seed or model selection occurred.

## Verification and resources

- Criteria 1–6 passed. Git ancestry, branch equality, canonical plan and 59
  source bindings matched. A Windows Job Object contained the process tree
  before startup. Timeout and memory termination were tested on disposable
  processes. Native Windows PowerShell module lookup enabled the unchanged ACL
  checker. Protected operator-only storage and the decision were verified.
- Criteria 7–20 passed through the provider assertions, completed schedule,
  ledger reconciliation and 13 retained metric summaries, each with a
  confusion total of 43. No further scoring or source replay was used.
- Criteria 21–23 passed. Recovery verified two four-version chains and parent
  links. Six local and one pooled payload round-tripped, yielding 15 logical
  references including both final federated models. The private inventory
  includes plan, decision, consumption evidence, ledger, checkpoints, aggregate
  metrics and resource records. Operator-only ACLs were checked throughout.
  Prior evidence timestamps showed no writes and the earlier spent marker matched.
- Criteria 24–25 require documentation-only publication and direct remote
  equality verification after commit. See the execution report for the outcome.

The synthetic regression suite completed 504 tests in 119.234 s with 503
passes and one exhausted-matrix skip after a sandbox temporary directory
permission error. The genuine job took 286.608 s elapsed and 274.078 CPU s.
Sampled aggregate working set peaked at 241,819,648 bytes with a 25 ms polling
interval plus collection time. Short spikes may escape sampling. The pilot
reported a process peak of 208,314,368 bytes and 260 CPU s. Numerical threads
were limited to one.

Authentication took 255.628 s, extraction and transformation 0.335 s and
allocation 0.032 s. Fit phases took 0.166 s pooled, 2.157 s local and 4.878 s
federated. Registry initialization took 1.788 s. Publication took 6.685 s
including aggregation, verification and registry updates. Isolated timings
for those substeps were unavailable. Serialized payloads totaled 9,432 bytes
in each direction, excluding network and transport overhead.

Combined logical storage grew from 331,587,936 to 331,625,893 bytes before
documentation, counting the environment once. Private growth was 37,957 bytes
including 37,796 in the pilot inventory. The pre-results storage checkpoint
was 31,878 bytes. The exact transient peak was unmeasured. Reservation checks
kept staged writes within the 1 MiB evidence and 10 MB temporary budgets.
Free space after execution was 68,929,314,816 bytes. No dependencies were added.

## Scientific handover

Average precision was primary and distinct from trapezoidal PR area. Thresholded
metrics used 0.5. Round histories and aggregate results remain restricted.
The common small validation set, single seed and simulated hospitals limit
interpretation. Predictor grouping does not establish patient-level isolation.
The design cannot establish clinical validity, significant superiority or
independent test performance. The pooled comparator is offline only.

Ready for Task 04 review. Open questions include sensitivity to allocation,
stability across seeds and generalization beyond Cleveland. Further experiments,
disclosure and reserved testing require separate authorization.
