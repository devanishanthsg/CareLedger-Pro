# M01 · Provisional feature eligibility

Use the [study cutoffs](dataset-selection-decisions.md). These are candidates for review, not an ordered training vector. M03 must resolve eligibility after an authorized audit of actual headers, encoding, units, missingness, clinical timing and subgroup effects.

**Eligible predictor** means a candidate subject to those checks. **Target** is label-only. **Identifier** is retained locally for a specific control. **Potential leakage risk** stays out until timing is proven. **Requires further investigation** stays out pending a decision. **Excluded** is outside the proposed model. No patient values appear here.

## D · Survey response at interview

The [linked survey dictionary](https://archive.ics.uci.edu/api/dataset?id=891) informs the candidate names only. Its binary target is not the proposed [012 file](dataset-acquisition-plan.md). Verify the actual version 1 header and all category mappings later.

| Classification | Candidate fields | Decision basis |
|---|---|---|
| Eligible predictor | BMI, Smoker, PhysActivity, Fruits, Veggies, HvyAlcoholConsump | Interview indicators. Check coding and response windows. No causal interpretation. |
| Target | Diabetes_012 | Apply the approved 2 versus 0 contrast only in a later task. |
| Identifier | No stable individual key confirmed | Quarantine any ID or row index for local duplicate checks. Never predict from it. |
| Potential leakage risk | HighBP, HighChol, CholCheck, Stroke, HeartDiseaseorAttack, GenHlth, MentHlth, PhysHlth, DiffWalk | Diagnosis, screening, illness and care may reflect known diabetes. Review timing and reverse causation. |
| Requires further investigation | Age, Sex, Education, Income, AnyHealthcare, NoDocbcCost | Assess age bands, sensitive attributes, access proxies, fairness and permitted use. |
| Excluded | Diabetes_binary, alternate outcome encodings, survey row order and direct label proxies | Avoid target reconstruction or joining related releases. |

Even candidate behaviors may change after diagnosis. A retrospective survey contrast must never be described as a prediagnosis forecast.

## H · After eligible noninvasive assessment, before angiography

The [UCI 45 dictionary](https://archive.ics.uci.edu/api/dataset?id=45) supplies the 13 candidate names and num. Reconcile order with the processed file before interpreting any column.

| Classification | Candidate fields | Decision basis |
|---|---|---|
| Eligible predictor | cp, trestbps, chol, fbs, restecg | Confirm recorded history, resting measures and labs precede the cutoff. |
| Target | num | Recorded disease absent or present. No target-derived severity inputs. |
| Identifier | No stable patient key assumed in the processed subset | Quarantine identifiers from any wider dictionary. |
| Potential leakage risk | thalach, exang, oldpeak, slope, thal | Verify exercise and other test completion before decision time. Review missing or unavailable tests, especially thal. |
| Requires further investigation | age, sex | Review representativeness and subgroup use in a small referred cohort. |
| Excluded | ca, angiogram findings, procedure-derived vessel labels, personal identifiers | Invasive-test leakage and identity risk. |

Do not assume matching positions, coding or reference standards across other contributing sites.

## R · Discharge-time inpatient readmission

Use the [UCI 296 catalogue](https://archive.ics.uci.edu/api/dataset?id=296) for field roles. The medication group below covers the individual drug and combination columns listed from metformin through metformin-pioglitazone. Confirm exact names against the release.

| Classification | Candidate fields | Decision basis |
|---|---|---|
| Eligible predictor | admission_type_id, admission_source_id, number_outpatient, number_emergency, number_inpatient | Admission categories and historical counts only after confirming lookup semantics and strictly prior windows. Category codes are not person keys. |
| Target | readmitted | Retain the recorded outcome separately. Never include in features. |
| Identifier | patient_nbr, encounter_id | First for local patient grouping only. Second for local integrity checks only. Never send, log, order chronologically by, or train on either. |
| Potential leakage risk | time_in_hospital, num_lab_procedures, num_procedures, num_medications, number_diagnoses, diag_1, diag_2, diag_3, max_glu_serum, A1Cresult | Discharge totals, results and final coding may become available late. Require a defensible as-of time. |
| Potential leakage risk | Individual drug and combination fields, change, diabetesMed | Confirm final medication reconciliation preceded scoring. Reject subsequent treatment information. |
| Requires further investigation | race, gender, age, weight, payer_code, medical_specialty | Review missingness, demographic bias, coverage proxies and differences between missing and not measured. |
| Excluded | discharge_disposition_id as predictor, future visit fields, post-discharge codes, outcome derivatives | Use disposition only for reviewed eligibility exclusions. IDS_mapping.csv is a lookup, never an independent training cohort. |

## Audit and release controls

Record each feature's role, origin, observed time, permitted use, units, missing and unknown codes, transformation version and exclusion rationale. If timing cannot be established, withhold the field. Report aggregate support only after disclosure review. Do not expose patient-level examples or small identifying cells.

Freeze person-disjoint splits where possible before fitting any statistics. Fit preprocessing only inside the training partition or inner training fold. Use one agreed transform and feature order per study across three clients. Do not learn from held-out sites or evaluation rows. Keep a documented audit-only path for permitted sensitive subgroup fields. Revisit every uncertain field in M03 before training.
