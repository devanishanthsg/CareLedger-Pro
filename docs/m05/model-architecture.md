# Cleveland heart disease · proposed model architecture

Monish · review by Nishanth pending. The question is how well the recorded outcome can be classified retrospectively given information at each of two stages. Develop separate candidates and retain separate identities. [Machine-readable plan](model-training-plan.json) pins every coordinate and digest from the [M03 registry](../m03/feature-registry.json).

## Inputs in coordinate order

| Context | Available information | Float32 width | Float64 state |
| --- | --- | ---: | --- |
| heart-minimal-v1 | Intake history and resting pressure before exercise or invasive coronary assessment | 6 | 6 coefficients plus intercept, 56 bytes |
| heart-expanded-v2 | Later laboratory, resting ECG and exercise results, provisional chronology | 18 | 18 coefficients plus intercept, 152 bytes |

The first six coordinates in both are log1p(age), full ascending cp indicators 1–4 and log1p(trestbps). Expanded appends sex, log1p(chol), fbs, restecg indicators 0–2, log1p(thalach), exang, signed oldpeak unchanged and slope indicators 1–3. Keep sex, fbs and exang as source binary codes. Preserve [category meanings and units](../m03/heart-feature-specification.md). Reject missing, extra, unknown or nonfinite inputs. No fitted scaling or imputation. Exclude invasive ca, timing-ambiguous thal, num, labels, IDs and membership. Never substitute expanded measurements at intake.

## Proposed Task 02 changes

Follow the [M04 engine](../m04/model-engine-interface.md). Its identity(spec) accepts only diabetes and derives the ID from the diabetes version. Introduce a closed dispatch by task and version to the four exact approved specs. Recompute registry digest and compare ID, ordered inputs and outputs, categories, transforms, width, dtype and classes against the caller's expected specification. Reject unknown pairs and cross-task or cross-context substitution even if versions agree.

Keep Config and its 1–10 epoch limit intact. Propose a separate frozen HeartConfig with the same fields and estimator settings, accepting exactly 10 or 50 epochs and only the planned grid, seeds and threshold. Adjust State's exact config type check and loader construction to use the validated expected task. Require explicit HeartConfig for heart zero creation. Reject diabetes Config for heart and vice versa. Preserve diabetes default, schema, historical byte fixtures and digest. No shared contract changes.

| Existing Python interface | Proposed use |
| --- | --- |
| heart.specification(name), heart.supervised(session, spec, partition) | Registry-bound M03 transformation with aligned labels. Future training reads training only until both locks. |
| State.zero(spec, config=Config()), state.check(expected), state.extract() | Fresh dense float64 (1,d) coefficients and (1,) intercept. Check identity, shape and finiteness before copying. |
| train(spec, initial, x, y, *, sample_weight=None) | Unweighted two-class fits. One fresh public SGDClassifier fit per epoch with explicit preceding coefficients and intercept. |
| probabilities(spec, state, x), classify(spec, state, x) | Dense finite float32 batches, float64 dot product and stable sigmoid, columns [0,1], positive on equality at 0.5. |
| evaluate(labels, positive, threshold=0.5) | Score aligned positive probabilities using [metric rules](evaluation-and-scientific-limitations.md). |
| dumps(state), loads(data, expected), fingerprint(state) | Canonical UTF-8 JSON with binary64 hex, strict keys, revision, size ≤16 KiB, trusted SHA-256 check and exact round trip. No executable formats. |

Require synthetic analytical updates, deterministic permutations, 10/50 boundaries, invalid configs, both widths, cross-loading rejection, tamper tests and unchanged diabetes tests before real fits. Review tests assuming all heart identities must fail. Keep rejection for unsupported or mismatched identities.

## Future clients

Use the same context, class order, initialization, feature digest and epoch policy on each authorized client. Establish round-specific ordering and single-class handling before M08. M09 may aggregate compatible weights and intercepts by participating training counts. Never mix contexts. C-FIX-01 remains unresolved for C06/C08/C12. Agree authenticated delivery, mismatch handling and cross-language encoding before distribution. A digest alone cannot authenticate a model.
