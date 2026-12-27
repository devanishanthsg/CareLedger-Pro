# M01 · Dataset requirements

Owner Monish · Peer reviewer Nishanth · Research proposal

## Scope and acceptance

Keep three independent studies with separate labels, feature dictionaries, partitions, models and evaluation reports. Start with diabetes as requested in the [shared handoff](../monish-handoff.md). Never concatenate the studies, link people between sources or compare their metrics as a single ranking.

| Gate | Evidence required before a study proceeds |
|---|---|
| Access | Public source, documented permissions for the exact release, preserved notices, zero cost and no private medical data |
| Outcome | Published labels, positive and negative definitions, population, prediction cutoff, observation window and exclusions approved |
| Identity | Review grouping keys, repeat visits, unknown identity and duplicate risks before splitting |
| Input | Ordered predictor list with types, units, missing and unknown codes, permitted timing and common transformations |
| Feasibility | Three supported clients, meaningful class coverage, identical model input dimensions and affordable local CPU runs |
| Reproducibility | Release and member names, provenance manifest, future SHA-256 digests, split protocol, seeds and environment |
| Reporting | Research-only claims, subgroup and missingness caveats, no patient-level publication |

## Proposed evaluation design

1. Define eligible groups and cutoff before looking at model performance. Reserve a common untouched test cohort by person wherever possible. Use stratified group splits when feasible. For small cohorts use repeated stratified outer folds with validation inside training. All methods use identical outer folds. If unique people cannot be identified, report row-level splitting and unresolved repeat-person risk. Investigate exact duplicates before removing any. Identical survey responses alone do not establish identity.
2. Assign remaining groups once to simulated clients A, B and C. Begin with a seeded random, approximately stratified IID allocation. Repeat with unequal sizes and then prespecified label or covariate skew. Vary one factor at a time. Never move a person's encounters between clients or folds. Log actual class support and allocation ratios. If a partition cannot support evaluation, revise the design before training or report infeasibility.
3. Use a single approved feature profile per study, including ordering, units, unknown categories and missingness rules. Fit transformations on training groups only. Use fixed public mappings or an approved training-only aggregation of preprocessing statistics. Document any pooled preprocessing advantage. Never rebalance validation or test data.
4. Compare three local-only models, a centralized research baseline on the same training union and a federated model with shared initialization. Match model family, features, seeds, evaluation cohort, stopping and tuning rules. Record update budgets, unique sample counts, client weighting and any unavoidable differences. Keep local-only results per site. Sequential CPU simulation is allowed by the [project baseline](../project-baseline.md).
5. Predeclare the positive class and threshold using validation only. Report confusion counts, accuracy, precision, recall, F1, ROC-AUC and a named PR-AUC convention where defined. Report prevalence, subgroup support, missing outcomes and variation across seeds or folds. Do not replace undefined measures with zero. Plan uncertainty estimates at the person level where possible.

## Security and resources

Keep protected grouping keys local and out of predictors, logs, reports, URLs and commits. No external AI processing of records. Restrict any future raw files to approved off-repository storage, avoid redundant client copies and publish only reviewed aggregate evidence. Federated updates can reveal information. Simulation does not establish privacy or clinical utility.

Budget ₹0. Target about 3 GB overall, stop before the 4 GB working ceiling and preserve at least 1 GB free even during extraction. Check archive, expansion, temporary files and model memory separately. The current task permits documentation only. See the [candidate evidence](dataset-candidate-assessment.md) and [review roadmap](dataset-selection-roadmap.md).
