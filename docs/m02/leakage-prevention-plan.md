# M02 | Leakage prevention and federated compatibility

## Freeze before fitting

1. Approve endpoint, as-of time, features, fixed codebook rules, eligibility, grouping, assignment objective, minority support and seeds per study. The preliminary audit precedes this freeze. No model-guided selection from aggregate findings.
2. Keep all encounters of each readmission patient together across simulated hospitals, partitions and validation folds. Do not order by encounter number. No verified hospital membership follows from these identifiers.
3. For BRFSS construct a deterministic local tuple from ordered eligible predictor tokens under fixed schema rules, including explicit marker states. Exclude the outcome and all learned representations. Keep each tuple together even when its labels differ. Do not drop repetitions. Recheck group sizes, class support and overlap after any feature-policy change. This tests unseen patterns and may shift prevalence. It cannot guarantee person separation. For Cleveland assess repeated patterns and unknown identity limits before approving allocation.
4. Freeze the restricted group registry, verify zero prohibited intersections, reconcile counts and test per-client support. A failed feasibility check triggers protocol review before evaluation. Never search seeds for favorable scores. Sites are simulated. Evaluate within-client generalization separately from a held-out-site design.
5. Learn statistics only from each training fold. This covers imputation, category discovery, rare-level thresholds, scaling, balancing and feature selection. Apply unchanged to validation. After decisions freeze, refit only on authorized development data and evaluate once on the untouched test set. A changed endpoint or population requires a new version with an explicit comparability review.

## Consistent representation

Follow the [shared baseline](../project-baseline.md), [contract registry](../../contracts/contract-registry.md) and [open corrections](../../contracts/corrections-register.md). C-FIX-01 remains unresolved for C06, C08 and C12. M03 and jointly approved contracts must define final transformations and distribution. Do not invent an API here.

Require identical feature names, units, ordering, dtypes, categories, missing and unseen slots, transformation parameters, target orientation and model input width for a given study. Different local scales or category orders change the meaning of averaged coefficients. Require a verified version and digest of the same approved specification at each participant. Check synthetic reference outputs before joining. Reject incompatible clients or stale state before fitting or averaging.

- **Preferred fixed option.** Use source-defined categories, fixed units and prespecified transformations where scientifically defensible. Reserve deterministic unknown slots. This avoids learning cross-client statistics but requires review of coverage and suitability.
- **Conditional shared-statistics option.** If needed, use approved protected aggregation of training-only counts and stable moment summaries weighted by valid observations per field. Define missing handling, zero variance, numeric stability, minimum disclosure support and participating clients first. Distribute the same frozen parameters to all clients. Never average local medians as a global median. Do not disclose small cells or raw rows. Defer this option absent privacy, threat-model and transport approval.
- **Centralized comparator.** Only in a separately authorized local research simulation, fit on the designated centralized training partition. Keep its state separate from federation. Use matched evaluation assignments and disclose representation differences. Never pool hospital records to manufacture federated parameters or use held-out clients in fitted statistics.

Test by changing synthetic held-out values and checking that training state is unchanged. Test permuted columns, unseen categories, constant features, crossing groups, incompatible versions and insufficient support. No federated privacy guarantee is implied.
