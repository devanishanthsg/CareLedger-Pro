# M07 Task 03 | Authenticated training allocation

Monish approved Stage B decisions A–I after Stage A. Nishanth review pending. Parent 47f36915ae24db5caf3dcaa800389517c0a11c82. [Public status](training-allocation-verification.json) excludes all hospital measurements.

## Execution

The [integration](../../federated_learning/training_population_allocation.py) checks frozen M02 and M03 evidence before a single VerifiedPartitions replay. Existing M01 source checks and M02 eligibility M02-04.1, partition M02-05.1 and outer seed 42 remain authoritative. The explicit operator flag prevents accidental invocation. It does not authenticate callers. Only run under separate data authorization.

One fully exhausted training stream per task supplied both scenarios. Diabetes and heart use original candidate order and M02 pattern equality before any feature transformation. This preserves predictor patterns without establishing patient identity. Readmission uses one expanded grouped stream, requires successful context exit and keeps mixed-outcome patient groups intact. First-occurrence ordinals provide operation-local allocator keys. No stream joins or feature matrices. The five registry contexts match the source specifications. Each task shares its assignment across eligible variants by construction.

Unchanged whole-group-sha256 v1 used seed 7101, equal thirds and 50/30/20 quantity targets. Both scenarios passed for each task including the small heart population. Each hospital had both classes. Absolute share error stayed within two percentage points and prevalence error within three. Separate verification reconstructed membership coverage and class and observation counts from the summaries. Exact rational checks and reverse-order in-memory authentication passed for all six. No alternative seeds or retries. No independent cross-process reconstruction.

## Boundaries

Authentication internally replays frozen sources. Only training rows reach allocation. Historical evaluation separation relies on authenticated outer membership. No new holdout extraction, independent patient-disjointness study, model training, inference or evaluation. No statistical distribution shift follows from quantity skew alone.

Only aggregate diagnostics and timings were retained under restricted local access. No membership, tokens, assignment digests, individual values or parameters retained. Local access controls cannot isolate privileged operators. The private receipt cannot restore a client assignment. Any future reconstruction needs separate authorization.

## Verification

[Eight synthetic integration tests](../../tests/test_training_population_allocation.py) cover authorization, training scope, completion, invalid inputs, conservation, shared contexts, replay and disclosure. Baseline 358 passed, focused 8 passed and final discovery 366 passed with zero errors, failures or skips. No changes to existing allocator, preprocessing, training, historical evidence or contracts. No client or aggregation implementation.
