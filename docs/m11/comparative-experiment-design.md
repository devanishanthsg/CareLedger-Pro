# M11 | Matched comparison design

Proposed execution only. Apply [study definitions](research-protocol.md) and
[authorization gates](privacy-and-experiment-authorization.md) first.

## Fixed controls

Use M07 whole-group SHA-256 allocation v1, seed 7101, sim-a/b/c in that order.
iid-proxy targets 10/30 each. quantity-skew targets 15/30, 9/30 and 6/30.
Require both classes, maximum absolute share error 0.02 and prevalence drift 0.03
from the common outer-training rate. Preserve all groups, no seed search or
redistribution. Balance is approximate. Unequal volume does not demonstrate strong
label or feature shift. Membership and deterministic order can also change, so
scenario differences cannot be attributed solely to volume. New skew needs approval.

Freeze M02 outcomes and partitions. Apply identical M03 float32 transforms with
training-only fitting where required. Exclude identifiers, group tokens and labels
from predictors. Verify feature ordering, revision and alignment before use. Never
derive preprocessing from validation. Use canonical zero coefficients and intercept,
binary classes [0, 1], float64 model parameters and revision 1. Keep the M08
unweighted fresh-per-epoch policy and fixed step/L2 pairs for proposed primaries.

| Study | Step | L2 |
| --- | ---: | ---: |
| Diabetes | 0.01 | 0.0001 |
| Heart | 0.01 | 0.001 |
| Readmission | 0.001 | 0.001 |

These are matched short-budget runs. Historical fitted models and carrier epoch
metadata do not define starting weights or training budgets. Use three passes with
one new estimator per pass initialized from prior parameters. Record software,
row order rule, seed derivation, actual visits and convergence diagnostics.

## Arms

**Local only.** Three independent site trajectories per scenario. Each starts at
zero and uses only its own allocated training rows. Use the same approved ordering
and estimator seed schedule as the corresponding federated site and round.
Each subsequent pass receives only that site's previous state. Keep parent chains
isolated. M08 Operation seed derivation omits session and parent digest, enabling
paired streams within scenario. Require separate scope and authority for local
continuations. No aggregation. Evaluate each final model on the common validation
population. Mean AP summarizes three scores. Never pool predictions into an ensemble.

**Centralized reference.** Offline only. Use the same eligible union once in frozen
source order before deterministic per-pass shuffling. Use one fresh single-pass
fit at each of three steps and match initialization, loss, step, penalty and seed
family. Specify a scenario-independent pooled permutation stream before approval.
This needs an authorized pooled training path, not a fabricated hospital operation.
Reuse one result and one final score across scenarios only if study, rows, ordering,
feature digest, validation set, seed, configuration, code and budget are identical.
Otherwise stop and revise the budget. No hospital transfers to a deployed server
or extra persistent pooled copies.

**Federation.** Require all three hospitals even though M09 supports pairs.
For each study, scenario and approved seed use a separate authorized session.

1. Bind experiment identity to the approved plan. Use M10 Lineage, initial_record
   and Registry.initialize in a protected root. Retrieve the committed parent
   with get(lineage_id=..., feature=...).
2. Before release issue independent M08 Operations with session, scenario, site,
   policy, round 1–3 and actual parent version and fingerprint. Check distribute
   against trusted authority. train_local takes canonical payload bytes and restores
   internally. An extra distribution check is not a second logical download.
3. The trusted issuer obtains the exact live M07 HospitalClient and Scope. Call
   train_local(client, scope, payload, operation, trusted=..., budget=...) only
   under a future approved genuine policy. The issuer must close every client in
   a finally block on success, failure or cancellation and release arrays and views.
   Do not rely on train_local for cleanup. Abort on incomplete streams or cleanup failure.
4. Collect full completed Contribution envelopes with the Result, one epoch and
   verified visits. Require independent Expected counts, Context with partial=False
   and quorum 3. Call admit, then aggregate with snapshot. Weight coefficients and
   intercept by eligible training counts divided by total training count.
5. Call verify_candidate with the snapshot and originals. Call build_manifest,
   then Registry.publish with stable request ID, trusted context, originals and
   manifest. Keep evidence stable through confirmation. Stop on missing or
   incompatible contributions. Reconcile Unconfirmed against the same request
   before any further work. No automatic optimizer replay.
6. Score each committed round on validation under explicit authority. No adaptive
   stopping. End after round three. No ledger, backend availability or network claim.

Each site visits its own rows three times per scenario and arm. Each complete
system visits three times the study training count per scenario and arm. Separate
optimizers, changing parent states and different orderings need not trace the same
trajectory as pooled optimization. Compare paired performance and measured cost,
without treating shared central scores as independent replicates.
