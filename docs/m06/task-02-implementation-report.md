# M06 Task 02 · Synthetic compatibility report

Monish · peer review by Nishanth pending. Research endpoint remains retrospective discharge classification of recorded early return. No clinical, fixed-validation or reserved-test results were generated.

## Baseline and provenance

Started from synchronized M06 Task 01. Python 3.14.6, sklearn 1.8.0, NumPy 2.4.6 and pandas 3.0.3. pip check passed. Both UCI CSV hashes and the frozen manifest matched the [planning pins](task-01-planning-report.md). M02-04.1, M02-05.1, seed 42 and the recorded assignment digest matched. Only aggregate evidence and file hashes were checked for the actual dataset. No partition replay on healthcare data.

Existing historical integration tests checked 47/47 immutable Git source fingerprints across M04 and M05 without changing previous assertions. Separate verification-only processes reproduced the three expected synthetic inference digests. See [machine-readable results and current source inventory](synthetic-training-verification.json). Compare current inventory against Git blobs at the publication revision of this report in future audits. No historical evidence edits.

## Implementation checks

The [shared engine](model-engine-interface.md) now registers both readmission contexts. All twelve configuration combinations passed. Identity dispatch already supports strict restoration, so neither serializer nor optimizer needed edits. Tests cover malformed state, forbidden config substitutions, canonical encoding and cross-context rejection.

[Grouped access](grouped-training-access-contract.md) used the existing temporary synthetic workflow with real validation and membership replay. Of 15 generated encounters one was excluded and four held out by the outer split. Ten training encounters represented five mixed-label groups. The same three deterministic inner folds covered each encounter and group exactly once without group intersection. Both classes occurred on both sides of each fold. Invalid separation and coverage were rejected.

The separate numerical probe used eight synthetic rows with six negatives and two positives. Balanced weights of 2/3 and 2 gave total mass four per class. Both widths and both weighting modes continued nonzero parameters for ten epochs with exact deterministic repeats. A separate dense update used sigmoid, independent PCG64 permutations and fitting-label counts. Absolute tolerance 2e-15 with zero relative tolerance follows the existing weighted float64 regression to allow rounding in small dense updates. Largest observed absolute parameter difference was 1.3877787807814457e-16. Serialized sizes were 671 and 900 bytes. No states persisted.

Baseline 311 tests passed in 17.050 s. Final 327 passed in 20.164 s. Separate combined optimizer and grouping probe including imports took 9.076 s with peak Python working set 155,574,272 bytes. No additional packages, dataset copies or retained models. Synthetic compatibility does not establish real population fold feasibility, calibration or clinical utility. Task 03 requires separate authorization and protocol review.
