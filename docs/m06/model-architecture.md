# M06 · Proposed readmission model

Monish · review by Nishanth pending. The research endpoint is discharge-time retrospective classification of recorded early readmission among eligible hospitalized patients with diabetes. Each eligible encounter supplies one label. Follow the [cohort and grouping controls](patient-grouping-and-leakage-controls.md).

## Ordered inputs

Reuse machine_learning.feature_engineering.readmission.MINIMAL and EXPANDED, task readmission, class order [0, 1]. Keep the [registry](../m03/feature-registry.json) and [fixed transformations](../m03/readmission-feature-specification.md) unchanged. Coordinates below are one-based.

| Feature identity | SHA-256 | Inputs → width | Coefficients | Intercept | Scalars | Raw bytes |
| --- | --- | --- | --- | --- | ---: | ---: |
| readmission-minimal-v1 | 9bd1bffd02b3a75f2a32b4abe1b1a3a0c292ddc0b88d71cf72f7bfe4901116d5 | 4 → 13 | (1, 13) | (1,) | 14 | 112 |
| readmission-expanded-v2 | e04c68f163682a9f885e9a59aed2c1db0c2fc4a34ebdd1e8712cd7663551d1de | 10 → 25 | (1, 25) | (1,) | 26 | 208 |

Minimal uses age and prior healthcare utilization. Coordinates 1–10 encode age as ascending one-hot decade bands from [0-10) through [90-100). Coordinates 11–13 apply fixed log1p to number_outpatient, number_emergency and number_inpatient in the preceding year.

Expanded retains that prefix. Coordinates 14–17 apply log1p to time_in_hospital, num_lab_procedures, num_procedures and num_medications. Coordinates 18–21 encode max_glu_serum in order None, Norm, >200, >300. Coordinates 22–25 encode A1Cresult in order None, Norm, >7, >8. Preserve literal None as unmeasured, distinct from Norm and invalid nulls. Reject malformed or unknown inputs without imputation. A complete retrospective discharge snapshot is assumed. Individual lab posting times and final tally availability remain uncertain.

## Shared engine compatibility required in Task 02

The [state registry](../../machine_learning/models/state.py) currently accepts diabetes and heart only. Add just the two canonical readmission bindings with their own frozen ReadmissionConfig. Require exact type, task, version, ordered inputs and outputs, feature digest, dtype, classes and dimensions. Preserve Config and HeartConfig behavior. Supply valid no-argument defaults for the serializer's config field check. Require exactly ten epochs, threshold 0.5 and the [protocol](scientific-experiment-protocol.md) grid and seeds.

Use State.zero(spec, cfg) explicitly because the default config is diabetes-specific. State.check(spec) guards compatibility and extract() returns defensive coefficient and intercept copies. Dense finite float32 features widen to float64 for fitting. Parameters are finite immutable float64. Reuse logistic.train(spec, initial, x, y, sample_weight=None) with aligned two-class integer labels. The only optional weights accepted are the exact float64 vector balanced_weights(y)[y].

Use one CPU thread, SGDClassifier log_loss, L2, constant step, intercept enabled, no internal shuffle, early stopping, averaging or warm start. Each epoch uses one fresh estimator initialized from the previous arrays. Apply the same external PCG64 permutation seeded by [seed, 0, 0, epoch] to features, labels and optional weights. Start each independent fit at zero. logistic.probabilities(spec, state, x) returns [1−p,p]. logistic.classify includes equality at 0.5 in class 1.

## Future retention

Task 04 may retain exactly two unweighted primary seed-42 states, one per locked configuration. Derive filenames from the locked ID and seed under these external directories.

- `D:\CareLedger-Pro-data\artifacts\readmission\minimal-v1\`
- `D:\CareLedger-Pro-data\artifacts\readmission\expanded-v2\`

Reuse [serialization](../../machine_learning/models/serialization.py) revision 1. dumps(state) produces canonical sorted compact UTF-8 numerical JSON with normalized zero and binary64 hex. fingerprint(state) hashes those bytes with SHA-256. Limit each file to 16,384 bytes. Publish atomically without overwriting. Keep parameters outside Git. Record source revision and hashes, environment, partition, selection lock, exact identity, config, size, digest and synthetic output digest in aggregate evidence.

Require a trusted independent digest and expected spec before loads(data, expected). Reject noncanonical payloads, duplicate keys, invalid numbers, shape or config drift and cross-task substitution. Require byte-exact round trip, identical reproduction parameters and bytes, then fresh-process synthetic verification of finite ordered probabilities and digest. Fail closed on mismatch. Never initialize fair from-scratch federated comparisons from pooled trained states.
