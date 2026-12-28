# M06 Task 02 · Shared engine contract

The readmission task uses machine_learning.feature_engineering.readmission.MINIMAL and EXPANDED. See [ordered inputs and hashes](model-architecture.md). The registry validates the complete ordered specification. The first 13 expanded coordinates reproduce the minimal representation.

| Identity | Feature width | Coefficients | Intercept | Raw float64 bytes | Synthetic JSON bytes |
| --- | ---: | --- | --- | ---: | ---: |
| readmission-minimal-v1 | 13 | (1, 13) | (1,) | 112 | 671 |
| readmission-expanded-v2 | 25 | (1, 25) | (1,) | 208 | 900 |

Use machine_learning.models.config.ReadmissionConfig explicitly in State.zero(spec, cfg) or State(spec, cfg, coef, intercept). Default seed 42, eta0 0.001 and alpha 0.0001. The frozen type permits only seeds 42/123/2026, eta0 0.001/0.01, alpha 0.0001/0.001, ten epochs and threshold 0.5. Config remains diabetes-only and HeartConfig still accepts ten or fifty epochs. Check state.check(spec) before consuming defensive copies from state.extract().

Use logistic.train(spec, initial, x, y, sample_weight=None) on finite dense float32 coordinates and aligned two-class integer labels after [verified extraction](grouped-training-access-contract.md). External PCG64 ordering uses [seed, 0, 0, epoch] starting at zero on each call. Each pass initializes a fresh constant-step log-loss estimator with the preceding float64 coefficients and intercept. L2 shrinks coefficients only. Intercept enabled, one CPU thread, no internal shuffle, averaging, warm start or early stopping.

Primary fits are unweighted. For approved sensitivity work only, pass logistic.balanced_weights(y_fit)[y_fit] as sample_weight. Each class receives half the fitting mass. Keep evaluation labels outside this calculation. Weighted probabilities have no demonstrated clinical calibration. Single-class training remains unsupported.

logistic.probabilities(spec, state, x) returns columns [1−p,p]. logistic.classify includes p = 0.5 in class 1. Use serialization.dumps(state) and fingerprint(state) for revision-one compact sorted UTF-8 binary64 hex JSON and SHA-256. Signed zero is normalized. Limit 16,384 bytes. Check independently trusted size and digest before loads(raw, expected). Only the expected registered identity selects the configuration type. Require exact canonical reserialization. No retained readmission state was produced.
