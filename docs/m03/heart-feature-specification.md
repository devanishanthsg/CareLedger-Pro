# Cleveland heart disease · M03 Task 04

## Provenance and attribution

A. Janosi, W. Steinbrunn, M. Pfisterer and R. Detrano (1989), [Heart Disease, UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/45/heart+disease), DOI 10.24432/C52P4X, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the Cleveland Clinic Foundation and Cleveland principal investigator Robert Detrano, M.D., Ph.D., as requested in the [original publication notice and attribute dictionary](https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/heart-disease.names). Retain attribution, source and license links and describe changes in downstream work. The [acquired processed Cleveland file](../m01/heart-disease-acquisition-manifest.json) remains unchanged. This project binarizes recorded status, selects predictors and encodes them in memory.

[Detrano et al. (1989)](https://pubmed.ncbi.nlm.nih.gov/2756873/) describe clinical and non-invasive information in a cohort undergoing angiography. Their diagnostic study supports a retrospective workup question. It does not establish individual measurement times, representativeness or validity of these specifications. No alternate recoded dataset was used.

## Two research conditions

[Implementation](../../machine_learning/feature_engineering/heart.py) · [exact ordered coordinates and digests](heart-feature-verification.json). Task heart, revision 1 minimal or revision 2 expanded. Both classify recorded angiographic status, num 0 versus 1–4 under M02. No future incidence endpoint.

1. Minimal, 6 coordinates. Assume history and admission resting pressure are available before exercise or invasive testing. Presenting pain classification may have been assigned retrospectively. Confirm timing before operational use.
2. Expanded, 18 coordinates. Assume labs, resting tracing and exercise assessment are complete before invasive findings are available. This later research question deliberately differs from intake. The release lacks row-level evidence proving that sequence. Withhold use where availability cannot be confirmed. Differences between conditions cannot isolate the effect of representation alone.

| Source in order | Meaning in Cleveland | Fixed representation |
|---|---|---|
| age | Years | L |
| cp | 1 typical angina, 2 atypical, 3 non-anginal pain, 4 asymptomatic | O 1–4 |
| trestbps | Resting admission pressure in mmHg | L |
| sex | 0 female, 1 male, limited demographic coding | B |
| chol | Serum cholesterol in mg/dL | L |
| fbs | Source flag for fasting glucose above 120 mg/dL | B |
| restecg | 0 normal, 1 ST-T changes, 2 probable or definite left ventricular hypertrophy | O 0–2 |
| thalach | Maximum achieved heart rate, beats/min in M02 | L |
| exang | Angina during exercise | B |
| oldpeak | ST depression relative to rest on original scale, unit unspecified | I |
| slope | Peak exercise ST segment 1 rising, 2 flat, 3 falling | O 1–3 |

Minimal ends after trestbps. L takes natural log of one plus the nonnegative integral measurement in source units. This preserves order while compressing differences without learning scale from the sample. I preserves signed decimal values by identity. O emits a full ascending one-hot block. B maps 0 and 1 directly, with 1 affirmative for fbs and exang. Preserve M02 spelling rules for integer strings including zero fractional parts. The [shared framework](shared-feature-framework.md) emits finite float32 vectors. Reject missing, invalid, extra and unknown inputs. No medical cutoffs added, imputation, clipping or learned state. Pin the identical spec per condition for centralized, client and evaluation runs.

Exclude ca as invasive information and thal because modality and sequence are insufficiently resolved. Preserve their four and two question marks upstream without missingness features. Never pass targets, derived labels, identifiers, membership or group metadata to transforms. Use [public supervised access](supervised-access-refinement.md).

## Limits

All 303 eligible observations are from a selected population. Training has 216 observations. Validation has 43 and testing has 44 with just 20 positives. Estimates will be imprecise and subgroup evidence particularly limited. No verified person key establishes independent individuals. Review sex, age and referral bias. Technical success provides no clinical validation.
