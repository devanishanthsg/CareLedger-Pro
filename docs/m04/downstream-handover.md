# M04 downstream handover

Monish · review by Nishanth pending. [Model card](diabetes-model-card.md) · [artifact identity](model-artifact-manifest.json) · [audit](integrated-verification.json)

## M05 heart disease and M06 readmission

Use these Python interfaces under machine_learning as design references. The current state identity checks explicitly bind to diabetes. Extend the registry, validation and negative tests for each task before reusing the engine. Never relabel a diabetes state.

- feature_engineering.diabetes exposes `specification(name)`, `transform(spec, selected)` and `supervised(session, spec, partition)`. Preserve ordered float32 inputs and same-row labels. M05 needs its own outcome and small-cohort uncertainty assessment. For M06 group all encounters for a patient together and enforce the approved prediction-time cutoff before deriving inputs.
- models.state provides `identity(spec)`, `State(spec, config, coef, intercept)`, `State.zero(spec, config=Config())`, `state.check(expected)` and `state.extract()`. Extracted float64 arrays are copies. Match task, schema digest, dimensions and classes before use.
- models.logistic exposes `probabilities(spec, state, x)` and `classify(spec, state, x)`. Positive scores occupy column 1. evaluation.binary_metrics exposes `evaluate(labels, positive, threshold=0.5)`. Retain undefined values and reasons.

## M07 and M08 local training

Scope future readers to authorized hospital training groups. Pass explicit starting parameters to `train(spec, initial, x, y, *, sample_weight=None)`. Each call restarts `epoch_order(config, epoch, size)` at epoch zero. Specify client and round ordering before experiments. Each epoch carries coefficients and intercept forward through one public fit. Both classes are required. M08 must address single-class clients explicitly. Current optional weights are checked against the supplied training labels. Do not silently substitute client-local balancing for the pooled objective.

## M09 aggregation

Future FedAvg should validate matching architecture, revision, feature digest, class order, objective, round, starting state and finite shapes. Weight both coefficient and intercept arrays by authorized training counts divided by total participating count. Reject incompatible updates and zero denominators. Verify aggregate shapes and isolate clients. No aggregation was implemented.

## M10, N12 and G03

models.serialization provides `dumps(state)`, `loads(data, expected)` and `fingerprint(state)`. Use canonical UTF-8 bytes with binary64 hex and a 16 KiB bound. Obtain an authorized reference digest independently of the payload. Compare before strict loading and require byte equality on reserialization. Preserve objective and provenance separately. C-FIX-01 remains unresolved. Cross-language encoding needs joint approval. Authenticated model and feature delivery, trusted registry integration and audit linkage remain future work.

## M11 and M12 evaluation

Use unweighted expanded C with the [frozen configuration](selected-model-configuration.json). Seed 42 identifies the retained replica. Compare matched centralized, local and federated arms across predeclared seeds with identical eligibility, feature digest, initialization, training budgets, threshold and evaluation groups. Separate pooled weighting sensitivity. Freeze hypotheses, access, endpoints, handling of missing clients, subgroup reporting and uncertainty methods before opening reserved testing. Use paired group-level resampling where justified and distinguish split uncertainty from seed spread. Keep test observations out of selection and recalibration. Report confusion counts, ranking, calibration and resource costs together.
