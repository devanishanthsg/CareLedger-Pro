# M04 Task 02 · Binary logistic engine

Synthetic verification only. The public [model package](../../machine_learning/models/__init__.py) has no dataset loader or automatic persistence. The [Task 01 protocol](experimental-protocol.md) remains a proposal. The implemented restart path below is the controlled synthetic foundation. It does not run the proposed real-data experiments.

## Inputs and model state

- [Config](../../machine_learning/models/config.py) accepts integer seed 42, 123 or 2026, epochs 1–10 (default 10), float eta0 0.001 or 0.01, alpha 0.0001 or 0.001 and float threshold strictly inside (0,1), default 0.5. First listed values are defaults. No search. A fresh settings dictionary fixes all other active estimator options.
- [State](../../machine_learning/models/state.py) accepts State.zero(spec, config) or State(spec, config, coef, intercept). Only the two existing diabetes specifications are supported. Full Python compatibility, registry identity, digest, class order, dtype and coordinate order must agree. The [registry](../m03/feature-registry.json) is trusted local input. The state owns immutable bytes. extract() returns fresh writable float64 copies with shapes (1,d) and (1,). The feature dimension d is 14 or 20. No optimizer history is stored.
- [train(spec, initial, x, y)](../../machine_learning/models/logistic.py) requires a nonempty dense finite float32 ndarray with shape (n,d) and a matching one-dimensional integer ndarray containing both 0 and 1. The caller must preserve coordinate order and source-row alignment. Numeric arrays alone cannot reveal mislabeled rows or swapped same-width columns. Future approved data access must use the [verified supervised stream](../m03/supervised-access-refinement.md). No real data is used here.
- Inputs are validated before fitting. The engine makes a C-order float64 feature copy, applies the same permutation to features and labels and returns a new State. It uses full in-memory passes and transient reordered copies. Size future inputs before use. Reject failures and discard partial work.

## Optimization and verification

One fresh scikit-learn 1.8.0 SGDClassifier per epoch, explicit public fit with coef_init and intercept_init copied from the preceding state. Each train call starts epoch numbering at zero. Multiple train calls do not resume the permutation sequence. SeedSequence([seed,0,0,epoch]) drives PCG64 with an external permutation. Use log_loss, L2, constant steps, max_iter=1, tol=None, intercept enabled, n_jobs=1 and threadpoolctl limit 1 during optimization. No internal shuffling, averaging, early stopping, warm start or class weighting.

For the dense synthetic reference let p = sigmoid(w·x + b) using pre-update values. Set g = eta0 × (y − p). Update w to (1 − eta0 × alpha)w + g x and b to b + g. The intercept is unpenalized. Compare every final component at absolute tolerance 2e-15 and zero relative tolerance. This allows about nine binary64 machine epsilons at unit scale for at most twelve small updates, including rounding from lazy weight scaling. This bound is specific to the fixture.

Each fit must return [0,1], n_iter_=1, t_=n+1, expected shapes and finite parameters. The counter restarts every pass. A single uninterrupted fit over the concatenated orders advances t_ across all observations. Constant steps and disabled averaging make the difference in counter history acceptable here. Results agree within tolerance. Do not transfer this finding to adaptive schedules, averaging or other library builds.

The public fit path rejects a single class. The engine rejects such inputs before fitting. M08 needs a separately reviewed single-class strategy. Do not add substitute examples, mix clients or silently omit a hospital. No FedAvg, hospital allocation or optimizer exchange is implemented.

## Inference

probabilities(spec, state, x) validates and converts the matrix as above. It rejects nonfinite logits and applies scipy.special.expit, returning float64 columns [1−p,p]. classify(spec, state, x) returns integer 1 when p ≥ config.threshold, including equality. This is an explicit local tie convention. Only probability agreement with the estimator is asserted.

## Local format revision 1

[Serialization](../../machine_learning/models/serialization.py) exports dumps(state), loads(data, expected) and fingerprint(state). Supply a trusted expected feature specification independently. Architecture binary-logistic revision 1 fixes the estimator settings above. The payload stores variable config, task, feature ID, revision and SHA-256, dimension, class order, parameter dtype, coefficient row in registry order and intercept. The config describes the most recent call or initialization, without a training lineage or a resumable optimizer checkpoint.

Canonical bytes use UTF-8, sorted keys, compact separators and nested arrays with exact shapes. Finite floats use 16 lowercase hex digits of the big-endian IEEE-754 binary64 bytes. Both signed zeros encode as positive zero. Noncanonical negative-zero encodings are rejected. All other finite binary64 values retain their bits. Integer fields are JSON integers. Reject duplicates at every level, extra or missing keys, invalid types, nonfinite values, bad versions, noncanonical bytes and payloads over 16384 bytes. No executable object loading.

SHA-256 covers the complete canonical bytes only. Compare to a trusted external reference. A matching hash establishes byte integrity relative to that reference. It provides no authenticity, correctness, privacy or quality guarantees. This local convention has no cross-language approval. C-FIX-01 and C06/C08/C12 remain unchanged.
