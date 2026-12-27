# M01 completion and M02 handover

Monish and Nishanth are equal co-owners. Monish authorized acquisition and local audit. Nishanth's peer review and scientific sign-off remain pending.

1. Selection implementation is complete. The [selection decisions](dataset-selection-decisions.md) define three separate studies. Historical planning documents retain their original status.
2. Acquisition is verified against local fingerprints for [BRFSS](diabetes-acquisition-manifest.json), [Cleveland](heart-disease-acquisition-manifest.json) and [readmission plus lookup](readmission-acquisition-manifest.json). Publisher digests remain unavailable.
3. The [preliminary source audit](task-04-audit-report.md) established dimensions, missing indicators, repeated patterns, grouping requirements and outcomes. This precedes any frozen development or evaluation design. It provides no clinical validation or privacy guarantee.

## Decisions before M02 execution

- Review the [quality report](dataset-quality-report.md) together. Agree on the survey contrast and repeated-pattern policy, Cleveland timing and feasibility, and readmission discharge eligibility, day 30 and follow-up limitations. Record decisions before applying rules.
- Specify separate schemas, sentinels, codebooks and availability cutoffs. Recheck original hashes before use. Preserve raw files and exclude identifiers from features. Refer unresolved feature eligibility to M03.
- Design reproducible training, validation and test partitions before fitting transformations. Enforce patient separation for readmission. Document absence of grouping keys elsewhere. Check minority support per client and fold. Reduce scope if infeasible. Keep sites explicitly simulated.
- Plan training-only imputation, encoding and scaling where appropriate, with a consistent per-study schema across clients. Avoid learning from evaluation rows. Require synthetic tests for overlap, leakage and unknown categories before release.

No M02 work has started. No records were pooled or transformed.
