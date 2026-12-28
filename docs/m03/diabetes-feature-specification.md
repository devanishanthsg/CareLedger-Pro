# Diabetes · reported status at survey completion

Monish proposes two fixed research conditions for Nishanth's review. Both use the [acquired v1 012 member](../m01/diabetes-acquisition-manifest.json) and the [M02 contrast](../m02/eligibility-and-outcome-rules.md). Code 2 is positive, 0 includes pregnancy-only history and is negative, 1 is excluded. This survey supports neither causal interpretation nor incident disease forecasting or clinical diagnosis.

## Source reconciliation

The [publisher's v1 metadata](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset) links the [cleaning notebook](https://www.kaggle.com/code/alexteboul/diabetes-health-indicators-dataset-notebook). Its selection, replacements, renames and 012 export match the acquired header and file name. The binary export occurs separately. We inspected notebook source without running it. This establishes documented derivation, without claiming independent reproduction from raw BRFSS.

Use [CDC 2015](https://www.cdc.gov/brfss/annual_data/annual_2015.html), its [codebook](https://www.cdc.gov/brfss/annual_data/2015/pdf/codebook15_llcp.pdf) and [calculated variables](https://www.cdc.gov/brfss/annual_data/2015/pdf/2015_Calculated_Variables_Version4_08_10_17-508c.pdf) for upstream meanings. [UCI 891](https://archive.ics.uci.edu/dataset/891/cdc+diabetes+health+indicators) links a different survey year and describes a binary endpoint. It cannot settle this release's mappings. Publisher evidence resolves the earlier [matrix](feature-eligibility-matrix.md) recoding uncertainties for the following candidate, while scientific approval remains pending.

| Released field | Upstream and release mapping | Rationale and risk |
|---|---|---|
| BMI | _BMI5 divided by 100 and rounded to whole kg/m² by publisher | Body size context. Already rounded, potentially altered by treatment or reporting error. |
| Age | _AGEG5YR retained 1–13, missing code 14 removed | Age context. Uneven bands and unequal detection opportunity. |
| Sex | SEX 2 becomes 0 female, 1 male | Sensitive binary survey variable with limited coverage of identity. |
| Smoker | SMOKE100 2 becomes 0, 1 means at least 100 lifetime cigarettes | Cumulative exposure proxy, current smoking unknown. |
| PhysActivity | _TOTINDA 2 becomes 0, 1 indicates activity outside regular work in preceding 30 days | Mobility and access affect behavior. |
| Fruits | _FRTLT1 2 becomes 0, 1 at least daily | Frequency, no portion inference. Cost and counseling effects. |
| Veggies | _VEGLT1 2 becomes 0, 1 at least daily | Below daily can include some intake. Food access bias. |
| HvyAlcoholConsump | _RFDRHV5 1 becomes 0 and 2 becomes 1 | Source heavy drinking flag above 14 drinks/week for men or 7 for women. Reporting and sex-dependent definition limit comparisons. |

## Frozen candidate designs

[Implementation](../../machine_learning/feature_engineering/diabetes.py) uses task diabetes, minimal revision 1 and expanded revision 2 as distinct parallel conditions. [Verification JSON](diabetes-feature-verification.json) lists every input, output and SHA-256 in order. Use exactly the same specification for central, local and future federated comparisons within a condition.

1. Both start with natural log of one plus the released BMI to compress scale monotonically without fitting or further division. Accept only nonnegative integral source syntax within M02 validation and shared numeric limits. No clinical cutoff.
2. Append 13 age indicators in ascending code order. Code 1 denotes 18–24, codes 2–12 cover 25–79 in successive five-year groups, 13 denotes 80+. Never use codes as years.
3. Expanded only appends the six flags above in table order, each mapping 0 to zero and 1 to one. This exploratory contrast tests the added information from demographic and behavior variables. Diagnosis can change diet, exercise, weight and drinking. Survey recall and selection may distort associations. Review subgroup coverage and fairness before comparison.

The strict transform takes exactly selected CSV strings, accepting digits with optional all-zero decimal fraction. Canonicalize to integer text before [shared encoding](shared-feature-framework.md). Reject missing, unsupported, extra and nonfinite values. No clipping, imputation, unknown slots, learned statistics or record removal. The resulting float32 widths are 14 and 20.

## M04 handoff

Call supervised(session, MINIMAL, "training") or substitute EXPANDED with an existing VerifiedPartitions session. Validation supports development and testing stays reserved for final evaluation. Exhaust each iterator and discard partial work on any failure. The adapter yields (vector, binary label) in original order.

M02 exposes predictor-only iterators. The local adapter therefore reads its private _tags and _root under _check before and after streaming. This is a maintenance dependency on M02 internals. It verifies the binding assignment digest, strictly pairs one tag per validated source row, checks exclusion against decide and verifies partition totals. Labels come from that very row and never enter transform. No separately ordered label stream or persisted membership. Revalidate this integration if M02 changes.

## Aggregate audit

Run from project root with the existing environment:

```powershell
.\.venv-ml\Scripts\python.exe -B -m machine_learning.feature_engineering.diabetes D:\CareLedger-Pro-data
```

One M02 replay verifies all dependencies. Only diabetes enters the feature pass. Compare exact contiguous little-endian float32 bytes in transient counters per specification and partition. Outputs are nonnegative with positive zero. Distinct inputs may coincide after rounding. No approximate matching. Shared counts are distinct intersections. Later hits sum frequencies in the second named partition for keys present in the first, divided by all second-partition records for the fraction. Overlap cannot establish identity. Freeze choices before counting and never adjust membership or selection from these results.
