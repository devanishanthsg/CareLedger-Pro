# M05 engineering handover

Monish owns this handover. Nishanth's review and scientific approval remain pending.

## Bind the transform before loading

Task heart, binary-logistic revision 1. Use machine_learning.feature_engineering.heart.MINIMAL or EXPANDED. Map Cleveland num 0 to class 0 and 1–4 to class 1. Severity is lost. Keep the following dense finite float32 coordinate order from the [plan](model-training-plan.json). Width alone cannot establish identity.

### heart-minimal-v1 · intake

Feature SHA-256 `f5204aefc0c6c75943e2c5d9798df4fcb20e31b64a0f0db7196c8c34be4a834b`

`heart.age.L`, `heart.cp.O.1`, `heart.cp.O.2`, `heart.cp.O.3`, `heart.cp.O.4`, `heart.trestbps.L`

Coefficient shape (1, 6), intercept (1,), 56 bytes of float64 parameters.

### heart-expanded-v2 · later workup, provisional

Feature SHA-256 `9da9c93c594ea14da65bfb34d83d4578ffe40a72afc655fe6b20653db6eec9d7`

`heart.age.L`, `heart.cp.O.1`, `heart.cp.O.2`, `heart.cp.O.3`, `heart.cp.O.4`, `heart.trestbps.L`, `heart.sex.B`, `heart.chol.L`, `heart.fbs.B`, `heart.restecg.O.0`, `heart.restecg.O.1`, `heart.restecg.O.2`, `heart.thalach.L`, `heart.exang.B`, `heart.oldpeak.I`, `heart.slope.O.1`, `heart.slope.O.2`, `heart.slope.O.3`

Coefficient shape (1, 18), intercept (1,), 152 bytes of float64 parameters.

## State lifecycle

From machine_learning.models use state.State, config.HeartConfig, logistic and serialization. State.zero(spec, cfg) starts both arrays at zero. State(spec, cfg, coef, intercept) owns immutable values. Check state.check(spec) and use state.extract() for defensive copies. HeartConfig accepts epochs 10 or 50, seeds 42/123/2026, eta0 0.001/0.01, alpha 0.0001/0.001 and threshold 0.5. Diabetes Config remains distinct with 1–10 epochs.

logistic.train(spec, initial, x, y, sample_weight=None) requires aligned two-class integer labels. Epoch numbering restarts on each call. logistic.probabilities(spec, state, x) returns [1−p,p] for classes [0,1]. logistic.classify(spec, state, x) includes 0.5 in class 1, including the zero state.

serialization.dumps(state) emits compact sorted revision 1 UTF-8 JSON with canonical binary64 hex and normalized signed zero. serialization.fingerprint(state) is SHA-256 of those bytes. Obtain the expected digest and spec through a trusted channel. Check size and digest before serialization.loads(data, expected), then verify exact round-trip bytes. A checksum alone cannot authenticate a sender. The [verification record](integrated-verification.json) separates schema, serialized state and synthetic output hashes.

Run from the project root with external storage mounted. Use only verification mode.

```powershell
.\.venv-ml\Scripts\python.exe -B -m machine_learning.experiments.heart_artifact D:\CareLedger-Pro-data --verify-only
.\.venv-ml\Scripts\python.exe -B -m machine_learning.experiments.diabetes_artifact D:\CareLedger-Pro-data --verify-only
```

Retained bytes are 524 minimal, 754 expanded and 798 diabetes. No parameter payload belongs in Git.

## Integration decisions still required

| Owner | Required action |
| --- | --- |
| M06 | Register a separate readmission task, label policy, transform, config and leakage checks before reuse. Reject heart states. |
| M07 | Simulate sites within the approved training boundary. Preserve group isolation and document site class counts. |
| M08 | Resolve single-class sites explicitly. The shared engine rejects them. Approve local epoch and round seed policies before training. Short rounds may need a separate config. Keep HeartConfig unchanged. |
| M09 | Gate FedAvg on matching task, ordered schema digest, classes, shapes, dtype, round, common parent and approved optimizer config. Agree participant weights and aggregate coefficients and intercept separately. No aggregation performed. |
| M10 | Version each context separately. Verify lineage, canonical bytes and trusted digests before promotion or rollback. |
| M11 | Agree common fresh initialization and matched budgets. Pooled training used all 216 training observations. Using retained weights to initialize federated runs would contaminate a from-scratch comparison. |
| M12 | Freeze the evaluation protocol with M11 before opening the 44 reserved observations. Specify uncertainty, undefined metrics and reporting by context. |
| G03 | Resolve C-FIX-01 jointly across C06, C08 and C12, including encoding and mismatch handling. No wire contract changed. |
| G05 | Require authenticated delivery, synthetic interoperability checks and fail-closed identity validation before integration. No clinical deployment approval. |
