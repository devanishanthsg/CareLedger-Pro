# M11 | Synthetic comparative runner

[Orchestration](../../experiments/comparative_runner.py) accepts no dataset path,
user arrays or genuine provider. The trusted fixture provider generates six float32
numerical columns with deterministic modular values, a unique index coordinate
and a small alternating signal. Class 1 is the odd index. Training indices 0–59
form three disjoint contiguous ranges with counts 20/20/20 or 30/18/12, always
in sim-a/b/c order. Validation indices 60–71 are shared across scores. Each
range contains both classes. No testing population exists. These target proportions
exercise M07 scenario names without claiming a genuine allocation or patient identity.

## Arms

- Local only starts six independent state histories at zero and chains only each
  site's own canonical bytes. Three one-epoch fits per trajectory. Score each
  final model separately. No averaging of predictions or local models.
- Central uses one explicitly authorized offline fixture union with no site
  identity. Reuse logistic.epoch_order for passes 0–2, carrier settings and the
  existing SGDClassifier algorithm, preserving weights and bias between fresh
  one-pass estimators. Calling logistic.train directly would consume the full
  carrier epoch count. The pooled result is shared only because the closed plan
  fixes the same rows, order, preprocessing, optimizer, seed, validation and
  evaluation rules across both scenarios. No arbitrary cached model is accepted.
- Federation uses one protected M10 Registry per scenario. Publish zero, retrieve
  current bytes, check distribute against an independent operation, then train
  through M08. The issuer creates each scoped HospitalClient and closes it in
  finally before returning any result. Later scoring or publication failures
  therefore hold no open client. The aggregation path sees completed full Result
  envelopes only. Independent Expected operations derive from the schedule and
  verified parent. Require partial=False and quorum 3.

M08 runtime files are unchanged. Its Budget permits two uses per profile, site and
scenario. One subordinate synthetic Budget per round covers the local and federated
uses together, 12 calls and 240 visits per round. The single M11 persistent ledger
limits the entire run. These are distinct from the historical M08 matrix, which
remains disabled. One epoch per fit, seed 42, binary logistic heart-minimal-v1,
float64 parameters and canonical revision 1 throughout.

## Reconciliation before execution

For each publication M09 admit and aggregate perform one primary weighted mean.
Explicit verify_candidate reconstructs once. M10 build_manifest and Registry.publish
via Lifecycle.accept each invoke _prepare and reconstruct once more. Thus six rounds
across two scenarios require six primary calls and eighteen reconstructions.
No extra successor verification is requested. M10 recovery checks committed
integrity without reconstructing a numerical aggregate. Two zero publications
and six successors should give four versions per registry.

Each site arm visits 60 rows per scenario per pass summed over sites, giving
360 visits per arm. The pooled arm adds 180. Expected fits are 18 + 3 + 18.
Score six final local models, one shared central model and six global checkpoints.
The shared binary evaluator uses positive probability >= 0.5, confusion rows
for true labels 0 and 1, accuracy, precision, recall, F1, balanced accuracy,
ROC-AUC, Brier score and non-interpolated average precision. Undefined values
are null with reasons. Trapezoidal PR area is separate. No bootstrap.

## Measurement

[One-shot driver](../../experiments/synthetic_integration.py) profiles actual
optimizer entries and row lengths, direct and nested aggregates, registry commits
and metric calls. Completion requires exact totals and zero remaining counters.
Phase elapsed times include accounting and monitoring. CPU overlaps wall time.
Wall timing covers the engineering run after imports through reconciliation.
Peak working set is process-wide. Temporary storage sums logical file lengths
at staging checkpoints including accounting. Resource checks are cooperative,
not OS quotas. Payload pairs are canonical downlink and upload lengths in schedule
order. No transport or real network cost is measured. Only synthetic aggregate
scores and operational evidence are public. No model bytes or predictions persist.
