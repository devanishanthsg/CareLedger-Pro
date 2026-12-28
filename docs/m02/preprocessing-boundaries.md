# M02 Task 06 | Training-only preprocessing

## Trust and verification

The [session](../../machine_learning/preprocessing/boundaries.py) is a workflow safeguard for trusted local research code. It provides neither operating-system isolation nor a production hospital access control. Code running with filesystem access can independently read sources, and callbacks can have side effects. Review callbacks for closure data, logging, fitting, caching and external I/O. Keep all raw rows and memberships local.

Construct VerifiedPartitions with the external parent of raw/. It invokes [Task 05 replay](partitioning-policy.md) once and retains only three immutable membership byte strings, provenance and small state objects. This reuses the [frozen manifest](partition-manifest.json) with seed 42 and [eligibility](eligibility-and-outcome-rules.md) M02-04.1. Require the complete manifest match, pinned assignment hashes, permitted tags and exact partition counts. Replay checks group intersections and independently compares patient sets. A policy change needs a new reviewed freeze and explicit update to this boundary.

Ask the session for binding(study), using diabetes, heart or readmission. Before opening a stream, check the issued binding by object identity, source digests, manifest bytes, membership digest, policy, split and ordered schema. Each access streams the original through Task 03 again with before/after integrity checks. Strict pairing binds source position to the verified tag. The caller supplies no indices. The performance tradeoff is repeated sequential reading instead of storing healthcare frames or recomputing group allocation. Consume streams completely for end-of-stream verification. Discard partial results on any failure.

## Roles and access

The public predictors interface accepts only an issued binding and one exact partition name. Zero-tagged exclusions never appear. A row is an immutable tuple of original predictor strings in source order. No original label, derived outcome, key, eligibility disposition, group code or split tag is appended. Outcomes stay in the earlier eligibility workflow.

| Study | Provisional width | Source semantics |
| --- | ---: | --- |
| Diabetes | 21 | Preserve repeated responses. Exclude Diabetes_012 from callbacks. No balancing. |
| Cleveland | 13 | Preserve six missing question marks. Exclude num. M03 must review ca and thal timing. Validation and testing contain only 43 and 44 observations. |
| Readmission | 46 | Exclude readmitted, both local keys and discharge disposition. Keep test-status None, question marks and coded unknowns distinct. |

These widths describe a restricted source view. They do not finalize predictor eligibility. Supervisory labels would require a separately approved interface, training-fold alignment, consented purpose, leakage tests and versioned provenance. No supervised selection is implemented.

## Fit and apply contract

1. Bind an [Operation](../../machine_learning/preprocessing/transformation_state.py) to the exact session-issued binding, a nonempty operation name, version, small configuration, and separate learn and apply functions.
2. Call session.fit(operation). Only training is accepted. The session creates its own training iterator. No external frame, label vector, concatenated views or row list is accepted. The learner receives only predictor tuples and frozen configuration. It must consume the entire stream. Short reads and count mismatches cannot issue a state.
3. FittedState retains the binding, fit partition, training count, operation identity and version, configuration and parameters. Nested string-keyed dictionaries become read-only proxies over private copies. Lists and tuples become tuples. Only finite plain scalar values are supported. Arrays, executable objects and other unsupported types are rejected. No serialization or persistence.
4. Call session.transform(operation, state, partition) with the same operation and issued state. Fabricated, copied, incompatible or unfitted states are rejected. Apply receives each predictor tuple plus frozen parameters and configuration. The boundary never calls learn during application. An operator must use a predefined unknown-value policy or fail if it cannot transform a value. Never discover new categories or statistics from held-out inputs.

Keep a session only for the duration of an experiment. Issued states remain in memory until the session is released. Use fresh sessions for incompatible revisions. The API prevents accidental misuse, not malicious monkey-patching or deliberate bypass. M03 must design any larger parameter format and assess overlap after feature reduction.

## Future research constraints

A separately authorized centralized baseline may use the complete verified training population locally. Cross-validation will require a distinct inner-fold boundary before fitting any fold-specific state. Use validation only for selection and reserve testing for final evaluation. Never learn training statistics from either held-out population.

For future federated research, keep raw hospital training rows local. Central training access is not a hospital-specific training scope. M07 must assign intact groups only from training. Before FedAvg, require matching feature order, semantics, units, category representations, parameter dimensions and approved state versions. Reject independently fitted, incompatible scales. Use scientifically justified fixed definitions or an explicitly approved privacy-aware training-statistics protocol. Ordinary sufficient statistics can leak information. Do not transmit them by default.

M03, G03 and M07–M10 retain responsibility for the representation, privacy design, distribution, mismatch handling and client enforcement. [C-FIX-01](../../contracts/corrections-register.md) remains relevant. No federation, model fitting, production transforms or artifact serialization are provided here.
