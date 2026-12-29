# M11 downstream handover • M12 proposal only

## Locked comparison set

The restricted machine-readable inventory identifies 27 finals per study across seeds 42, 123 and 2026. Each seed contributes one shared pooled model, three independent hospital models per scenario and one global model per scenario. Use approximately IID and quantity-skewed allocations separately. Preserve all 18 four-version histories for audit. Initial and intermediate states are excluded from the proposed evaluation.

Each entry binds the implementation revision, plan, policy, configuration, threshold, study, feature profile, seed, scenario, scope, arm, version, logical reference and canonical digest to the training and validation assignment. Standalone finals follow pass three and global finals follow round three. Local training covers only its assigned subset. All arms share the corresponding validation population.

[Stage D](task-04-stage-d.md) reports three-seed AP and ROC-AUC with paired comparisons. On validation, pooling led mean AP except for quantity-skewed heart disease. Federated mean AP exceeded the local mean except for approximately IID heart disease. Neither finding warrants selecting a winner on reserved outcomes.

## Exposure review

- M01 source audits and M02 eligibility, grouping, split construction and authentication involved population-level traversal. The [partition manifest](../m02/partition-manifest.json) fixes membership provenance.
- [M03 verification](../m03/module-completion-report.md) included feature-level overlap checks involving reserved observations. Predictor-pattern matching cannot guarantee distinct patients. Readmission groups address repeated patients but encounter outcomes can remain dependent.
- M04–M06 used development data and validation evidence. M07–M10 describe training allocation, constrained local work and synthetic engineering checks. M11 source authentication could traverse reserved material internally. M11 supervised evaluation used validation only.
- The reviewed M01–M11 documentation disclosed no reserved performance evaluation. Traversal and auditing preclude a claim of wholly unseen observations. Before approval, reconcile any undocumented runs, external access and possible split or preprocessing leakage with the owners. Escalate unresolved exposure before scoring.

## Proposed evaluation gate

| Frozen M02 testing partition | Profile | Records | Proposed evaluations |
|---|---|---:|---:|
| Diabetes | diabetes-expanded-v2 | 35,579 | 27 |
| Heart | heart-minimal-v1 | 44 | 27 |
| Readmission | readmission-minimal-v1 | 12,959 | 27 |

1. Obtain separate scientific, privacy and execution approvals for exact test access, transformations, resource caps, retention and disclosure. Freeze the inventory and comparison plan before viewing outcomes. Evaluate all finals once without winner selection. Any different selection rule needs prospective approval.
2. Verify historical manifests, assignments, training-only transform provenance, environment, feature order, artifact digests and lineage. Require operator-only storage, single-use accounting and independent resource supervision. Abort on mismatches, uncertain operations or budget risk. Never silently retry.
3. Budget 81 evaluations and 1,311,714 observation visits, no fitting or updates. Process one model at a time on one numerical thread. Use the historical 276 MB sampled footprint as a planning reference only. Re-estimate authentication, RAM and elapsed time before authorization. Maintain the 3 GB target, 4 GB ceiling and 1 GiB free buffer.
4. Freeze threshold 0.5 and the [evaluation definitions](evaluation-protocol.md). Use non-interpolated AP as primary. Retain ROC-AUC, separate trapezoidal PR area, Brier, accuracy, precision, recall, specificity, balanced accuracy and F1 with undefined reasons. Reconcile confusion totals and exact budgets.
5. Pair within disease and seed. Compare global with pooled and the arithmetic mean of three site scores, then compare global scenarios. Report signed means, sample SD, extrema and defined counts. Shared partitions limit interpretation to optimization variation. No ensembling, cross-disease score, post-hoc tuning or clinical claim.
6. Keep records, scores by model or site, identifiers, authorization material and checkpoints restricted. Retain only approved aggregates and audit evidence. Require independent disclosure review and reconciliation of all attempts before release.

No M12 execution authority is established. Nishanth's review remains pending.
