# M05 · Binary logistic interface

Use the canonical MINIMAL and EXPANDED specifications from machine_learning.feature_engineering.heart. Their identities, predictors and ordered coordinates remain in the [plan](model-training-plan.json). Minimal represents intake. Expanded represents later workup with uncertain chronology. Both are retrospective research contexts.

| Identity | Feature width | Coefficient shape | Intercept | Scalars | Raw bytes |
| --- | ---: | --- | --- | ---: | ---: |
| heart-minimal-v1 | 6 | (1, 6) | (1,) | 7 | 56 |
| heart-expanded-v2 | 18 | (1, 18) | (1,) | 19 | 152 |

## Construction and training

Use explicit `State.zero(spec, HeartConfig(epochs=50))` or `State(spec, cfg, coef, intercept)`. The default Config remains diabetes-only with 1–10 epochs. Frozen HeartConfig allows integer 10 or 50 epochs, seeds 42, 123 or 2026, eta0 0.001 or 0.01, alpha 0.0001 or 0.001 and threshold 0.5. The exact class must match the expected task. The state owns immutable finite float64 bytes. extract() returns defensive copies. check(expected) verifies feature compatibility.

The shared `train(spec, initial, x, y, *, sample_weight=None)` accepts finite dense float32 rows and aligned two-class integer labels. Use None for M05. The inherited optional pooled weighting path has no heart research evaluation. Inputs are widened to float64. One fresh SGDClassifier per epoch receives prior coefficients and intercept. The constant-step log-loss update shrinks coefficients by L2 and leaves the intercept unpenalized. One CPU thread, no averaging, warm start, internal shuffle or early stopping. External PCG64 uses [seed,0,0,epoch]. Calling train again restarts epoch numbering. Single-class input remains unsupported.

## Inference and restoration

`probabilities(spec, state, x)` returns [1−p,p] per row in class order [0,1] using stable expit. `classify(spec, state, x)` includes equality in the positive decision. A zero model returns 0.5. Input width cannot by itself identify a schema. Callers must bind the correct ordered transform.

`dumps(state)` preserves revision 1 sorted compact UTF-8 JSON, signed zero normalization and binary64 hex. `fingerprint(state)` hashes the canonical bytes. Compare against an independently trusted digest before `loads(data, expected)`. The caller supplies the trusted specification. Registry identity, task, revision, ordered schema digest, dtype, dimensions and classes must agree before config restoration. Duplicate keys, mismatched metadata, unknown fields, nonfinite parameters, invalid shapes, noncanonical bytes and files over 16 KiB fail. Hashes alone do not establish authenticity. G03 interoperability remains unapproved.
