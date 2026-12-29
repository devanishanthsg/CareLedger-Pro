# M11 | Comparative research protocol

Monish prepares the protocol for review by Nishanth. All choices below are proposals.
No approval for genuine access, optimization or evaluation follows from this document.

## Study definitions

Use the [M02 cohort rules](../m02/eligibility-and-outcome-rules.md) and
[frozen partition manifest](../m02/partition-manifest.json), M02-04.1 and M02-05.1.
Stratified grouped split seed 42 uses folds 2–6 for training, 1 for validation and
0 for reserved testing. All counts below are historical records, not unique patients.

| Release and recorded license | Training | Validation | Reserved | Eligibility, positive endpoint and grouping |
| --- | ---: | ---: | ---: | --- |
| [Teboul BRFSS 2015 derivative v1](../m01/diabetes-acquisition-manifest.json), CC0 | 177,891 | 35,579 | 35,579 | Exclude prediabetes 1. Interview status 2 positive, 0 including pregnancy-only history negative. Group identical predictor patterns |
| [UCI Heart Disease, processed Cleveland snapshot](../m01/heart-disease-acquisition-manifest.json), CC BY 4.0, DOI 10.24432/C52P4X | 216 | 43 | 44 | Keep valid rows including missing predictors. Recorded num 1–4 positive versus 0. Group identical predictor patterns |
| [UCI 296, Diabetes 130-US Hospitals 1999–2008](../m01/readmission-acquisition-manifest.json), CC BY 4.0, DOI 10.24432/C5230J | 64,786 | 12,957 | 12,959 | Include eligible discharges including repeat encounters. Exclude death, hospice, acute transfers and unresolved dispositions by frozen dictionary. Recorded <30 positive versus >30 or NO. Group whole patients |

Pin releases by M01 hashes including the disposition dictionary. Credit original
authors and describe transformations on approved release. Predictor-pattern separation
cannot establish patient separation. No incident disease inference. Day 30, outside
returns and planned readmissions cannot be resolved from the readmission label.

## Proposed primary representations

Bind the exact [M03 IDs and ordered transforms](../m03/feature-registry.json) and
their digests. Each study has an independent binary logistic model.

- Diabetes uses diabetes-expanded-v2 (20). [M04](../m04/module-completion-report.md)
  retained unweighted expanded C. Ranking was informative despite validation recall
  of 8.81% at 0.5. It is the only supported diabetes execution profile.
- Heart uses heart-minimal-v1 (6) for a limited-information comparison and the
  pilot. Age, chest pain and resting pressure avoid later exercise workup assumptions.
  [M05](../m05/module-completion-report.md) reports higher mean validation AP for
  expanded (0.883405 versus 0.660355), but one more missed positive at seed 42.
  We prioritize the earlier information set, not a claim of superior performance.
  Reserve heart-expanded-v2 (18) for a separately approved later-workup analysis.
- Readmission uses readmission-minimal-v1 (13), age band and prior utilization.
  [M06](../m06/task-04-implementation-report.md) locked minimal R02 and expanded R01
  before validation. [Both retained models](../m06/downstream-handover.md) missed
  1,431 of 1,436 validation positives. Prefer lower dimensionality and fewer timing
  assumptions. Reserve readmission-expanded-v2 (25) for sensitivity analysis.

These choices use prior development evidence. They do not provide independent
confirmation. No reserved-test outcome informs selection.

## Questions and falsifiable expectations

For each disease separately use paired validation average precision (AP) on a 0–1
scale. Report signs and magnitudes, including adverse results. Proposed descriptive
criteria below require approval before scoring. They imply no clinical margin.

| Question | Proposed check |
| --- | --- |
| Does federation improve on local training? | Round-three AP minus the arithmetic mean of three final local APs is positive. Show each paired local gap too |
| How close is pooling? | Absolute final federated versus centralized AP gap is at most 0.02. Report signed gap and uncertainty |
| Does size imbalance matter? | Absolute change in the signed federation versus pooled gap across scenarios exceeds 0.01 |
| Does performance improve with rounds? | Round-three AP exceeds round-one AP. Show round two and reversals |
| What does coordination cost? | Federation uses more end-to-end CPU seconds than pooling. Report the difference and two-way serialized model bytes separately |
| How stable are results? | Range of final paired federation minus local-mean gaps across approved seeds is at most 0.02 |

Summarize paired contrasts by seed and their arithmetic mean within each scenario.
Use the mean contrast for the first five checks when multiple seeds exist, taking
absolute values after averaging signed differences. Mark stability unavailable for
one seed. Report unsupported and indeterminate expectations explicitly. This is an
exploratory fixed-split study, without a presumption of federated superiority.

## Proposed roadmap

1. Design and feasibility only. Review this protocol and budgets.
2. After design approval, implement authorization accounting and synthetic integration tests.
3. After independent access approval, run the bounded heart pilot and assess feasibility.
4. Only after pilot review and seed-policy approval, execute approved remaining comparisons.
5. Reconcile failures, uncertainty and costs, close M11 and hand locked proposals to M12.
