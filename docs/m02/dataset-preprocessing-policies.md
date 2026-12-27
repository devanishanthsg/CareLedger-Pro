# M02 | Proposed dataset policies

Evidence comes from the [M01 aggregate audit](../m01/dataset-audit-summary.json). Counts describe original sources only. No eligibility, label or feature decisions have been applied. Use the [source assessment](../m01/dataset-candidate-assessment.md) for provenance and the [leakage plan](leakage-prevention-plan.md) for assignment controls.

## Diabetes | Interview-time reported status

[BRFSS derivative](../m01/diabetes-acquisition-manifest.json) has 253,680 rows and 22 fields. Code 0 has 213,703 responses, code 1 has 4,631 and code 2 has 35,346. Propose code 0 as reference, 2 as positive and exclude 1 from the primary contrast after approval. This would leave 249,049 before other checks. Keep all original categories. Do not treat this as incident disease or infer population prevalence.

- Validate the exact M01 header. Accept documented decimal representations of integer codes only after finite and integral checks. Validate binary domains, ordered age, education and income bands, day counts and BMI against the release dictionary. Flag undocumented codes, impossible units and suspected survey sentinels separately. Zero explicit missing markers does not prove complete information. Resolve codes before proposing imputation.
- Retain the 23,899 repeated complete-row occurrences pending review. They provide no evidence of identity. Group identical eligible raw predictor patterns without labels across folds and clients as the primary leakage precaution. The full-row excess is not the number of such groups. No stable person or site identifier is available.
- Check for diagnosis-driven care, screening or behavior changes at interview. Withhold uncertain fields. Review minority support under grouped assignment. Preserve evaluation prevalence. Any weighting or resampling requires later approval and training-only computation.

## Heart disease | Pre-angiography pilot

[Cleveland](../m01/heart-disease-acquisition-manifest.json) has 303 headerless records. Read the first record as data. Require 14 fields in manifest order.

`age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal, num`

Validate numeric units and categorical codebooks separately. Recognize question marks before conversion. Six markers affect six rows, four in ca and two in thal. Preserve those rows. Withhold ca because of the imaging workup and thal pending evidence of availability before the proposed cutoff. Review exercise and other tests against the same time boundary. Do not impute fields already disallowed by timing. For eligible fields compare a predefined unknown category or training-only treatment according to type.

Propose num 0 as negative (164) and 1–4 as positive (139) for recorded disease. Reject unexpected outcomes. Require both classes in every proposed binary training client and every evaluation unit used for two-class metrics. This is only a minimum feasibility condition. Predefine stronger precision and support criteria before splitting. With one small source and no reliable grouping key, review overlap and uncertainty. Reduce folds or clients under a revised approved protocol, or defer federation if support fails. Never force three clients.

## Readmission | Eligible live discharge

[UCI 296](../m01/readmission-acquisition-manifest.json) has 101,766 encounters, 71,518 patients and 16,773 patients with multiple encounters. Verify 50 ordered fields and the three separate lookup sections. There are 192,849 explicit marker cells across 100,723 rows. Blanket deletion would leave only 1,043 rows. Preserve original values and audit marker semantics per field.

| Field | Evidence and proposed handling |
| --- | --- |
| weight | 98,569 markers. Withhold from primary candidates pending coverage review. Avoid mass imputation. |
| medical_specialty | 49,949 markers. Review site proxy risk and availability. Preserve unknown separately. Any rare-level vocabulary must follow training-only rules. |
| payer_code | 40,256 markers. Withhold pending coverage, access bias and fairness review. |
| race and gender | 2,273 race markers and 3 Unknown/Invalid gender entries. Preserve separate audit categories locally. Require approval for predictive use. |
| diag_1, diag_2, diag_3 | 21, 358 and 1,423 markers respectively. Preserve code strings and distinguish absent secondary diagnosis from missing coding if documentation permits. Withhold final billing codes until availability at discharge is established. |
| Admission type, discharge disposition, admission source | Validate codes against their own tables. 10,396, 4,680 and 7,067 encounters respectively have coded unavailable or unknown information. Preserve code distinctions, never infer rank. Disposition is eligibility-only. Review type and source as candidate admission information. |
| max_glu_serum and A1Cresult | Literal None occurs 96,420 and 84,748 times respectively. Preserve as test-status categories distinct from missing results. Verify measurement timing and potential care-process bias. |
| Encounter and patient keys | Local integrity and grouping only. Never predictors or shared outputs. Identifier magnitude gives no reliable chronology. |

Propose the recorded <30 category (11,357 encounters) as the positive endpoint for eligible diabetes-coded discharges. Preserve >30 (35,545) and NO (54,864) separately until follow-up rules are approved. Exactly day 30 remains unresolved. NO cannot rule out care elsewhere, censoring or incomplete observation.

Review death and hospice as proposed exclusions, transfers as potentially continuous care, and planned returns separately. Require reliable evidence before linking stays or assigning intent. If chronology or follow-up cannot be verified, narrow the claim to recorded labels or defer the analysis. Review index selection, prior-use windows, medications, diagnosis timing and stay totals before scoring. Enforce patient-disjoint simulated clients and evaluation partitions.
