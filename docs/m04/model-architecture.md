# M04 · Binary logistic architecture proposal

Monish owns the plan. Nishanth's review and scientific approval are pending. No classifier has been built. The [protocol](experimental-protocol.md) governs selection and the [plan](model-training-plan.json) records proposals separately from frozen inputs.

## Evidence and choice

Checked Python 3.14.6 and scikit-learn 1.8.0 signatures without constructing estimators. The linked 1.8 documentation describes fitted attributes. Runtime shape and initialization tests belong to Task 02.

| Binary candidate | CPU, state and reproducibility | Role and trade-off |
|---|---|---|
| [DummyClassifier](https://scikit-learn.org/1.8/modules/generated/sklearn.dummy.DummyClassifier.html) | Counts labels, no feature weights or partial_fit. Both deterministic strategies predict the training majority. most_frequent emits one-hot probabilities and prior returns observed class proportions. | Record training class counts and strategy. Cheap reference with no individual ranking or FedAvg weights. |
| [LogisticRegression](https://scikit-learn.org/1.8/modules/generated/sklearn.linear_model.LogisticRegression.html) | Proposed centralized lbfgs, C=1, l1_ratio=0, intercept enabled, max_iter=200. Batch solver with repeated data passes and working memory. No partial_fit. Pin solver, ordering, tolerance and threads. | Useful converged reference if convergence checks pass. Save coefficients and intercept. Solver history is local. Averaging separately converged solutions need not recover the pooled optimum. |
| [SGDClassifier](https://scikit-learn.org/1.8/modules/generated/sklearn.linear_model.SGDClassifier.html) | Explicit log_loss, dense arrays, linear work per example in width d. partial_fit(self, X, y, classes=None, sample_weight=None) makes one pass over its input. Order and step size affect convergence. | Proposed primary. Fixed-size parameter exchange, bounded local passes and incremental capability. Requires controlled initialization and replay checks. |

Both logistic estimators document binary coef_ shape (1,d) and intercept_ shape (1,). Score class 1 with sigmoid of the ordered dot product plus intercept. Verify classes_ exactly [0,1] before reading the positive probability column. Minimal d=14 gives 15 trainable scalars. Expanded d=20 gives 21. Keep float32 feature coordinates. Propose float64 computation and parameters via a consistent dense cast on every path. Verify actual dtype before export. No independently learned hospital encoders or scalers.

## Proposed round semantics for M07–M10

1. Under architecture diabetes-logistic-v1 start global coefficients and intercept at zero. Give every participant an identical copy of the current version, digest, feature ID, class order and arrays each round. Check provenance and reject stale rounds or cross-spec updates.
2. Use one local epoch per round with a constant positive eta0, L2 on weights, a fitted unpenalized intercept, average=False, warm_start=False, early_stopping=False and tol=None. Supply a deterministic external permutation and shuffle=False. Bind the training seed, round, client index and pass to a documented SeedSequence. Pin NumPy, CPU thread count and reduction order.
3. Proposed restart path for two-class clients uses a fresh estimator with max_iter=1 and public fit(X, y, coef_init=..., intercept_init=..., sample_weight=None) on a bounded local training population. Pass owned copies. Validate initialization layout for binary fits in Task 02, including nonzero starts, intercept updates and one-pass parity against an independent synthetic reference. Reject unsupported restoration or single-class rounds pending a reviewed alternative. Do not silently omit clients.
4. For a future streaming path partial_fit needs the full class list on first use. It has no public coefficient initializer. Do not assume warm_start restores a distributed model. fit resets the sample counter while partial_fit advances it. Constant steps avoid dependence on that counter. Dynamic schedules, continuation or averaged SGD would need a separately tested state policy. Never bootstrap by consuming a row twice.
5. Extract copies of finite coef_ and intercept_ only after local validation. Keep t_, iterations, random state, shuffle progress and any averaging buffers out of trainable arrays. Proposed FedAvg weights both arrays by local training count in fixed client order with a positive total. Internal SGD averaging is separate. Local drift, non-IID groups and rounding can change results. Require a central run with matched semantics and budget for comparison.

## Proposed local artifact

Use a versioned UTF-8 JSON payload capped at 16 KiB before parsing. Define model_id, model_version, architecture_id and revision, diabetes task, feature ID and SHA-256, d, classes, dtype, ordered coefficient row and one-element intercept, training settings, weighting, seeds, split and policy IDs, assignment digest, source and code revisions, dependency versions, thread and shuffle policy. Do not store examples or optimizer state. The payload supports scoring and proposed round initialization, without promising exact mid-epoch resume.

Reject duplicate or unknown keys, unsupported versions, mismatched classes, architecture, digest, array rank, length or dtype, nonfinite values and malformed encodings. Encode float64 values including real settings as 16 lowercase hex digits of big-endian IEEE binary64, normalize signed zero, use integers for counts, NFC strings, sorted ASCII keys, compact separators and preserved array order. Require canonical re-encoding and numeric round-trip tests. SHA-256 covers only canonical payload bytes. Keep digest and authentication envelope external. Check against an authenticated reference before use. No executable pickle or joblib loading.

This is a local design proposal. Distribution, registry, blockchain anchoring and wire formats await shared decisions. [C-FIX-01](../../contracts/corrections-register.md) across C06, C08 and C12 still requires authenticated feature delivery, version acknowledgement and rejection handling. Cross-language parity remains unverified.
